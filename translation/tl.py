#!/usr/bin/env python3
"""PHAT / Lean / SLU translation ledger tools (stdlib only).

One persistent ledger (ledger/ledger.json) holds one unit per mathematical
statement, claim or computation.  Every input is pinned by git commit and
sha256 (sources.json).  The original text is authoritative; the tools never
promote a unit's correspondence status on their own beyond SYNTACTIC_MATCH.
Compilation, a matching hash, or byte-identical reconstruction is never
treated as mathematical equivalence.

Commands:  fetch  build  validate  deps  sync  obligations  report  rerun-gil
Run `python3 tl.py <cmd> --repo <git repo>`.
"""
import argparse, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "sources.json")
LEDGER = os.path.join(HERE, "ledger", "ledger.json")
FINDINGS = os.path.join(HERE, "ledger", "findings.json")

CORR = ["UNREVIEWED", "SYNTACTIC_MATCH", "CANDIDATE", "EQUIVALENCE_PROVED", "DISPUTED", "UNRESOLVED"]
# build() may only ever emit UNREVIEWED or SYNTACTIC_MATCH.  Anything higher is human or proof evidence.
AUTO_MAX = {"UNREVIEWED", "SYNTACTIC_MATCH"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo] + list(a), capture_output=True)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.decode()[:300]))
    return r.stdout


_cache = {}


def blob(repo, commit, path):
    if commit == "LOCAL":  # files that live in this translation/ directory itself
        with open(os.path.join(HERE, path), "rb") as f:
            return f.read()
    k = (commit, path)
    if k not in _cache:
        _cache[k] = git(repo, "show", "%s:%s" % (commit, path))
    return _cache[k]


