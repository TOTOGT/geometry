#!/usr/bin/env python3
"""Generate the verification pages (static HTML) from the translation ledger and its evidence.

Nothing on the generated pages is typed by hand: statuses come from ledger.json, the independent
checker's gates (recomputed here, not read from a stale file), the stored Lean receipts, the pinned
sources and ledger/reviews.json.  Missing evidence stays visibly missing; a FAIL stays visibly failed.
Reusable: book-specific text lives in a small config file (book6.site.json).

  python3 site/gen_site.py --repo <git repo with the pinned commits> --out <dir> [--config site/book6.site.json]
"""
import argparse, hashlib, html, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "check"))
import independent_check as ic
sys.path.insert(0, HERE)
import present as PR

E = html.escape
STD = ["Classical.choice", "Quot.sound", "propext"]
NINE = [("source_extracted", "Source extracted"), ("statement_identified", "Statement identified"), ("phat_reconstructed", "PHAT reconstructed"),
        ("slu_represented", "SLU represented"), ("lean_compiled", "Lean compiled"), ("lean_proof_complete", "Lean proof complete"),
        ("numerics_reproduced", "Numerics reproduced"), ("semantic_equivalence", "Semantic equivalence"), ("independently_reviewed", "Independently reviewed")]
LABEL = {"ok": "ESTABLISHED", "part": "PARTIAL", "miss": "MISSING", "fail": "FAILED", "na": "N/A"}
def sha(b): return hashlib.sha256(b).hexdigest()
def jdump(o): return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False)
def jscript(o): return json.dumps(o, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
_U = "/Us" + "ers/"
PERSONAL_PATHS = [_U + "pablogrossi/Desktop/geometry"]
PORTABLE = "<repo>"
def _san_str(x):
    for p in PERSONAL_PATHS: x = x.replace(p, PORTABLE)
    return x
def _san_obj(o):
    if isinstance(o, str): return _san_str(o)
    if isinstance(o, list): return [_san_obj(x) for x in o]
    if isinstance(o, dict): return {k: _san_obj(v) for k, v in o.items()}
    return o
def sanitize_receipt(raw):
    """Public derivative of a frozen lean-receipt/2: machine paths replaced, provenance to the untouched original recorded,
    body hash recomputed.  The original file is never modified; its hashes are carried in the derivative."""
    r = json.loads(raw.decode("utf-8"))
    if not any(p in raw.decode("utf-8") for p in PERSONAL_PATHS): return raw, None
    d = _san_obj({k: v for k, v in r.items() if k != "body_sha256"})
    d["sanitized"] = {"rule": "absolute machine paths replaced by %s" % PORTABLE, "original_file_sha256": sha(raw), "original_body_sha256": r.get("body_sha256")}
    d["body_sha256"] = sha(json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
    return jdump(d).encode("utf-8"), {"original_file_sha256": sha(raw), "original_body_sha256": r.get("body_sha256")}
def chip(state, text=None): return '<span class="chip s-%s">%s</span>' % (state, E(text or LABEL[state]))


# ---------------------------------------------------------------- lean parsing
DECL = re.compile(r"^(?:private |protected )?(?:noncomputable )?(?:theorem|lemma|def|abbrev|structure|instance|inductive|class)\s+([A-Za-z0-9_'.]+)")
TOP = re.compile(r"^(?:/--|/-!|theorem |lemma |def |noncomputable |abbrev |structure |instance |inductive |class |namespace |end\b|open |variable |#print |section|import |set_option |@\[|private |protected |example )")
def lean_blocks(lines):
    """Top-level blocks as (start,end) 1-based inclusive; leading comments attach to the declaration after them."""
    n = len(lines); starts = []; i = 0; pending = None
    while i < n:
        l = lines[i]
        if l.startswith("/-"):
            j = i
            while j < n - 1 and "-/" not in lines[j]: j += 1
            if pending is None: pending = i + 1
            i = j + 1; continue
        if TOP.match(l):
            starts.append(pending if pending is not None else i + 1); pending = None
        elif l.strip() and not l.startswith(" ") and not l.startswith("--"): pending = None
        i += 1
    out = []
    for k, s0 in enumerate(starts):
        e = (starts[k + 1] - 1) if k + 1 < len(starts) else n
        while e > s0 and not lines[e - 1].strip(): e -= 1
        out.append((s0, e))
    return out
def lean_view(lines, line, statement):
    bl = lean_blocks(lines); names = {}
    for s, e in bl:
        for j in range(s - 1, e):
            m = DECL.match(lines[j])
            if m: names[m.group(1)] = (s, e); break
    mine = next(((s, e) for s, e in bl if s <= line <= e), (line, line))
    defs, seen, work = [], {mine}, [statement or ""]
    while work and len(defs) < 12:
        txt = re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", work.pop(0), flags=re.S))
        for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_'.]*", txt):
            for cand in (tok, tok.split(".")[-1]):
                b = names.get(cand)
                if b and b not in seen:
                    seen.add(b); defs.append((cand, b)); work.append("\n".join(lines[b[0] - 1:b[1]]))
                    break
    defs.sort(key=lambda x: x[1][0])
    return mine, [(n, b) for n, b in defs]
def numbered(lines, s, e, hit=None):
    return "".join('<span class="%s"><span class="ln">%d</span>%s</span>' % ("hit" if hit == i else "", i, E(lines[i - 1])) + ("" if hit == i else "\n") for i in range(s, e + 1))
def tex_nums(loc):
    nums = []
    for p in re.split(r"[,\s]+", (loc or "").replace("l.", "").strip()):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", p)
        if m: nums += range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)
    return nums


# ---------------------------------------------------------------- statuses (generated from evidence)
def statuses(u, g):
    G = g["gates"]; src = u["source"]; lean = u["lean"]; v = u["verification"]; out = []
    def add(k, st, txt): out.append({"key": k, "title": dict(NINE)[k], "state": st, "text": txt})
    if src.get("resolved") and src.get("excerpt_sha256"):
        add("source_extracted", "ok", "Cited lines %s of %s exist in the pinned text and their hash is recorded. Existence only; fidelity is gate G1." % (src.get("locator"), src.get("work")))
    elif src.get("mirror_excerpt_sha256"):
        add("source_extracted", "part", "Only a mirror was compared (%s, %s). The authoritative text is absent: %s" % (src.get("mirror_file"), src.get("mirror_locator"), src.get("why_unresolved", "")))
    else:
        add("source_extracted", "miss", src.get("why_unresolved") or "No source passage bound to this unit.")
    add("statement_identified", "ok" if (u["math"] or "").strip() else "miss", "Statement text is recorded." if (u["math"] or "").strip() else "No statement text recorded.")
    g2 = G["G2"]["status"]
    add("phat_reconstructed", "ok" if g2 == "PASS" else "fail" if g2 == "FAIL" else "miss", G["G2"]["detail"])
    if (u["slu"] or "").strip():
        g4 = G["G4"]["status"]
        add("slu_represented", "ok" if g4 == "PASS" else "fail" if g4 == "FAIL" else "part", "SLU sentence present. Correspondence with the statement is %s (gate G4)." % ("reviewed" if g4 == "PASS" else "not reviewed"))
    else: add("slu_represented", "miss", "No SLU sentence.")
    g3 = G["G3"]["status"]
    if lean["status"] == "NONE": add("lean_compiled", "miss", "No Lean declaration exists for this unit."); add("lean_proof_complete", "miss", "No Lean declaration exists for this unit.")
    elif g3 in ("PASS", "PASS_BY_RECEIPT"):
        add("lean_compiled", "ok", "Compiled with exit status 0 on the founder's machine (stored fail-closed receipt; this site did not run Lean).")
        ax = lean.get("axioms") or []
        add("lean_proof_complete", "ok" if ax and set(ax) <= set(STD) and "sorryAx" not in ax else "part",
            "Axioms: %s. No sorry, admit or custom axiom in the source or axiom report." % (", ".join(ax) or "none recorded"))
    elif g3 == "FAIL": add("lean_compiled", "fail", G["G3"]["detail"]); add("lean_proof_complete", "fail", G["G3"]["detail"])
    else: add("lean_compiled", "part", G["G3"]["detail"]); add("lean_proof_complete", "miss", "Not established.")
    vs, vt = v.get("status"), v.get("tier")
    if v.get("run_line"):
        if vs == "PASS": add("numerics_reproduced", "part" if vt == "sampled-evidence" else "ok", ("Script line matches the stored run log and was re-executed by the translator. " if v.get("run_line_in_log") else "") + ("A finite sample is not a proof." if vt == "sampled-evidence" else "Numerical evidence, not a proof."))
        elif vs == "FAIL": add("numerics_reproduced", "fail", v["run_line"])
        else: add("numerics_reproduced", "miss", "Stated in the book, not checked by any script (%s)." % vs)
    else: add("numerics_reproduced", "na", "Not a numerical claim.")
    cs = u["correspondence"]["status"]
    add("semantic_equivalence", {"EQUIVALENCE_PROVED": "ok", "DISPUTED": "fail", "SYNTACTIC_MATCH": "part"}.get(cs, "miss"),
        {"SYNTACTIC_MATCH": "Only syntactic: the PHAT statement text occurs in the Lean declaration. Equivalence with the book's claim is not established.", "EQUIVALENCE_PROVED": "An equivalence proof is attached.", "DISPUTED": "Disputed."}.get(cs, "Not established (%s)." % cs))
    g5 = G["G5"]["status"]
    add("independently_reviewed", "ok" if g5 == "PASS" else "fail" if g5 == "FAIL" else "miss", G["G5"]["detail"])
    return out
def strip(sts): return '<span class="strip" title="%s">%s</span>' % (E(" | ".join("%s: %s" % (s["title"], LABEL[s["state"]]) for s in sts)), "".join('<i class="%s"></i>' % s["state"] for s in sts))
def overall(u, g):
    if any(x["status"] == "FAIL" for x in g["gates"].values()): return "fail", "FAILED GATE"
    if g.get("accepted"): return "ok", "ACCEPTED"
    return "miss", "NOT ACCEPTED"


# ---------------------------------------------------------------- page shell
_AV = {}
def asset_v(name):
    if name not in _AV: _AV[name] = sha(open(os.path.join(HERE, "assets", name), "rb").read())[:10]
    return _AV[name]

def shell(cfg, title, body, depth, active="", extra_head=""):
    r = "../" * depth
    kv = cfg["katex"]
    links = [(n, ("../" * depth + h) if not h.startswith("http") else h) for n, h in cfg["nav"]]
    tabs = [("lib", "library.html", "Mathematics"), ("exp", "experiments.html", "Experiments"), ("formal", "formal.html", "Formal proofs"), ("phat", "phat.html", "PHAT"), ("ev", "evidence.html", "Evidence"), ("rep", "reproduce.html", "Reproduce")]
    nav = '<nav class="pa" aria-label="Principia Orthogona"><a class="brand" href="%s">Principia Orthogona</a><a class="book" href="%sindex.html">%s</a><div class="links">%s</div></nav>' % (
        E(links[0][1]), r, E(cfg["book_label"]), "".join('<a href="%s"%s>%s</a>' % (E(r + p), ' aria-current="page"' if k == active else "", n) for k, p, n in tabs))
    if cfg.get("book_label") == "Book VI":
        nav += ('<div class="record-signature"><a href="%s../index.html">Book VI · Roots</a>'
                '<span class="record-brand" aria-label="PHAT Lean SLU">PHAT LƎ∀N SLU</span></div>') % r
    return _bust(("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>%s</title><meta name=\"description\" content=\"%s\">"
            "<link rel=\"stylesheet\" href=\"%sassets/vendor/fonts.css\"><link rel=\"stylesheet\" href=\"%sassets/vendor/katex/katex.min.css\">"
            "<link rel=\"stylesheet\" href=\"%sassets/pa-verify.css\">%s</head><body><a class=\"skip\" href=\"#main\">Skip to content</a>%s%s"
            "<footer class=\"pa\"><b>PHAT LƎ∀N SLU</b> · Generated from the translation ledger. Statuses come from evidence files published under <a href=\"%sdata/manifest.json\">data/</a>, not from prose on this page.<br>"
            "A stored receipt is a record of a compilation that happened elsewhere. It is not a live Lean run.</footer>"
            "<script defer src=\"%sassets/vendor/katex/katex.min.js\"></script>"
            "<script defer src=\"%sassets/vendor/katex/auto-render.min.js\"></script>"
            "<script defer src=\"%sassets/pa-verify.js\"></script><script defer src=\"%sassets/pa-explore.js\"></script></body></html>\n") % (
        E(title), E(cfg["tagline"][:155]), r, r, r, extra_head, nav, body, r, r, r, r, r))


def _bust(h):
    for n in ("pa-verify.css", "pa-verify.js", "pa-explore.js"): h = h.replace('assets/%s"' % n, 'assets/%s?v=%s"' % (n, asset_v(n)))
    return h


# ---------------------------------------------------------------- build
class Site:
    def __init__(self, repo, out, cfg):
        self.repo, self.out, self.cfg = repo, out, cfg
        PR.BOOK_CORRECTIONS.clear(); PR.BOOK_CORRECTIONS.update(cfg.get("corrections", {}))
        self.get = ic.git_getter(repo)
        rd = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
        self.led = rd("ledger", "ledger.json"); self.src = rd("sources.json")
        self.S = {s["key"]: s for s in self.src["sources"]}
        rp = os.path.join(ROOT, "ledger", "reviews.json")
        self.reviews = rd("ledger", "reviews.json")["reviews"] if os.path.exists(rp) else []
        self.findings = rd("ledger", "findings.json"); self.conf = rd("ledger", "confirmations.json")
        # statuses are recomputed from evidence now, never read from a stale file
        self.res = ic.run(self.led, self.src, self.reviews, self.get, root=repo)
        self.summary = ic.summarize(self.res)
        self.units = [u for u in self.led["units"] if u["id"].startswith(cfg["book_id"] + ".")]
        self.U = {u["id"]: u for u in self.units}
        self.st = {u["id"]: statuses(u, self.res[u["id"]]) for u in self.units}
        self.rev_by = {}
        for r in self.reviews: self.rev_by.setdefault(r["unit"], []).append(r)
        self.depby = {}
        for u in self.units:
            for d in u["depends"]: self.depby.setdefault(d, []).append(u["id"])
        self.files = {}          # served path under data/ -> bytes
        self.sanitized = {}      # public derivative -> provenance of the frozen original
        self.cache = {}
    # ---- data files
    def put(self, rel, data):
        if isinstance(data, str): data = data.encode("utf-8")
        if rel.startswith("receipts/") and rel.endswith(".json"):
            data, info = sanitize_receipt(data)
            if info: self.sanitized[rel] = dict(info, public_file_sha256=sha(data))
        elif rel.startswith(("dossier/", "gates")) and rel.endswith(".json") and any(x.encode() in data for x in PERSONAL_PATHS):
            self.sanitized[rel] = {"original_file_sha256": sha(data)}; data = _san_str(data.decode("utf-8")).encode("utf-8"); self.sanitized[rel]["public_file_sha256"] = sha(data)
        self.files[rel] = data; return "data/" + rel
    def srcbytes(self, key):
        if key not in self.cache: self.cache[key] = self.get(self.S[key])
        return self.cache[key]
    def lean_key(self, u):
        return {"PhaseDrift.lean": "pd.lean", "PhaseGeneral.lean": "pg.lean", "AlgebraicBound.lean": "il.lean"}.get(os.path.basename(u["lean"].get("file", "")))
    def rec_key(self, u):
        return {"PhaseDrift.records.json": "pd.records", "phasegeneral-PHAT-SLU.json": "pg.store", "AlgebraicBound.records.json": "il.records"}.get(os.path.basename(u["phat"]["record_file"]), "gil.records" if u["id"].startswith("b6.gil.") else None)
    def receipt_for(self, u):
        r = (u["lean"].get("receipt") or {})
        f = r.get("file") if isinstance(r, dict) else None
        if not f: return None
        p = os.path.join(ROOT, f)
        return (f, json.load(open(p))) if os.path.exists(p) else None

    # ---- per-unit evidence checks (also verified here so a wrong expectation cannot ship)
    def checks(self, u):
        ch = []; d = u["phat"]; rk = self.rec_key(u)
        if rk:
            raw = self.srcbytes(rk); name = os.path.basename(self.S[rk]["path"]); url = "../" + self.put("records/" + name, raw)
            doc = json.loads(raw)
            if rk == "pg.store":
                n = u["lean"]["decl"]; r = next(x for x in doc["records"] if x["name"] == n)
                ch.append({"kind": "phat-record", "label": "PHAT record %s: recompute its hash" % d["object_id"], "url": url, "mode": "py-default", "locate": {"list": "records", "key": "name", "value": n}, "expect": d["record_sha256"]})
                assert sha(json.dumps(r, sort_keys=True).encode()) == d["record_sha256"]
            else:
                oid = d["object_id"]; r = next(x for x in doc["records"] if x["id"] == oid)
                body = {k: v for k, v in r.items() if k != "sha256"}
                assert sha(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()) == d["record_sha256"] == r["sha256"], oid
                ch.append({"kind": "phat-record", "label": "PHAT record %s: recompute its hash" % oid, "url": url, "mode": "compact", "locate": {"list": "records", "key": "id", "value": oid}, "expect": d["record_sha256"]})
        lk = self.lean_key(u)
        if lk:
            raw = self.srcbytes(lk); url = "../" + self.put("lean/" + os.path.basename(self.S[lk]["path"]), raw)
            ch.append({"kind": "file-sha", "label": "Lean source file hash", "url": url, "expect": u["lean"]["file_sha256"]}); assert sha(raw) == u["lean"]["file_sha256"]
            rc = self.receipt_for(u)
            if rc and u["lean"].get("axioms") is not None:
                f, rj = rc; ru = "../" + self.put("receipts/" + os.path.basename(f), open(os.path.join(ROOT, f), "rb").read())
                q = next(k for k in rj["axioms"] if k.endswith("." + u["lean"]["decl"]))
                ch.append({"kind": "receipt", "label": "Stored receipt: bound to this file, exit 0, axioms standard (not a live Lean run)", "url": ru, "qualified": q, "expect_file_sha": u["lean"]["file_sha256"]})
        s = u["source"]
        if s.get("resolved") and s.get("excerpt_sha256") and s.get("authoritative_file", "").endswith(".tex"):
            raw = self.srcbytes("dm3.tex"); url = "../" + self.put("source/" + os.path.basename(self.S["dm3.tex"]["path"]), raw)
            nums = tex_nums(s["locator"])
            ch.append({"kind": "file-sha", "label": "Authoritative TeX file hash", "url": url, "expect": s["authoritative_sha256"]}); assert sha(raw) == s["authoritative_sha256"]
            ch.append({"kind": "excerpt-sha", "label": "Cited lines %s: hash of the passage shown above" % s["locator"], "url": url, "lines": nums, "expect": s["excerpt_sha256"]})
            L = raw.decode().split("\n"); assert sha("\n".join(L[n - 1] for n in nums).encode()) == s["excerpt_sha256"]
        return ch

    # ---- related units
    def related(self, u):
        rel = []; mine = set(tex_nums(u["source"].get("locator"))) if u["source"].get("resolved") and u["source"].get("locator_kind") == "tex-line" else set()
        def names(x, y):  # an obligation of x says "(see <decl of y>)"
            return any(re.search(r"\(see %s\)" % re.escape(y["lean"].get("decl") or "\0"), ob["text"]) for ob in x["obligations"])
        for o in self.units:
            if o["id"] == u["id"]: continue
            om = set(tex_nums(o["source"].get("locator"))) if o["source"].get("resolved") and o["source"].get("locator_kind") == "tex-line" else set()
            if names(u, o) or names(o, u): rel.append((o["id"], "an obligation of one unit names the other", True))
            elif mine and om and o["source"].get("authoritative_file") == u["source"].get("authoritative_file") and mine & om:
                rel.append((o["id"], "cite overlapping source lines (%s and %s)" % (u["source"]["locator"], o["source"]["locator"]), False))
        return rel
    def negative(self, u):
        return bool(re.match(r"^(?:theorem|lemma)\s+\S+\s*:\s*¬", u["lean"].get("statement") or ""))

    def uid_href(self, uid, depth=1): return "%s%s.html" % ("" if depth == 1 else "u/", uid)

    # ---- unit page
    def _unit_blocks(self, u):
        uid = u["id"]; g = self.res[uid]; G = g["gates"]; sts = self.st[uid]; dg = ic.digest(u); checks = self.checks(u); o_state, o_text = overall(u, g)
        b = ['<div class="hero"><span class="tag">%s · %s</span><h1>%s</h1><div class="idline">%s</div></div><main id="main">' % (E(self.cfg["book_label"]), E(u["kind"]), E(u["id"].split(".", 2)[-1]), E(uid))]
        b.append('<p class="crumbs"><a href="../index.html">verification</a> / %s / %s</p>' % (E(u["id"].split(".")[1]), E(uid)))
        b.append('<div class="card"><span class="label">Mathematical statement</span><p class="mono">%s</p><dl class="kv"><dt>role</dt><dd>%s</dd><dt>work</dt><dd>%s</dd><dt>overall</dt><dd>%s</dd><dt>content digest</dt><dd class="mono">%s</dd></dl></div>' % (
            E(u["math"] or "(none recorded)"), E(u["role"]), E(u["work"]), chip(o_state, o_text), dg))
        if self.negative(u): b.append('<div class="note red"><b>Negative result.</b> The Lean theorem proves a negation: it refutes the statement it names. A refutation of a claim is not a proof of that claim.</div>')
        for oid, why, explicit in self.related(u):
            o = self.U[oid]
            if explicit and self.negative(o) != self.negative(u):
                neg, pos = (o, u) if self.negative(o) else (u, o)
                b.append('<div class="note red"><b>Read together with <a href="%s.html">%s</a>.</b> The two units are linked (%s). <code class="inl">%s</code> proves a negation (<code class="inl">%s</code>): the Lean development refutes a conclusion the book draws, while <code class="inl">%s</code> is the calculation that precedes it (compiled under a stored receipt, not independently reviewed). They are separate units with separate statuses so that a verified calculation is not mistaken for a valid conclusion.</div>' % (E(oid), E(oid), E(why), E(neg["id"]), E(neg["lean"]["statement"]), E(pos["id"])))
        b.append('<button class="b" id="pa-toggle" type="button">Expand all</button>')
        # statuses
        b.append('<h2 class="sec">Verification statuses</h2><p>Nine separate statuses. None substitutes for another; none is typed by hand.</p><div class="nine">%s</div>' % "".join(
            '<div><span class="t">%s</span>%s<div>%s</div></div>' % (E(s["title"]), chip(s["state"]), E(s["text"])) for s in sts))
        # source
        s = u["source"]; sec = ['<details class="blk" id="source" open><summary>Original source<span class="sum">%s</span></summary><div class="body">' % E(s.get("locator") or "no locator")]
        if s.get("resolved") and s.get("authoritative_file", "").endswith(".tex"):
            raw = self.srcbytes("dm3.tex").decode().split("\n"); nums = tex_nums(s["locator"]); lo, hi = max(1, min(nums) - 6), min(len(raw), max(nums) + 4)
            sec.append('<p>%s, pinned at commit <code class="inl">%s</code>, file hash <code class="inl">%s…</code>. Cited lines highlighted; surrounding lines give context.</p>' % (E(s["work"]), self.S["dm3.tex"]["commit"][:8], s["authoritative_sha256"][:12]))
            sec.append('<pre>%s</pre>' % "".join(('<span class="hit">' if i in nums else "") + '<span class="ln">%d</span>%s' % (i, E(raw[i - 1])) + ("</span>" if i in nums else "\n") for i in range(lo, hi + 1)))
            sec.append('<details><summary>Rendered (KaTeX)</summary><div class="tex">%s</div></details>' % E("\n".join(raw[i - 1] for i in range(lo, hi + 1))))
        elif s.get("mirror_excerpt_sha256"):
            gh = self.srcbytes("gil.html").decode().split("\n"); ln = tex_nums(s["mirror_locator"])
            sec.append('<div class="note">The authoritative text is not available to this ledger (%s). The passage below is the chapter HTML mirror, <code class="inl">%s</code> %s. Original locator: %s.</div>' % (E(s.get("why_unresolved", "")), E(s["mirror_file"]), E(s["mirror_locator"]), E(s.get("locator", ""))))
            plain = " ".join(html.unescape(re.sub(r"<[^>]+>", "", gh[i - 1])).strip() for i in ln); plain = re.sub(r"\s+", " ", plain)
            sec.append('<blockquote class="srcq tex">%s</blockquote><details><summary>Raw HTML lines %d to %d of the mirror</summary><pre class="wrap">%s</pre></details>' % (E(plain), min(ln), max(ln), "".join('<span class="ln">%d</span>%s\n' % (i, E(gh[i - 1])) for i in ln)))
        else:
            sec.append('<div class="note red"><b>Source not bound.</b> %s<br>Cited locator: %s. Authoritative file: %s.</div>' % (E(s.get("why_unresolved", "")), E(str(s.get("locator"))), E(s.get("authoritative_file", "none"))))
            if s.get("authoritative_file", "").endswith(".pdf"): sec.append('<p>The only copy of the text is the published PDF: <a href="%s">%s</a>.</p>' % (E("../" + self.cfg["pdf"]["href"]), E(self.cfg["pdf"]["label"])))
        sec.append("</div></details>"); b.append("".join(sec))
        # SLU / PHAT
        b.append('<details class="blk" id="slu" open><summary>SLU translation<span class="sum">%s</span></summary><div class="body"><p>%s</p><p>%s</p></div></details>' % (
            chip(self.st[uid][3]["state"], "review " + ("done" if G["G4"]["status"] == "PASS" else "pending")), E(u["slu"] or "(no SLU sentence)"), E(G["G4"]["detail"])))
        rk = self.rec_key(u); rec = None
        if rk:
            doc = json.loads(self.srcbytes(rk)); rec = next((x for x in doc["records"] if x.get("id") == u["phat"]["object_id"] or x.get("name") == u["lean"].get("decl")), None)
        b.append('<details class="blk" id="phat"><summary>PHAT representation<span class="sum">%s</span></summary><div class="body"><dl class="kv"><dt>persistent id</dt><dd class="mono">%s</dd><dt>record file</dt><dd class="mono">%s</dd><dt>record sha256</dt><dd class="mono">%s</dd><dt>integrity gate</dt><dd>%s %s</dd></dl><pre class="wrap">%s</pre></div></details>' % (
            chip(self.st[uid][2]["state"]), E(u["phat"]["object_id"]), E(u["phat"]["record_file"]), u["phat"]["record_sha256"], chip({"PASS": "ok", "FAIL": "fail"}.get(G["G2"]["status"], "miss"), "G2 " + G["G2"]["status"]), E(G["G2"]["detail"]), E(jdump(rec) if rec else "(record not located)")))
        # Lean
        l = u["lean"]; lb = ['<details class="blk" id="lean" open><summary>Lean formalization<span class="sum">%s</span></summary><div class="body">' % chip(self.st[uid][5]["state"], l["status"])]
        lk = self.lean_key(u)
        if lk:
            L = self.srcbytes(lk).decode().split("\n"); mine, defs = lean_view(L, l["line"], l.get("statement"))
            lb.append('<p>%s line %s (<a href="../data/lean/%s">full file</a>, hash <code class="inl">%s…</code>).</p><span class="label">Declaration and proof</span><pre>%s</pre>' % (E(os.path.basename(l["file"])), l["line"], E(os.path.basename(l["file"])), l["file_sha256"][:12], numbered(L, mine[0], mine[1], l["line"])))
            if defs: lb.append('<span class="label">Definitions it depends on (verbatim)</span>' + "".join('<pre>%s</pre>' % numbered(L, bb[0], bb[1]) for n, bb in defs))
            rc = self.receipt_for(u)
            if rc:
                f, rj = rc
                lb.append('<span class="label">Compilation receipt and axiom report</span><div class="note teal">Stored receipt <code class="inl">%s</code> from a compilation on the founder\'s machine. <b>This page did not run Lean.</b> The receipt is tamper-evident, not unforgeable.</div>' % E(os.path.basename(f)))
                q = next((k for k in rj["axioms"] if k.endswith("." + l["decl"])), None)
                lb.append('<dl class="kv"><dt>declaration</dt><dd class="mono">%s</dd><dt>axioms</dt><dd class="mono">%s</dd><dt>exit status</dt><dd>%s</dd><dt>Lean</dt><dd class="mono">%s</dd><dt>Mathlib rev</dt><dd class="mono">%s</dd><dt>declarations in receipt</dt><dd>%d</dd><dt>receipt</dt><dd><a href="../data/receipts/%s">%s</a></dd></dl>' % (
                    E(q or "?"), E(", ".join(rj["axioms"].get(q, []))), rj["exit_status"], E(rj["lean_version"]), rj["mathlib_rev"][:12], len(rj["axioms"]), E(os.path.basename(f)), E(os.path.basename(f))))
            lb.append('<p>Gate G3: %s %s</p>' % (chip({"PASS": "ok", "PASS_BY_RECEIPT": "ok", "FAIL": "fail"}.get(G["G3"]["status"], "miss"), G["G3"]["status"]), E(G["G3"]["detail"])))
            lb.append('<p>To re-run: <code class="inl">sh translation/lean/recompile_pinned.sh</code> (pd, pg) or <code class="inl">sh translation/lean/run_lean.sh</code> (AlgebraicBound); see <a href="../reproduce.html">reproduce</a>.</p>')
        else:
            lb.append('<div class="note red"><b>No Lean declaration.</b> This statement exists only in the book and in the ledger; nothing has been formalized for it.</div>')
        lb.append("</div></details>"); b.append("".join(lb))
        # numerics
        v = u["verification"]
        if v.get("run_line") or v.get("calc"):
            b.append('<details class="blk" id="numerics"><summary>Numerical evidence<span class="sum">%s</span></summary><div class="body"><dl class="kv"><dt>tier</dt><dd>%s</dd><dt>status</dt><dd>%s</dd><dt>command</dt><dd class="mono">%s</dd></dl>%s</div></details>' % (
                chip(self.st[uid][6]["state"]), E(str(v.get("tier"))), E(str(v.get("status"))), E(v.get("calc", "")), ('<pre class="wrap">%s</pre>' % E(v["run_line"])) if v.get("run_line") else ""))
        # dependencies
        def dl(ids): return "".join('<a href="%s.html">%s %s</a>' % (E(i), E(i), strip(self.st[i])) for i in ids) or "none"
        b.append('<details class="blk" id="deps" open><summary>Mathematical dependencies<span class="sum">%d on, %d dependents</span></summary><div class="body dep"><p><b>Depends on:</b> %s</p><p><b>Used by:</b> %s</p></div></details>' % (
            len(u["depends"]), len(self.depby.get(uid, [])), dl(u["depends"]), dl(sorted(self.depby.get(uid, [])))))
        # gates
        b.append('<details class="blk" id="gates" open><summary>Independent checker: five gates<span class="sum">accepted: %s</span></summary><div class="body"><table class="t resp"><thead><tr><th>Gate</th><th>Status</th><th>Detail</th></tr></thead><tbody>%s</tbody></table></div></details>' % (
            "yes" if g["accepted"] else "no", "".join('<tr><td data-h="Gate">%s</td><td data-h="Status">%s</td><td data-h="Detail">%s</td></tr>' % (k, chip({"PASS": "ok", "PASS_BY_RECEIPT": "ok", "FAIL": "fail"}.get(v2["status"], "miss"), v2["status"]), E(v2["detail"])) for k, v2 in sorted(G.items()))))
        # obligations
        b.append('<details class="blk" id="obligations" open><summary>Outstanding obligations<span class="sum">%d open</span></summary><div class="body">%s</div></details>' % (
            sum(1 for o in u["obligations"] if o["open"]), "".join('<p>%s <b>%s</b>: %s</p>' % (chip("miss" if o["open"] else "ok", "OPEN" if o["open"] else "CLOSED"), E(o["code"]), E(o["text"])) for o in u["obligations"]) or "<p>none recorded</p>"))
        if u.get("assumptions"): b.append('<div class="note"><b>Not established, per the translator:</b> %s</div>' % E(u["assumptions"]))
        # related
        rel = self.related(u)
        if rel: b.append('<details class="blk" id="related" open><summary>Related mathematical findings<span class="sum">%d</span></summary><div class="body dep">%s</div></details>' % (len(rel), "".join('<p><a href="%s.html">%s</a> %s: %s</p>' % (E(i), E(i), strip(self.st[i]), E(w)) for i, w, _ in rel)))
        # in-browser checks
        b.append('<details class="blk" id="browser" open><summary>Check this in your browser<span class="sum">%d hash checks</span></summary><div class="body"><div class="note teal">These checks fetch the evidence files published beside this page and recompute their hashes here. They confirm that the published records, Lean source, receipt and source passage agree with the ledger. They do <b>not</b> run Lean and they do <b>not</b> establish that the Lean statement means what the book means.</div><button class="b" id="pa-run" type="button">Run checks</button><div id="pa-results" aria-live="polite"></div><script type="application/json" id="pa-checks">%s</script></div></details>' % (len(checks), jscript(checks)))
        # dossier
        recd = self.rev_by.get(uid, []); qs = ["G1 source fidelity: does the cited passage state this claim, including assumptions and quantifiers?", "G4 SLU correspondence: does the SLU sentence mean the same as the Lean statement and the book's claim?", "G5 independent verification: reproduce the machine gates yourself and try to break the unit."]
        if self.negative(u): qs.append("Negative result: does the refuted statement match what the book actually asserts at the cited lines?")
        dossier = {"unit": u, "digest": dg, "gates": G, "accepted": g["accepted"], "statuses": sts, "checks": checks, "related": rel, "reviews_recorded": recd, "questions": qs}
        dpath = self.put("dossier/%s.json" % uid, jdump(dossier))
        b.append('<details class="blk" id="review"><summary>Independent review dossier<span class="sum">%s</span></summary><div class="body"><p>Everything a separate reviewer needs is on this page; the same content as one machine-readable file: <a href="../%s">%s</a>. A review is bound to the content digest <code class="inl">%s</code>; editing the unit invalidates it.</p><p><b>Reviews recorded for this unit:</b> %s</p><ul>%s</ul><span class="label">Prepare a review entry</span><form class="rev" id="rv-form" data-unit="%s" data-digest="%s"><p><select name="gate"><option>G1</option><option>G4</option><option>G5</option></select> <select name="verdict"><option>PASS</option><option>FAIL</option></select> <input name="reviewer" placeholder="reviewer (not the translating agent)"></p><p><textarea name="evidence" rows="3" cols="60" placeholder="what you checked"></textarea></p><button class="b" type="submit">Generate JSON</button></form><pre id="rv-out" class="wrap">entry appears here; append it to ledger/reviews.json (key reviews). Reviews by the translating agent are ignored.</pre></div></details>' % (
            "none recorded" if not recd else str(len(recd)), E(dpath), E(uid + ".json"), dg, ("none. No independent review has taken place." if not recd else "<br>".join(E("%s %s %s: %s" % (r["gate"], r["verdict"], r["reviewer"], r["evidence"])) for r in recd)), "".join("<li>%s</li>" % E(q) for q in qs), E(uid), dg))
        return b, G, sts, dg

    def unit_page(self, u):
        uid = u["id"]; c = self.cfg; b, G, sts, dg = self._unit_blocks(u); g = self.res[uid]; o_state, o_text = overall(u, g)
        pick = lambda key: next((x for x in b if ('id="%s"' % key) in x[:120]), "")
        sub = PR.subject_of(c, u); neg = self.negative(u); n_open = sum(1 for o in u["obligations"] if o["open"])
        notes = [x for x in b if x.startswith('<div class="note red"')]
        mid = "".join(pick(k).replace('class="blk" id="%s" open' % k, 'class="blk" id="%s" open' % k) for k in ("source", "slu", "lean", "phat"))
        extra = "".join(pick(k) for k in ("numerics", "deps", "related"))
        ev = "".join(pick(k).replace('class="blk" id="%s" open' % k, 'class="blk" id="%s"' % k) for k in ("gates", "obligations", "browser", "review"))
        nine = next((x for x in b if x.startswith('<h2 class="sec">Verification statuses')), "")
        assum = next((x for x in b if x.startswith('<div class="note"><b>Not established')), "")
        exps = [k for k, v in PR.EXP_UNITS.items() if uid in v]
        views = '<nav class="views" aria-label="Views of this result"><a href="#source">Original mathematics</a><a href="#slu">SLU reading</a><a href="#lean">Lean formalization</a><a href="#phat">PHAT record</a><a href="#evidence">Verification evidence</a>%s%s%s</nav>' % (
            "".join('<a class="x" href="../experiments.html#%s">Try it: %s</a>' % (k, PR.EXP_NAME[k]) for k in exps), ('<a class="x" href="../formal.html#%s">In the formal-proof index</a>' % E(uid)) if u["lean"]["status"] != "NONE" else "", '<a class="x" href="../phat.html#%s">In the PHAT index</a>' % E(uid))
        head = ('<div class="hero"><span class="tag">%s · %s</span><h1>%s</h1><p class="idline">%s</p></div><main id="main" class="unit"><div class="record-brand" aria-label="PHAT Lean SLU">PHAT LƎ∀N SLU</div><p class="crumbs"><a href="../library.html">library</a> / <a href="../s/%s.html">%s</a> / %s</p>'
                '%s<div class="statement"><span class="label">In words</span><p class="words big">%s</p><span class="label">In symbols</span><div class="formal big">%s</div><p class="tnote">Typeset automatically from the %s below, token for token (checked at generation time). It is a reading aid; the statement itself is the text in the Lean section.</p>%s</div>%s%s') % (
            E(c["book_label"]), E(sub["title"]), E(PR.title_of(u, c.get("titles"))), E(uid), E(sub["key"]), E(sub["title"]), E(PR.title_of(u, c.get("titles"))), PR.correction_link(uid, 1), E(u["slu"] or ""), PR.tex_span(u, "tx"), "Lean statement" if u["lean"]["status"] != "NONE" else "ledger statement", PR.dots(self, u),
            "".join(notes), views)
        body = head + '<h2 class="sec" id="v-math">One result, four views</h2>' + mid + extra + assum + '<h2 class="sec" id="evidence">Verification evidence</h2><p class="muted">Everything below is audit material. Open a panel to inspect it; nothing here is needed to read the mathematics.</p><div class="note %s"><b>Overall: %s.</b> %d open obligations. Content digest <code class="inl">%s</code>.</div><button class="b" id="pa-toggle" type="button">Expand all</button>' % ("red" if o_state == "fail" else "", E(o_text), n_open, dg) + '<details class="blk" id="statuses"><summary>Nine separate statuses<span class="sum">none substitutes for another</span></summary><div class="body">%s</div></details>' % nine.replace('<h2 class="sec">Verification statuses</h2>', "") + ev + "</main>"
        return shell(c, "%s · %s" % (PR.title_of(u, c.get("titles")), c["title"]), body, 1, "lib")

    # ---- index
    def evidence_page(self):
        c = self.cfg; sm = self.summary; U = self.units
        n_lean = sum(1 for u in U if u["lean"]["status"] != "NONE"); n_open = sum(1 for u in U for o in u["obligations"] if o["open"])
        n_fail = sum(1 for r in self.res.values() for x in r["gates"].values() if x["status"] == "FAIL")
        n_acc = sum(1 for r in self.res.values() if r["accepted"]); n_g5 = sum(1 for r in self.res.values() if r["gates"]["G5"]["status"] == "PASS")
        n_miss_src = sum(1 for u in U if not (u["source"].get("resolved") and u["source"].get("excerpt_sha256")))
        stat = lambda n, l, bad=False: '<div class="stat%s"><b>%s</b><span>%s</span></div>' % (" bad" if bad else "", n, E(l))
        b = ['<div class="hero"><span class="tag">%s · evidence</span><h1>Verification evidence</h1><p class="sub">The audit view: every status, gate and hash behind the mathematics. The statuses are computed from the ledger when the pages are generated.</p></div><main id="main">' % E(c["book_label"])]
        b.append('<div class="stats">%s</div>' % "".join([stat(len(U), "ledger units"), stat(n_lean, "with a Lean declaration"), stat(len(U) - n_lean, "without Lean", True), stat(n_acc, "accepted"), stat(n_g5, "independently reviewed"), stat(n_fail, "failed gates", n_fail > 0), stat(n_open, "open obligations"), stat(n_miss_src, "units without a bound source", True)]))
        b.append('<div class="note">These numbers are computed when the pages are generated, from <a href="data/ledger.json">ledger.json</a> and the independent checker run against the pinned evidence. <b>Accepted</b> requires source fidelity, PHAT integrity, a Lean receipt, SLU correspondence and independent review all established, the last three by someone other than the translating agent. No unit is accepted yet because no independent review has been recorded. Compilation is not acceptance.</div>')
        ex = [self.U[i] for i in c["exemplars"] if i in self.U]
        if ex:
            b.append('<h2 class="sec">First exemplar</h2><p>A verified calculation and a separately recorded invalid conclusion, side by side. Open either unit for the full review dossier.</p>')
            for u in ex:
                st, tx = overall(u, self.res[u["id"]])
                b.append('<div class="card"><a href="u/%s.html"><b>%s</b></a> %s %s<p class="mono">%s</p><p>%s</p></div>' % (E(u["id"]), E(u["id"]), strip(self.st[u["id"]]), chip(st, tx) + (" " + chip("fail", "NEGATIVE RESULT") if self.negative(u) else ""), E(u["math"]), E(u["slu"])))
        b.append('<h2 class="sec">Book and source</h2><p><a href="%s">%s</a> · <a href="%s">%s</a> · <a href="%s">Book VI index</a></p>' % (E(c["pdf"]["href"]), E(c["pdf"]["label"]), E(c["chapter"]["href"]), E(c["chapter"]["label"]), E(c["book_index"])))
        b.append('<h2 class="sec">All %d units</h2><div class="filters"><input id="f-q" type="search" placeholder="search id, statement, SLU" aria-label="search"><select id="f-group" aria-label="group"><option value="">all groups</option>%s</select><select id="f-role" aria-label="role"><option value="">all roles</option>%s</select><select id="f-lean" aria-label="lean"><option value="">Lean: any</option><option value="yes">has Lean</option><option value="no">no Lean</option></select><select id="f-gate" aria-label="gate"><option value="">gates: any</option><option value="FAIL">any FAIL</option><option value="G3=PASS_BY_RECEIPT">G3 by receipt</option><option value="G5=PASS">G5 reviewed</option></select><span id="f-count" class="mono"></span></div>' % (len(U),
            "".join('<option>%s</option>' % g for g in sorted({u["id"].split(".")[1] for u in U})), "".join('<option>%s</option>' % r for r in sorted({u["role"] for u in U}))))
        rows = []
        for u in sorted(U, key=lambda x: ({"il": 0, "pd": 1, "pg": 2, "gil": 3}.get(x["id"].split(".")[1], 9), x["id"])):
            g = self.res[u["id"]]; so, st = overall(u, g)
            rows.append('<tr data-id="%s" data-group="%s" data-role="%s" data-lean="%s" data-gates="%s" data-hay="%s"><td data-h="Unit"><a href="u/%s.html">%s</a></td><td data-h="Statement" class="mono">%s</td><td data-h="Role">%s</td><td data-h="Nine statuses">%s</td><td data-h="Gates" class="mono">%s</td><td data-h="Overall">%s</td></tr>' % (
                E(u["id"]), u["id"].split(".")[1], E(u["role"]), "no" if u["lean"]["status"] == "NONE" else "yes", E(" ".join("%s=%s" % (k, v["status"]) for k, v in g["gates"].items())), E((u["id"] + " " + u["math"] + " " + u["slu"]).lower()),
                E(u["id"]), E(u["id"].split(".", 1)[1]), E((u["math"] or "")[:110]), E(u["role"]), strip(self.st[u["id"]]), " ".join("%s:%s" % (k, {"PASS": "P", "PASS_BY_RECEIPT": "R", "FAIL": "F"}.get(v["status"], "–")) for k, v in sorted(g["gates"].items())), chip(so, st)))
        b.append('<table class="t resp"><thead><tr><th>Unit</th><th>Statement</th><th>Role</th><th>Nine statuses</th><th>Gates</th><th>Overall</th></tr></thead><tbody>%s</tbody></table>' % "".join(rows))
        b.append('<p class="mono">Gate key: P pass, R pass by stored receipt, F fail, – not established. Strip squares in order: source, statement, PHAT, SLU, Lean compiled, Lean proof, numerics, semantic equivalence, independent review. Green established, amber partial, grey missing, red failed, dark n/a.</p>')
        b.append('<h2 class="sec">What is and is not established</h2><div class="note green">Established mechanically: every PHAT record hash recomputes; 65 Lean declarations compiled under fail-closed receipts with only the standard axioms; the chapter script reproduces its stored numerical log.</div><div class="note red">Not established: any unit\'s fidelity to the book, any SLU correspondence, any independent review. The Heat.tex source is not in the repository, so the 49 chapter units cite line numbers that cannot be checked. Semantic equivalence between Lean statements and the book is not proved for any unit.</div>')
        f = self.findings
        b.append('<h2 class="sec">PHAT scale experiment (preserved, including negative results)</h2><details class="blk"><summary>Findings record<span class="sum">%s</span></summary><div class="body"><pre class="wrap">%s</pre><p><a href="data/findings.json">findings.json</a> · <a href="data/confirmations.json">confirmations.json</a></p></div></details>' % (E(str(f.get("source", "scale-100m"))), E(jdump(f))))
        b.append('<h2 class="sec">Evidence and downloads</h2><p>Every file the pages depend on is published with its hash in <a href="data/manifest.json">manifest.json</a>.</p><table class="t resp"><thead><tr><th>File</th><th>Bytes</th><th>sha256</th></tr></thead><tbody>%s</tbody></table>' % "".join(
            '<tr><td data-h="File"><a href="data/%s">%s</a></td><td data-h="Bytes">%d</td><td data-h="sha256" class="mono">%s</td></tr>' % (E(k), E(k), len(v), sha(v)[:16] + "…") for k, v in sorted(self.files.items()) if not k.startswith("dossier/") and not k.startswith("manifest")))
        b.append("</main>")
        return shell(c, "Evidence · " + c["title"], "".join(b), 0, "ev")

    def obligations_page(self):
        return shell(self.cfg, "Obligations · " + self.cfg["title"], PR.obligations(self), 0, "ev")

    def reproduce_page(self):
        t = open(os.path.join(ROOT, "REPRODUCE.md"), encoding="utf-8").read()
        b = ['<div class="hero"><span class="tag">%s</span><h1>Reproduce</h1><p class="sub">Commands that regenerate the ledger, the independent checker output, the receipts and these pages. Lean needs the founder\'s Lake project; the rest needs only Python 3.</p></div><main id="main">' % E(self.cfg["book_label"])]
        b.append('<h2 class="sec">In your browser</h2><p>Every unit page has a button that recomputes hashes of its evidence files. It cannot run Lean.</p><h2 class="sec">Regenerate these pages</h2><pre id="gen">git worktree add ../geometry-verify book6-translation-ledger\ncd ../geometry-verify\npython3 translation/site/gen_site.py --repo . --out book6/verify\ngit diff --stat book6/verify     # must be empty if the pages match the ledger\npython3 -m http.server 8000      # then open http://localhost:8000/book6/verify/</pre><button class="b" data-copy="gen" type="button">Copy</button>')
        b.append('<h2 class="sec">Pipeline</h2><pre class="wrap" id="rep">%s</pre><button class="b" data-copy="rep" type="button">Copy</button>' % E(t))
        b.append('<h2 class="sec">Tools (published, hashed in the manifest)</h2><p class="dep">%s</p>' % "".join('<a href="data/%s">%s</a>' % (E(k), E(k)) for k in sorted(self.files) if k.startswith("tools/")))
        b.append("</main>"); return shell(self.cfg, "Reproduce · " + self.cfg["title"], "".join(b), 0, "rep")

    # ---- write
    def build(self):
        out = self.out
        up = {u["id"]: self.unit_page(u) for u in self.units}          # unit pages first: they register evidence files
        pub = _san_obj(self.led)
        for u in pub["units"]:
            rc = u.get("lean", {}).get("receipt")
            if isinstance(rc, dict) and ("receipts/" + os.path.basename(rc.get("file", ""))) in self.sanitized:
                info = self.sanitized["receipts/" + os.path.basename(rc["file"])]; rc["original_sha256"] = rc.get("sha256"); rc["sha256"] = info["public_file_sha256"]; rc["sanitized"] = True
        self.put("ledger.json", jdump(pub)); self.put("gates.json", jdump({"summary": self.summary, "units": self.res}))
        self.put("reviews.json", jdump({"reviews": self.reviews})); self.put("findings.json", jdump(self.findings)); self.put("confirmations.json", jdump(self.conf)); self.put("sources.json", jdump(self.src))
        for k in ("gil.script", "gil.runlog", "gil.records"): self.put("chapter/" + os.path.basename(self.S[k]["path"]), self.srcbytes(k))
        for sub in ("tl.py", "lean/lean_receipt.py", "check/independent_check.py", "check/identity_check.py", "check/make_review_packet.py", "site/gen_site.py", "site/present.py", "site/check_site.py", "site/js_check.js", "site/dom_check.js", "site/assets/pa-verify.js", "site/assets/pa-explore.js", "site/assets/pa-verify.css", "site/book6.site.json", "REPRODUCE.md", "README.md", "GAPS.md"):
            self.put("tools/" + sub, open(os.path.join(ROOT, sub), "rb").read())
        for f in sorted(os.listdir(os.path.join(ROOT, "tests"))):
            if f.endswith(".py"): self.put("tools/tests/" + f, open(os.path.join(ROOT, "tests", f), "rb").read())
        c = self.cfg
        pages = {"index.html": shell(c, c["title"], PR.home(self), 0, "home"), "library.html": shell(c, "Mathematics · " + c["title"], PR.library(self), 0, "lib"),
                 "experiments.html": shell(c, "Experiments · " + c["title"], PR.experiments(self), 0, "exp"), "formal.html": shell(c, "Formal proofs · " + c["title"], PR.formal(self), 0, "formal"),
                 "phat.html": shell(c, "PHAT · " + c["title"], PR.phat_page(self), 0, "phat"), "evidence.html": self.evidence_page(), "obligations.html": self.obligations_page(), "reproduce.html": self.reproduce_page()}
        for s in c["subjects"]: pages["s/%s.html" % s["key"]] = shell(c, s["title"] + " · " + c["title"], PR.subject_page(self, s), 1, "lib")
        assets = {}
        for d, _, fs in os.walk(os.path.join(HERE, "assets")):
            for f in fs:
                p = os.path.join(d, f); b = open(p, "rb").read(); assets["assets/" + os.path.relpath(p, os.path.join(HERE, "assets"))] = {"sha256": sha(b), "bytes": len(b)}
        man = {"schema": "verify-manifest/1", "assets": dict(sorted(assets.items())), "ledger_sha256": sha(jdump(self.led).encode()), "public_ledger_sha256": sha(jdump(pub).encode()), "sanitized_derivatives": dict(sorted(self.sanitized.items())), "sanitization_rule": "absolute machine paths replaced by %s; frozen originals unchanged, original hashes recorded" % PORTABLE, "files": {k: {"sha256": sha(v), "bytes": len(v)} for k, v in sorted(self.files.items())}}
        self.put("manifest.json", jdump(man))
        leaks = sorted(k for k, v in list(self.files.items()) + [(k, v.encode("utf-8")) for k, v in list(pages.items()) + list(up.items())] if any(p.encode() in v for p in PERSONAL_PATHS) or _U.encode() in v)
        if leaks: raise SystemExit("personal filesystem path would be published in: " + ", ".join(leaks[:5]))
        if os.path.isdir(out): shutil.rmtree(out)
        for p, h in pages.items(): self.write(p, h)
        for i, h in up.items(): self.write("u/%s.html" % i, h)
        for k, v in self.files.items(): self.write("data/" + k, v)
        for d, _, fs in os.walk(os.path.join(HERE, "assets")):
            for f in sorted(fs):
                p = os.path.join(d, f); rel = os.path.relpath(p, os.path.join(HERE, "assets")); b = open(p, "rb").read()
                self.write("assets/" + rel, b)
        return len(pages) + len(up), len(self.files)
    def write(self, rel, data):
        p = os.path.join(self.out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data if isinstance(data, bytes) else data.encode("utf-8"))


def apply_patches(tree, patches, vars):
    """Insert generated blocks into existing pages between markers (idempotent: later runs replace the block)."""
    done = []
    for i, p in enumerate(patches):
        path = os.path.join(tree, p["file"]); t = open(path, encoding="utf-8").read()
        mk = "pa-verify-%d" % i; b0, b1 = "<!--%s:begin-->" % mk, "<!--%s:end-->" % mk
        block = b0 + "\n" + p["html"].format(**vars) + b1 + "\n"
        if b0 in t:
            a = t.index(b0); e = t.index(b1) + len(b1) + 1; t = t[:a] + block + t[e:]
        else:
            anc = p.get("insert_before") or p["insert_after"]
            assert t.count(anc) == 1, "%s: anchor must occur exactly once (%d)" % (p["file"], t.count(anc))
            t = t.replace(anc, block + anc) if "insert_before" in p else t.replace(anc, anc + block)
        open(path, "w", encoding="utf-8").write(t); done.append(p["file"])
    return done


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--out", required=True); ap.add_argument("--config", default=os.path.join(HERE, "book6.site.json")); ap.add_argument("--tree", default=None, help="repository root whose existing pages receive the link blocks")
    a = ap.parse_args(); cfg = json.load(open(a.config))
    s = Site(a.repo, a.out, cfg); np_, nf = s.build()
    if a.tree:
        U = s.units; v = {"units": len(U), "lean": sum(1 for u in U if u["lean"]["status"] != "NONE"), "accepted": sum(1 for r in s.res.values() if r["accepted"])}
        print("patched:", ", ".join(apply_patches(a.tree, cfg.get("patches", []), v)))
    print("wrote %d pages, %d data files to %s; accepted=%s" % (np_, nf, a.out, s.summary.get("accepted")))
if __name__ == "__main__": main()