def load(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")


# ---------------------------------------------------------------- sources
def src_table():
    return {s["key"]: s for s in load(SOURCES)["sources"]}


def fetch_source(repo, s):
    return blob(repo, s["commit"], s["path"])


def cmd_fetch(a):
    bad = 0
    for k, s in src_table().items():
        try:
            h = sha(fetch_source(a.repo, s))
        except RuntimeError as e:
            print("MISSING", k, e); bad += 1; continue
        ok = h == s["sha256"]
        print("%-6s %-22s %s" % ("OK" if ok else "CHANGED", k, s["path"]))
        bad += not ok
    return 1 if bad else 0


# ------------------------------------------------------- Lean extraction
DECL = re.compile(r"^(?:private\s+|protected\s+|noncomputable\s+)*(theorem|lemma|def|abbrev|instance|structure)\s+([A-Za-z0-9_.']+)")


def lean_decls(text):
    """name -> {line, kind, statement}.  statement = text from the keyword to the first ':=' (or end of block)."""
    lines = text.split("\n")
    out = {}
    for i, l in enumerate(lines):
        m = DECL.match(l)
        if not m:
            continue
        buf, j = [], i
        while j < len(lines):
            buf.append(lines[j])
            if ":=" in lines[j] or lines[j].rstrip().endswith(" where"):
                break
            j += 1
        st = " ".join(x.strip() for x in buf)
        st = st.split(":=")[0].strip()
        out[m.group(2)] = {"line": i + 1, "kind": m.group(1), "statement": re.sub(r"\s+", " ", st)}
    return out


def parse_axioms(out):
    d = {}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        d[m.group(1)] = [x.strip() for x in m.group(2).split(",") if x.strip()]
    for m in re.finditer(r"'([^']+)' does not depend on any axioms", out):
        d[m.group(1)] = []
    return d


def tex_lines(text, locator):
    """Resolve 'l.437', 'l.436-438', 'l.76, 380, 437' against tex text; returns (ok, excerpt)."""
    nums = []
    for part in re.split(r"[,\s]+", locator.strip()):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            return False, None
        lo = int(m.group(1)); hi = int(m.group(2) or lo)
        nums += range(lo, hi + 1)
    L = text.split("\n")
    if not nums or max(nums) > len(L):
        return False, None
    return True, "\n".join(L[n - 1] for n in nums)


# ------------------------------------------------------------------ build
def mk(uid, **kw):
    u = {"id": uid, "kind": "", "book": "VI", "work": "", "source": {"resolved": False},
         "math": "", "slu": "", "assumptions": "", "phat": {}, "lean": {"status": "NONE"},
         "correspondence": {"status": "UNREVIEWED", "evidence": []},
         "verification": {}, "depends": [], "obligations": [], "stale": False, "stale_reasons": []}
    u.update(kw)
    return u


def ob(code, text):
    return {"code": code, "text": text, "open": True}


def build_gil(repo, S):
    s = S["gil.records"]
    d = json.loads(fetch_source(repo, s))
    run = fetch_source(repo, S["gil.runlog"]).decode()
    units = []
    for r in d["records"]:
        m = re.search(r"Heat\.tex l\.(\S[^;]*)", r["provenance"])
        u = mk("b6.gil." + r["id"][4:], work="Heat-Recovery v0.5.1", kind={"script-checked": "computation-claim", "sampled-evidence": "computation-claim", "control": "negative-control", "stated-not-checked": "stated-claim"}.get(r["tier"], "claim"))
        u["math"], u["slu"], u["assumptions"] = r["math"], r["slu"], r["not_established"]
        u["source"] = {"work": "Heat-Recovery v0.5.1", "authoritative_file": S["heat.pdf"]["path"], "authoritative_sha256": S["heat.pdf"]["sha256"],
                       "locator": ("Heat.tex l." + m.group(1)) if m else r["provenance"], "locator_kind": "tex-line",
                       "resolved": False, "why_unresolved": "Heat.tex is not in any inspected repository; the PDF is the only copy of the text, and a tex line number cannot be checked against a PDF"}
        u["phat"] = {"object_id": r["id"], "record_file": s["path"], "record_sha256": r["sha256"]}
        u["verification"] = {"tier": r["tier"], "status": r["status"], "calc": r["calc"], "run_line": r["run_line"],
                             "run_line_in_log": bool(r["run_line"]) and r["run_line"] in run}
        u["depends"] = ["b6.gil." + x[4:] for x in r["depends"] if x.startswith("gil-")]
        u["obligations"] = [ob("SOURCE_UNRESOLVED", "Locate Heat.tex (or give PDF page/theorem numbers) and bind this unit to the source passage."),
                            ob("LEAN_ABSENT", "No Lean statement exists for this unit; PHAT record links a Python check only.")]
        if r["tier"] == "stated-not-checked":
            u["obligations"].append(ob("PROOF_NOT_CHECKED", r["not_established"] or "Stated from the book; not re-proved here."))
        if r["tier"] == "sampled-evidence":
            u["obligations"].append(ob("SAMPLE_IS_NOT_PROOF", r["not_established"] or "Sampling is evidence, not proof."))
        units.append(u)
    return units


def v2_axioms(repo, S, key, name):
    """Axioms and receipt info from a fail-closed v2 receipt in translation/receipts/ (None if absent or invalid)."""
    p = os.path.join(HERE, "receipts", name + ".receipt.json")
    if not os.path.exists(p):
        return None
    sys.path.insert(0, os.path.join(HERE, "lean"))
    import lean_receipt
    with open(p, encoding="utf-8") as f:
        rj = json.load(f)
    probs = lean_receipt.verify_receipt(rj, fetch_source(repo, S[key]), root=repo if os.path.isfile(os.path.join(repo, "lake-manifest.json")) else None)
    if probs:
        print("WARNING: receipt %s rejected: %s" % (name, "; ".join(probs)))
        return None
    return rj["axioms"], {"file": "receipts/%s.receipt.json" % name, "sha256": sha(open(p, "rb").read()), "lean_version": rj["lean_version"],
                          "mathlib_rev": rj["mathlib_rev"], "command": rj["command"], "exit_status": rj["exit_status"], "augmented": rj.get("augmented")}


def build_pd(repo, S):
    s = S["pd.records"]
    d = json.loads(fetch_source(repo, s))
    lean = fetch_source(repo, S["pd.lean"]).decode()
    tex = fetch_source(repo, S["dm3.tex"]).decode()
    ax = parse_axioms(fetch_source(repo, S["pd.axioms"]).decode())
    v2 = v2_axioms(repo, S, "pd.lean", "PhaseDrift")
    if v2:
        ax = v2[0]
    decls = lean_decls(lean)
    units = []
    for r in d["records"]:
        name = r["id"][3:]
        u = mk("b6.pd." + name, work="dm3 toy model v3", kind="theorem")
        u["math"], u["slu"], u["assumptions"] = r["math_lean_statement"], r["slu"], r["not_established"]
        m = re.search(r"\) (l\.[\d,\s\-]+)", r["provenance"])
        loc = m.group(1)[2:].strip() if m else None
        src = {"work": "dm3_toy_model_v3.tex", "authoritative_file": S["dm3.tex"]["path"], "authoritative_sha256": S["dm3.tex"]["sha256"],
               "locator": ("l." + loc) if loc else r["provenance"], "locator_kind": "tex-line", "resolved": False}
        if loc:
            ok, ex = tex_lines(tex, loc)
            src["resolved"] = ok
            if ok:
                src["excerpt_sha256"] = sha(ex.encode()); src["excerpt"] = ex[:400]
        else:
            src["why_unresolved"] = "record cites no tex line (%s)" % r["provenance"][-40:]
        u["source"] = src
        dd = decls.get(name)
        u["lean"] = {"status": "NONE"}
        if dd:
            u["lean"] = {"status": "KERNEL_CHECKED" if name in ax or ("PhaseDrift." + name) in ax else "COMPILED_UNRECEIPTED",
                         "file": S["pd.lean"]["path"], "file_sha256": S["pd.lean"]["sha256"], "decl": name, "line": dd["line"],
                         "decl_kind": dd["kind"], "statement": dd["statement"], "record_cites": r["lean"],
                         "axioms": ax.get(name) if name in ax else ax.get("PhaseDrift." + name), "receipt": v2[1] if v2 else S["pd.axioms"]["path"]}
        else:
            u["obligations"].append(ob("LEAN_DECL_NOT_FOUND", "no declaration named %s in %s" % (name, S["pd.lean"]["path"])))
        stm = r["math_lean_statement"].strip()
        if dd and stm and re.sub(r"\s+", " ", stm) in dd["statement"]:
            u["correspondence"] = {"status": "SYNTACTIC_MATCH", "evidence": [{"kind": "record-statement-substring-of-lean-declaration", "lean_line": dd["line"]}]}
        u["phat"] = {"object_id": r["id"], "record_file": s["path"], "record_sha256": r["sha256"]}
        u["verification"] = {"tier": r["tier"], "status": r["status"], "calc": r["calc"]}
        u["depends"] = ["b6.pd." + (x[3:] if x.startswith("pd-") else x) for x in r["depends_theorems"]]
        u["definitions_used"] = r["depends_definitions"]
        if not src["resolved"]:
            u["obligations"].append(ob("SOURCE_UNRESOLVED", src.get("why_unresolved", "cited tex lines do not exist")))
        u["obligations"].append(ob("FIDELITY_UNREVIEWED", "Syntactic agreement of record and Lean text does not establish that the Lean statement formalises the paper's claim. See phase-drift/FIDELITY.md."))
        if r["not_established"]:
            u["obligations"].append(ob("NOT_ESTABLISHED", r["not_established"]))
        units.append(u)
    return units


def build_pg(repo, S):
    store = json.loads(fetch_source(repo, S["pg.store"]))
    leanb = fetch_source(repo, S["pg.lean"])
    lean = leanb.decode()
    rec = json.loads(fetch_source(repo, S["pg.receipt"]))
    ax = {}
    for c in rec["commands"]:
        ax.update(parse_axioms(c[2]))
    v2 = v2_axioms(repo, S, "pg.lean", "PhaseGeneral")
    if v2:
        ax = v2[0]
    decls = lean_decls(lean)
    L = lean.split("\n")
    units = []
    for r in store["records"]:
        n = r["name"]
        u = mk("b6.pg." + n, work="dm3 toy model v3 (PhaseGeneral extension)", kind="theorem")
        u["slu"] = r["meaning"]
        u["math"] = decls.get(n, {}).get("statement", "")
        u["source"] = {"work": "none cited", "locator": None, "resolved": False,
                       "why_unresolved": "PhaseGeneral generalises the paper; the line store and README cite no tex location for this statement"}
        lo, hi = r["lines"]
        seg = ("\n".join(L[lo - 1:hi]) + "\n").encode()  # store convention: inclusive lines, trailing newline
        line_ok = sha(seg) == r["sha256"]
        axs = ax.get("PhaseGeneral." + n)
        u["lean"] = {"status": "KERNEL_CHECKED" if axs is not None else "COMPILED_UNRECEIPTED", "file": S["pg.lean"]["path"], "file_sha256": S["pg.lean"]["sha256"],
                     "decl": n, "line": lo, "lines": [lo, hi], "segment_sha256_matches_store": line_ok, "statement": decls.get(n, {}).get("statement", ""),
                     "axioms": axs, "receipt": v2[1] if v2 else S["pg.receipt"]["path"], "receipt_file_sha256": rec["sha256"]}
        u["phat"] = {"object_id": "phasegeneral:" + n, "record_file": S["pg.store"]["path"], "record_sha256": sha(json.dumps(r, sort_keys=True).encode())}
        u["verification"] = {"tier": "kernel-checked", "status": "KERNEL-CHECKED" if axs is not None else "UNRECEIPTED"}
        u["depends"] = ["b6.pg." + x for x in r["uses"]]
        u["obligations"] = [ob("SOURCE_UNRESOLVED", u["source"]["why_unresolved"]),
                            ob("FIDELITY_UNREVIEWED", "No correspondence between the SLU gloss and the Lean statement has been reviewed."),
                            ob("NOT_ESTABLISHED", "Per README: ODE uniqueness, global torus convergence, contact geometry and a physical derivation of the feedback are not established.")]
        units.append(u)
    return units


IL_SLU = {
 "identity": "For all real A, B, s, x and eta, with d equal to A plus B times s squared, d times the quantity A x squared plus B eta squared, minus the square of A x minus B s eta, equals A times B times the square of s x plus eta.",
 "identity_nonneg": "If A and B are nonnegative, d times the quantity A x squared plus B eta squared, minus the square of A x minus B s eta, is nonnegative.",
 "decoder_error": "If d is not zero, the decoder output B s times s x plus eta, over d, minus x, equals B s eta minus A x, over d.",
 "err_sq_le": "If A and B are nonnegative and d is positive, the squared decoder error is at most A x squared plus B eta squared, divided by d.",
 "err_sq_le_of_one_le": "If A and B are nonnegative and d is at least one, the squared decoder error is at most A x squared plus B eta squared.",
 "dual_tail": "If the weights on unobserved modes are zero, the first coefficients are nondecreasing beyond K plus one, alpha is nonnegative, and the dual constraint holds at K plus one, then it holds at every later mode.",
 "tail_mass_a": "Moving the mass of modes beyond K to mode K plus one does not increase the first budget: a at K plus one times the total mass is at most the weighted sum of a over the modes.",
 "tail_mass_b": "If the weights on unobserved modes are zero, the second budget receives no contribution from modes beyond K, so moving their mass leaves it unchanged.",
 "decoder_upper_bound": "In a finite diagonal model with every mode satisfying d at least one, if the source obeys the weighted budget and the noise obeys its budget, the total squared decoder error is at most alpha plus beta.",
 "minimax_optimal": "Given a symmetric admissible set, a record map, an antipodal witness whose two signs give the same record, and a decoder whose worst-case error is at most the witness norm, no decoder has smaller worst-case error and this decoder attains the witness norm.",
 "diagDecoder_eq": "The diagonal decoder applied to the record sigma x plus eta equals the per-mode decoder of the same source and noise coefficients.",
 "diagonal_minimax": "In the finite diagonal model, given dual feasibility with every d at least one and a primal witness satisfying both budgets whose squared norm equals alpha plus beta, no decoder has worst-case squared error below alpha plus beta and the diagonal decoder never exceeds it.",
 "antipodal_lower_bound": "For any point d and any x in a normed space, the norm of x is at most the larger of the distances from d to x and from d to minus x."}
IL_DEPS = {"identity_nonneg": ["identity"], "err_sq_le": ["decoder_error"], "err_sq_le_of_one_le": ["err_sq_le"], "decoder_upper_bound": ["err_sq_le_of_one_le"], "minimax_optimal": ["antipodal_lower_bound"], "diagDecoder_eq": [], "diagonal_minimax": ["decoder_upper_bound", "diagDecoder_eq"]}


def build_il(repo, S):
    lean = fetch_source(repo, S["il.lean"]).decode()
    recs = json.loads(fetch_source(repo, S["il.records"]))["records"]
    html = fetch_source(repo, S["gil.html"]).decode().split("\n")
    ex = "\n".join(html[264:268])
    decls = lean_decls(lean)
    rc = os.path.join(HERE, "lean", "AlgebraicBound.receipt.json")
    ax, rcp = {}, None
    if os.path.exists(rc):
        sys.path.insert(0, os.path.join(HERE, "lean"))
        import lean_receipt
        with open(rc, encoding="utf-8") as f:
            rj = json.load(f)
        probs = lean_receipt.verify_receipt(rj, fetch_source(repo, S["il.lean"]), root=repo if os.path.isfile(os.path.join(repo, "lake-manifest.json")) else None)
        if probs:
            print("WARNING: receipt rejected:", "; ".join(probs))
        else:
            ax = rj["axioms"]; rcp = {"file": "lean/AlgebraicBound.receipt.json", "sha256": sha(open(rc, "rb").read()), "lean_version": rj["lean_version"],
                                      "mathlib_rev": rj["mathlib_rev"], "command": rj["command"], "exit_status": rj["exit_status"],
                                      "local_dependencies": rj["local_dependencies"], "config_sha256": rj["config_sha256"]}
    units = []
    for r in recs:
        n = r["id"][3:]
        u = mk("b6.il." + n, work="Heat-Recovery v0.5.1 (via chapter mirror)", kind="theorem")
        u["math"], u["slu"], u["assumptions"] = r["math"], r["slu"], r["not_established"]
        u["source"] = {"work": "Heat-Recovery v0.5.1", "authoritative_file": S["heat.pdf"]["path"], "authoritative_sha256": S["heat.pdf"]["sha256"],
                       "locator": "chapter 'The best possible decoder'; Heat.tex l.697 (unchecked)", "locator_kind": "tex-line", "resolved": False,
                       "why_unresolved": "authoritative text absent; only the chapter HTML mirror (l.265-268) was compared",
                       "mirror_file": S["gil.html"]["path"], "mirror_locator": "l.265-268", "mirror_excerpt_sha256": sha(ex.encode())}
        d = decls.get(n)
        a = ax.get("InfoLoss." + n)
        u["lean"] = {"status": "KERNEL_CHECKED" if a is not None else "WRITTEN_NOT_COMPILED", "file": S["il.lean"]["path"], "file_sha256": S["il.lean"]["sha256"],
                     "decl": n, "line": d["line"] if d else None, "statement": d["statement"] if d else "", "axioms": a,
                     "receipt": rcp}
        u["phat"] = {"object_id": r["id"], "record_file": S["il.records"]["path"], "record_sha256": r["sha256"]}
        u["verification"] = {"tier": r["tier"], "status": "KERNEL-CHECKED" if a is not None else "NOT COMPILED",
                             "symbolic": "check/identity_check.py: polynomial identity and 20000 exact-rational samples agree (evidence only, not the Lean proof)"}
        u["depends"] = ["b6.il." + x for x in IL_DEPS.get(n, [])]
        u["obligations"] = [ob("SOURCE_UNRESOLVED", u["source"]["why_unresolved"]),
                            ob("FIDELITY_UNREVIEWED", "Variable mapping (A=alpha a_j, B=beta/eps^2, s=sigma_j) is the translator's reconstruction; the chapter does not define A, B, s, d, eta."),
                            ob("NOT_ESTABLISHED", r["not_established"])]
        if a is None:
            u["obligations"].append(ob("LEAN_NOT_COMPILED", "Run sh translation/lean/run_lean.sh in the Lean environment; a valid JSON receipt (lean/lean_receipt.py) is required."))
        if d and u["math"].strip() not in d["statement"] and True:
            pass
        units.append(u)
    return units


def build_findings(repo, S):
    s = S["phat.report"]
    rep = fetch_source(repo, s).decode()
    chk = ["11,017,760,768", "7.85"]
    items = [
        {"id": "F1", "kind": "negative", "text": "Storage: the PHAT representation was about 1.4x larger than the optimised Lean side (11,017,760,768 B vs 7.85 GB).", "needs": chk},
        {"id": "F2", "kind": "negative", "text": "Cold retrieval latency was 6-17x against a preregistered 3x criterion.", "needs": []},
        {"id": "F3", "kind": "inconclusive", "text": "H3: no conclusion. H4: partial. H5: untested.", "needs": []},
        {"id": "F4", "kind": "positive-bounded", "text": "Held on the synthetic corpus: byte-identical reconstruction, 0 fidelity mismatches, 0 cycles, 0 dangling. The 100M objects are a synthetic deterministic corpus, not verified theorems.", "needs": []},
        {"id": "F5", "kind": "caveat", "text": "Errata: declared reverse closure missed 0 objects in 5/5 mutations; 5 mutations in one synthetic corpus do not establish soundness.", "needs": []},
        {"id": "F6", "kind": "caveat", "text": "Byte-identical reconstruction is not mathematical equivalence. No compression, scalability or computational advantage is assumed by this ledger.", "needs": []},
    ]
    for it in items:
        it["source"] = {"file": s["path"], "commit": s["commit"], "sha256": s["sha256"]}
        it["strings_found_in_report"] = all(x in rep for x in it.pop("needs"))
    return items


def assign_role(u):
    """Distinguish original book claims from supporting lemmas, computational records, controls and extensions."""
    i, v = u["id"], u["verification"]
    if i.startswith("b6.gil."):
        return {"control": "verification-control", "script-checked": "computational-record", "sampled-evidence": "computational-record",
                "stated-not-checked": "book-claim-unchecked"}.get(v.get("tier"), "computational-record")
    if i.startswith("b6.pd."):
        return "paper-claim-translated" if u["source"]["resolved"] else "extension-lemma"
    if i.startswith("b6.pg."):
        return "extension-lemma"
    if i.startswith("b6.il."):
        return "book-step-formalised" if u["source"].get("mirror_file") and "translator-authored" not in u["phat"].get("object_id", "") and u["id"].split(".")[-1] in ("identity", "identity_nonneg", "decoder_error", "err_sq_le", "err_sq_le_of_one_le", "decoder_upper_bound") else "supporting-lemma"
    return "unclassified"


def cmd_build(a):
    S = src_table()
    units = build_gil(a.repo, S) + build_pd(a.repo, S) + build_pg(a.repo, S) + build_il(a.repo, S)
    for u in units:
        u["role"] = assign_role(u)
    old = load(LEDGER, {"units": []})
    prev = {u["id"]: u for u in old["units"]}
    for u in units:  # keep human-set correspondence and closed obligations across rebuilds
        p = prev.get(u["id"])
        if not p:
            continue
        if p["correspondence"]["status"] not in AUTO_MAX:
            u["correspondence"] = p["correspondence"]
        closed = {o["code"] for o in p["obligations"] if not o.get("open", True)}
        for o in u["obligations"]:
            if o["code"] in closed:
                o["open"] = False
    led = {"schema": "phat-lean-slu-ledger/1", "units": units, "sources_sha256": sha(open(SOURCES, "rb").read())}
    save(LEDGER, led)
    save(FINDINGS, {"immutable": True, "findings": build_findings(a.repo, S)})
    print("built %d units" % len(units))
    return 0


# --------------------------------------------------------------- validate
def graph_check(units):
    ids = {u["id"] for u in units}
    dangling = [(u["id"], d) for u in units for d in u["depends"] if d not in ids]
    color, cyc = {}, []
    adj = {u["id"]: [d for d in u["depends"] if d in ids] for u in units}

    def dfs(n, stack):
        color[n] = 1
        for m in adj[n]:
            if color.get(m) == 1:
                cyc.append(stack[stack.index(m):] + [m] if m in stack else [n, m])
            elif m not in color:
                dfs(m, stack + [m])
        color[n] = 2
    for n in adj:
        if n not in color:
            dfs(n, [n])
    return dangling, cyc


def validate(led, repo=None):
    errs = []
    U = led["units"]
    ids = [u["id"] for u in U]
    if len(ids) != len(set(ids)):
        errs.append("R1 duplicate ids")
    dang, cyc = graph_check(U)
    errs += ["R2 dangling dependency %s -> %s" % x for x in dang]
    errs += ["R2 dependency cycle %s" % c for c in cyc]
    for u in U:
        i, c, l, v, s = u["id"], u["correspondence"], u["lean"], u["verification"], u["source"]
        if c["status"] not in CORR:
            errs.append("R3 %s unknown correspondence %s" % (i, c["status"]))
        if c["status"] == "EQUIVALENCE_PROVED" and not any(e.get("kind") == "lean-equivalence-proof" and e.get("decl") and e.get("receipt") for e in c["evidence"]):
            errs.append("R3 %s claims EQUIVALENCE_PROVED without a lean-equivalence-proof evidence entry (decl + receipt)" % i)
        if c["status"] == "SYNTACTIC_MATCH" and not c["evidence"]:
            errs.append("R3 %s SYNTACTIC_MATCH without evidence" % i)
        if l["status"] == "WRITTEN_NOT_COMPILED" and not any(o["code"] == "LEAN_NOT_COMPILED" and o["open"] for o in u["obligations"]):
            errs.append("R12 %s uncompiled Lean without open LEAN_NOT_COMPILED obligation" % i)
        if l["status"] == "KERNEL_CHECKED":
            if l.get("axioms") is None:
                errs.append("R4 %s KERNEL_CHECKED without axiom receipt" % i)
            elif "sorryAx" in l["axioms"]:
                errs.append("R4 %s depends on sorryAx" % i)
            if l.get("segment_sha256_matches_store") is False:
                errs.append("R4 %s lean segment hash differs from line store" % i)
        if v.get("tier") in ("script-checked", "sampled-evidence", "control") and v.get("run_line"):
            if not v["run_line_in_log"]:
                errs.append("R5 %s run line not found in the stored run log" % i)
            if not v["run_line"].startswith(v["status"]):
                errs.append("R5 %s status %r is not the first word of the run line" % (i, v["status"]))
        if not s["resolved"] and not any(o["code"] == "SOURCE_UNRESOLVED" and o["open"] for o in u["obligations"]):
            errs.append("R6 %s unresolved source without open SOURCE_UNRESOLVED obligation" % i)
        if l["status"] == "NONE" and not any(o["code"].startswith("LEAN_") and o["open"] for o in u["obligations"]):
            errs.append("R7 %s has no Lean layer and no open LEAN_* obligation" % i)
        if l.get("line") and u["id"].startswith("b6.pd."):
            if not l.get("statement"):
                errs.append("R8 %s no Lean statement extracted" % i)
        if l.get("record_cites") and l.get("line") and ("line %d" % l["line"]) not in l["record_cites"]:
            errs.append("R11 %s record cites %r but the declaration is at line %d" % (i, l["record_cites"], l["line"]))
        if u.get("role", "unclassified") == "unclassified":
            errs.append("R13 %s has no role" % i)
        if u["stale"] and not u["stale_reasons"]:
            errs.append("R9 %s stale without reasons" % i)
    return errs


def cmd_validate(a):
    led = load(LEDGER)
    errs = validate(led)
    fnd = load(FINDINGS)
    for f in fnd["findings"]:
        if not f["strings_found_in_report"]:
            errs.append("R10 finding %s: expected strings not found in the pinned report" % f["id"])
    for e in errs:
        print("FAIL", e)
    print("%d units, %d rule violations" % (len(led["units"]), len(errs)))
    return 1 if errs else 0


def cmd_deps(a):
    led = load(LEDGER)
    dang, cyc = graph_check(led["units"])
    n_edges = sum(len(u["depends"]) for u in led["units"])
    print("nodes %d edges %d dangling %d cycles %d" % (len(led["units"]), n_edges, len(dang), len(cyc)))
    return 1 if dang or cyc else 0


# ------------------------------------------------------------------- sync
def cmd_sync(a):
    """Re-hash every pinned input at --ref-map overrides (key=commit) and mark changed inputs; propagate staleness to dependents."""
    S = load(SOURCES)["sources"]
    over = dict(x.split("=", 1) for x in (a.ref or []))
    changed = {}
    for s in S:
        c = over.get(s["key"], s["commit"])
        try:
            h = sha(blob(a.repo, c, s["path"]))
        except RuntimeError:
            h = "MISSING"
        if h != s["sha256"]:
            changed[s["key"]] = h
    led = load(LEDGER)
    path2key = {}
    for s in S:
        path2key.setdefault(s["path"], []).append(s["key"])
    direct = {}
    for u in led["units"]:
        files = {u["source"].get("authoritative_file"), u["lean"].get("file"), u["phat"].get("record_file")}
        keys = {k for f in files if f for k in path2key.get(f, [])}
        hit = sorted(keys & set(changed))
        if hit:
            direct[u["id"]] = hit
    rev = {}
    for u in led["units"]:
        for d in u["depends"]:
            rev.setdefault(d, []).append(u["id"])
    stale, work = {}, list(direct)
    for k in direct:
        stale[k] = ["input changed: " + ",".join(direct[k])]
    while work:
        n = work.pop()
        for m in rev.get(n, []):
            if m not in stale:
                stale[m] = ["depends on stale unit " + n]; work.append(m)
    for u in led["units"]:
        u["stale"] = u["id"] in stale
        u["stale_reasons"] = stale.get(u["id"], [])
    save(LEDGER, led)
    print("changed inputs: %s; stale units: %d" % (sorted(changed) or "none", len(stale)))
    return 0


# ------------------------------------------------------ reports / rerun
def cmd_obligations(a):
    led = load(LEDGER)
    by = {}
    for u in led["units"]:
        for o in u["obligations"]:
            if o["open"]:
                by.setdefault(o["code"], []).append(u["id"])
    for c in sorted(by):
        print("%-22s %3d  e.g. %s" % (c, len(by[c]), ", ".join(by[c][:3])))
    return 0


def stats(led):
    U = led["units"]
    g = lambda f: sum(1 for u in U if f(u))
    return {"units": len(U),
            "by_group": {k: g(lambda u, k=k: u["id"].startswith("b6." + k + ".")) for k in ("gil", "pd", "pg", "il")},
            "lean_kernel_checked": g(lambda u: u["lean"]["status"] == "KERNEL_CHECKED"),
            "lean_none": g(lambda u: u["lean"]["status"] == "NONE"),
            "source_resolved": g(lambda u: u["source"]["resolved"]),
            "correspondence": {c: g(lambda u, c=c: u["correspondence"]["status"] == c) for c in CORR},
            "by_role": {r: g(lambda u, r=r: u.get("role") == r) for r in sorted({u.get("role") for u in U})},
            "stale": g(lambda u: u["stale"]),
            "open_obligations": sum(1 for u in U for o in u["obligations"] if o["open"])}


def cmd_report(a):
    led = load(LEDGER)
    st = stats(led)
    print(json.dumps(st, indent=1))
    return 0


def cmd_state(a):
    """Generate LEDGER-STATE.md from the ledger, the checker output and the receipts (no hand-typed numbers)."""
    led = load(LEDGER); st = stats(led)
    gp = os.path.join(HERE, "ledger", "gates.json")
    g = load(gp, {"summary": {"by_gate": {}, "accepted": 0}})["summary"] if os.path.exists(gp) else {"by_gate": {}, "accepted": 0}
    codes = {}
    for u in led["units"]:
        for o in u["obligations"]:
            if o["open"]: codes[o["code"]] = codes.get(o["code"], 0) + 1
    L = ["# Ledger state (generated by `tl.py state`; do not edit by hand)", "",
         "Units: %d. By group: %s." % (st["units"], json.dumps(st["by_group"], sort_keys=True)),
         "By role: %s." % json.dumps(st["by_role"], sort_keys=True),
         "Lean: %d units receipt-backed (%d under the fail-closed v2 receipt, %d on earlier-branch receipts not yet re-run); %d units without a Lean layer." % (st["lean_kernel_checked"], sum(1 for u in led["units"] if isinstance(u["lean"].get("receipt"), dict)), sum(1 for u in led["units"] if u["lean"]["status"] == "KERNEL_CHECKED" and not isinstance(u["lean"].get("receipt"), dict)), st["lean_none"]),
         "Source: %d units cite a location that exists in the pinned source text (existence only)." % st["source_resolved"],
         "Correspondence: %s." % json.dumps(st["correspondence"], sort_keys=True),
         "Independent checker gates: %s; accepted units: %s." % (json.dumps(g["by_gate"], sort_keys=True), g["accepted"]),
         "Open obligations by code: %s." % json.dumps(codes, sort_keys=True), "", "Gaps and history: see GAPS.md."]
    with open(os.path.join(HERE, "LEDGER-STATE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L)); return 0


def cmd_rerun_gil(a):
    """Re-execute the chapter script from the pinned commit and compare PASS/FAIL per line with the stored log."""
    S = src_table()
    d = os.path.join(a.workdir, "gil-rerun"); os.makedirs(d, exist_ok=True)
    sp = os.path.join(d, "verify.py")
    open(sp, "wb").write(fetch_source(a.repo, S["gil.script"]))
    r = subprocess.run([sys.executable, "-I", sp], cwd=d, capture_output=True, text=True, timeout=a.timeout)
    new = [l for l in r.stdout.split("\n") if re.match(r"(PASS|FAIL|CONTROL)", l)]
    old = [l for l in fetch_source(a.repo, S["gil.runlog"]).decode().split("\n") if re.match(r"(PASS|FAIL|CONTROL)", l)]
    w = lambda l: l.split()[0]
    same = len(new) == len(old) and all(w(x) == w(y) for x, y in zip(new, old))
    print("exit %s; lines new %d old %d; per-line status identical: %s" % (r.returncode, len(new), len(old), same))
    if not same:
        print((r.stderr or "")[-400:])
    return 0 if same else 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd")
    p.add_argument("--repo", default=".")
    p.add_argument("--ref", action="append", help="key=commit override for sync")
    p.add_argument("--workdir", default="/tmp")
    p.add_argument("--timeout", type=int, default=600)
    a = p.parse_args()
    f = {"fetch": cmd_fetch, "build": cmd_build, "validate": cmd_validate, "deps": cmd_deps, "sync": cmd_sync,
         "obligations": cmd_obligations, "report": cmd_report, "state": cmd_state, "rerun-gil": cmd_rerun_gil}[a.cmd]
    sys.exit(f(a))


if __name__ == "__main__":
    main()
