#!/usr/bin/env python3
"""Independent checker for the translation ledger.

Deliberately shares no code with tl.py (it does not import it).  It reads the
pinned sources, re-derives every claim it can from raw bytes, and compares the
result with what the ledger asserts.  It produces five separate gates per unit:

  G1 source fidelity       G2 PHAT integrity       G3 Lean verification
  G4 SLU correspondence    G5 independent verification

Gate values: PASS, PASS_BY_RECEIPT (G3 only: relies on a stored axiom receipt,
not a compile by this checker), FAIL, NOT_ESTABLISHED (no evidence, or the
question is not mechanically decidable).  G1, G4 and G5 can only be PASS through
a recorded review by a reviewer other than the translating agent, bound to the
unit's content digest.  A gate never inherits another gate's result.
ACCEPTED requires G1, G2, G4, G5 = PASS and G3 in (PASS, PASS_BY_RECEIPT).

Usage: python3 independent_check.py --repo <git repo> [--out gates.json]
"""
import argparse, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TRANSLATOR = {"claude", "sonnet 5.5", "sonnet-5.5", "claude sonnet 5.5"}


def sha(b): return hashlib.sha256(b).hexdigest()


def git_getter(repo):
    def get(src):
        if src["commit"] == "LOCAL":
            return open(os.path.join(ROOT, src["path"]), "rb").read()
        return subprocess.run(["git", "-C", repo, "show", src["commit"] + ":" + src["path"]], capture_output=True, check=True).stdout
    return get


def strip_lean_comments(t):
    t = re.sub(r"/-.*?-/", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
    return re.sub(r"--[^\n]*", "", t)


def lean_index(text):
    out = {}
    for i, l in enumerate(text.split("\n")):
        m = re.match(r"\s*(?:private\s+|protected\s+|noncomputable\s+)*(?:theorem|lemma|def|abbrev)\s+([A-Za-z0-9_.']+)", l)
        if m:
            out[m.group(1)] = i + 1
    return out


def lean_statement(text, line):
    L = text.split("\n"); buf = []
    for j in range(line - 1, len(L)):
        buf.append(L[j].strip())
        if ":=" in L[j]: break
    return re.sub(r"\s+", " ", " ".join(buf).split(":=")[0].strip())


def axioms(out):
    d = {}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        d[m.group(1)] = sorted(x.strip() for x in m.group(2).split(",") if x.strip())
    for m in re.finditer(r"'([^']+)' does not depend on any axioms", out):
        d[m.group(1)] = []
    return d


def digest(u):
    k = {"x": u["source"].get("excerpt_sha256"), "m": u["math"], "s": u["slu"], "l": u["lean"].get("statement"),
         "f": u["lean"].get("file_sha256"), "d": sorted(u["depends"])}
    return sha(json.dumps(k, sort_keys=True).encode())[:16]


def gate(status, detail): return {"status": status, "detail": detail}


def review_gate(u, g, reviews, dg):
    best = None
    for r in reviews:
        if r["unit"] != u["id"] or r["gate"] != g: continue
        if r["reviewer"].strip().lower() in TRANSLATOR:
            best = best or gate("NOT_ESTABLISHED", "review by the translating agent does not count"); continue
        if r.get("digest") != dg:
            best = gate("NOT_ESTABLISHED", "review %s is of an older version of this unit (digest differs)" % r.get("reviewer")); continue
        if r["verdict"] == "PASS" and r.get("evidence"):
            return gate("PASS", "reviewed by %s" % r["reviewer"])
        if r["verdict"] == "FAIL":
            return gate("FAIL", "reviewer %s: %s" % (r["reviewer"], r.get("evidence", "")))
    return best or gate("NOT_ESTABLISHED", "no independent review recorded")


def qualified(src):
    ns, out = [], []
    for line in strip_lean_comments(src).split("\n"):
        m = re.match(r"\s*namespace\s+([\w.']+)", line)
        if m: ns.append(m.group(1)); continue
        if re.match(r"\s*(?:noncomputable\s+)?section\b", line): ns.append(None); continue
        if re.match(r"\s*end\b", line) and ns: ns.pop(); continue
        m = re.match(r"\s*(?:private\s+|protected\s+)*(?:theorem|lemma)\s+([\w.']+)", line)
        if m: out.append(".".join([x for x in ns if x] + [m.group(1)]))
    return out


def aug_text(src):
    have = set(re.findall(r"(?m)^\s*#print\s+axioms\s+([\w.']+)", src))
    add = [n for n in qualified(src) if n not in have]
    return src + ("\n-- appended by lean_receipt.py (augmented receipt)\n" + "\n".join("#print axioms " + n for n in add) + "\n" if add else "")


def v2_table(path, srcb, root):
    """Independently re-judge a lean-receipt/2 file; return its axiom table or None."""
    if not os.path.exists(path): return None
    try:
        r = json.load(open(path, encoding="utf-8"))
        body = {k: v for k, v in r.items() if k != "body_sha256"}
        text = aug_text(srcb.decode()) if r.get("augmented") else srcb.decode()
        out = r.get("output", "")
        ok = (r.get("schema") == "lean-receipt/2" and r.get("status") == "OK" and r.get("exit_status") == 0 and r.get("file_sha256") == sha(srcb)
              and r.get("body_sha256") == sha(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
              and r.get("output_sha256") == sha(out.encode()) and r.get("lean_version") and r.get("mathlib_rev") and r.get("command")
              and (not r.get("augmented") or r.get("augmented_sha256") == sha(text.encode()))
              and not re.search(r"(?m)(^|\s)error(\(|:)", out) and "uses 'sorry'" not in out)
        names = re.findall(r"'([^']+)' (?:depends on axioms|does not depend)", out)
        ok = ok and sorted(names) == sorted(qualified(text)) and len(names) == len(set(names))
        for tok in ("sorry", "admit", "axiom", "native_decide"):
            if re.search(r"(?<![A-Za-z0-9_])" + tok + r"(?![A-Za-z0-9_])", strip_lean_comments(text)): ok = False
        tab = axioms(out)
        allowed = {"propext", "Classical.choice", "Quot.sound"}
        ok = ok and tab == {k: sorted(v) for k, v in r.get("axioms", {}).items()} and all(set(v) <= allowed for v in tab.values())
        if ok and root:
            cfg = {f: sha(open(os.path.join(root, f), "rb").read()) for f in ("lakefile.lean", "lakefile.toml", "lake-manifest.json", "lean-toolchain") if os.path.isfile(os.path.join(root, f))}
            ok = cfg == r.get("config_sha256")
            for mod, d in (r.get("local_dependencies") or {}).items():
                pth = os.path.join(root, d["path"]); ok = ok and os.path.isfile(pth) and sha(open(pth, "rb").read()) == d["sha256"]
        return tab if ok else "INVALID"
    except Exception:
        return "INVALID"


def run(ledger, sources, reviews, get, root=None):
    S = {s["key"]: s for s in sources["sources"]}
    raw, pin_bad = {}, {}
    for k, s in S.items():
        try:
            b = get(s)
        except Exception as e:
            b = b""; pin_bad[k] = "unreadable"
        raw[k] = b
        if b and sha(b) != s["sha256"]: pin_bad[k] = "sha256 differs from pin"
    ids = {u["id"] for u in ledger["units"]}
    recs = {}
    for k in ("gil.records", "pd.records", "il.records"):
        for r in json.loads(raw[k] or b'{"records":[]}')["records"]: recs[(k.split(".")[0], r["id"])] = r
    ill = raw["il.lean"].decode()
    ax_il = {}
    rcp = os.path.join(ROOT, "lean", "AlgebraicBound.receipt.json")
    if os.path.exists(rcp):  # independent re-judgement of the receipt: no reliance on the translator's tooling
        try:
            r = json.load(open(rcp, encoding="utf-8")); b = raw["il.lean"]
            body = {k: v for k, v in r.items() if k != "body_sha256"}
            ok = (r.get("status") == "OK" and r.get("exit_status") == 0 and r.get("file_sha256") == sha(b)
                  and r.get("body_sha256") == sha(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
                  and r.get("output_sha256") == sha(r.get("output", "").encode()) and r.get("lean_version") and r.get("mathlib_rev") and r.get("command")
                  and not re.search(r"(?m)(^|\s)error(\(|:)", r.get("output", "")) and "uses 'sorry'" not in r.get("output", ""))
            tab = axioms(r.get("output", ""))
            names = re.findall(r"'([^']+)' (?:depends on axioms|does not depend)", r.get("output", ""))
            ok = ok and r.get("schema") == "lean-receipt/2" and sorted(names) == sorted(qualified(raw["il.lean"].decode())) and len(names) == len(set(names))
            if root and ok:
                cfg = {f: sha(open(os.path.join(root, f), "rb").read()) for f in ("lakefile.lean", "lakefile.toml", "lake-manifest.json", "lean-toolchain") if os.path.isfile(os.path.join(root, f))}
                ok = ok and cfg == r.get("config_sha256")
                for mod, d in (r.get("local_dependencies") or {}).items():
                    pth = os.path.join(root, d["path"]); ok = ok and os.path.isfile(pth) and sha(open(pth, "rb").read()) == d["sha256"]
            allowed = {"propext", "Classical.choice", "Quot.sound"}
            if ok and tab == {k: sorted(v) for k, v in r.get("axioms", {}).items()} and all(set(v) <= allowed for v in tab.values()): ax_il = tab
        except Exception:
            ax_il = {}
    pdl = raw["pd.lean"].decode(); pgl = raw["pg.lean"].decode()
    pg_store = {r["name"]: r for r in json.loads(raw["pg.store"] or b'{"records":[]}')["records"]}
    ax_pd = axioms(raw["pd.axioms"].decode())
    ax_pg = {}
    for c in json.loads(raw["pg.receipt"] or b'{"commands":[]}')["commands"]: ax_pg.update(axioms(c[2]))
    v2_pd = v2_table(os.path.join(ROOT, "receipts", "PhaseDrift.receipt.json"), raw["pd.lean"], root)
    v2_pg = v2_table(os.path.join(ROOT, "receipts", "PhaseGeneral.receipt.json"), raw["pg.lean"], root)
    if isinstance(v2_pd, dict): ax_pd = v2_pd
    if isinstance(v2_pg, dict): ax_pg = v2_pg
    runlog = raw["gil.runlog"].decode()
    tex = raw["dm3.tex"].decode()
    out = {}
    for u in ledger["units"]:
        i, g = u["id"], {}
        dg = digest(u); grp = i.split(".")[1]
        used_keys = {"gil": ["gil.records", "gil.runlog", "heat.pdf"], "pd": ["pd.records", "pd.lean", "pd.axioms", "dm3.tex"], "pg": ["pg.store", "pg.lean", "pg.receipt"], "il": ["il.records", "il.lean"]}[grp]
        bad = [k for k in used_keys if k in pin_bad]
        # ---- G1
        if bad:
            g["G1"] = gate("FAIL", "pinned input changed or unreadable: %s" % bad)
        elif u["source"]["resolved"] and grp == "pd":
            lo = u["source"]["locator"][2:]
            nums = []
            for part in re.split(r"[,\s]+", lo):
                m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
                if m: nums += range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)
            L = tex.split("\n")
            ex = "\n".join(L[n - 1] for n in nums) if nums and max(nums) <= len(L) else None
            if ex is not None and sha(ex.encode()) == u["source"].get("excerpt_sha256"):
                g["G1"] = review_gate(u, "G1", reviews, dg)
                g["G1"]["located"] = True
                if g["G1"]["status"] == "NOT_ESTABLISHED": g["G1"]["detail"] += "; cited lines exist and hash matches, but nobody has checked that they say what the unit says (assumptions, quantifiers)"
            else:
                g["G1"] = gate("FAIL", "cited tex lines do not hash to the ledger's excerpt")
        else:
            g["G1"] = gate("NOT_ESTABLISHED", "no checkable source location: %s" % u["source"].get("why_unresolved", "unresolved"))
        # ---- G2
        probs = []
        if bad: probs.append("pinned input changed: %s" % bad)
        if grp in ("gil", "pd", "il"):
            key = grp
            rid = u["phat"]["object_id"]
            r = recs.get((key, rid))
            if not r: probs.append("record %s not in record file" % rid)
            else:
                body = {k: v for k, v in r.items() if k != "sha256"}
                if sha(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()) != r["sha256"]: probs.append("record sha256 does not recompute")
                if u["phat"]["record_sha256"] != r["sha256"]: probs.append("ledger record sha256 differs from record file")
                if u["slu"] != r["slu"]: probs.append("SLU text differs from the PHAT record (semantic drift)")
                m = r.get("math_lean_statement") if key == "pd" else r.get("math")
                if u["math"] != m: probs.append("math/statement text differs from the PHAT record")
                dep = [("b6.%s." % key) + (x[3:] if x.startswith("pd-") or x.startswith("il-") else x) for x in (r["depends_theorems"] if key == "pd" else r["depends"]) if key != "gil" or x.startswith("gil-")]
                if key == "gil": dep = ["b6.gil." + x[4:] for x in r["depends"] if x.startswith("gil-")]
                if sorted(dep) != sorted(u["depends"]): probs.append("dependencies differ from the PHAT record: %s vs %s" % (sorted(u["depends"]), sorted(dep)))
                if key == "gil":
                    if r["run_line"] and r["run_line"] not in runlog: probs.append("run line not in the stored run log")
                    if u["verification"]["status"] != r["status"]: probs.append("status differs from the record")
        else:
            n = u["lean"]["decl"]; r = pg_store.get(n)
            if not r: probs.append("not in line store")
            else:
                L = pgl.split("\n"); lo, hi = r["lines"]
                seg = "\n".join(L[lo - 1:hi]) + "\n"
                if sha(seg.encode()) != r["sha256"]: probs.append("Lean segment does not match the line store hash")
                toks = set(re.findall(r"[A-Za-z_][A-Za-z0-9_'.]*", strip_lean_comments(seg)))
                derived = sorted((toks & set(pg_store)) - {n})
                if derived != sorted(r["uses"]): probs.append("store 'uses' %s differs from names occurring in the proof text %s" % (sorted(r["uses"]), derived))
                if sorted("b6.pg." + x for x in derived) != sorted(u["depends"]): probs.append("ledger depends differ from names occurring in the proof text")
                if u["slu"] != r["meaning"]: probs.append("SLU text differs from the line store")
        for d in u["depends"]:
            if d not in ids: probs.append("dependency %s is not a unit" % d)
        if u["correspondence"]["status"] == "EQUIVALENCE_PROVED":
            probs.append("claims EQUIVALENCE_PROVED: not accepted by this checker unless the named Lean equivalence declaration exists and is receipted") if not _equiv_ok(u, pdl, pgl, ax_pd, ax_pg) else None
        g["G2"] = gate("FAIL", "; ".join(probs)) if probs else gate("PASS", "record recomputes; text, dependencies and provenance agree with the PHAT record/line store")
        # ---- G3
        if u["lean"]["status"] == "NONE":
            g["G3"] = gate("NOT_ESTABLISHED", "no Lean declaration")
        else:
            p = []
            if grp == "pd": txt, ax, fkey = pdl, ax_pd, "PhaseDrift."
            elif grp == "il": txt, ax, fkey = ill, ax_il, "InfoLoss."
            else: txt, ax, fkey = pgl, ax_pg, "PhaseGeneral."
            fk = {"pd": "pd.lean", "il": "il.lean"}.get(grp, "pg.lean")
            if fk in pin_bad: p.append("Lean file differs from pin")
            if (grp == "pd" and v2_pd == "INVALID") or (grp == "pg" and v2_pg == "INVALID"): p.append("a v2 receipt is present but invalid (tampered, stale, or for other source/config)")
            if sha(txt.encode()) != u["lean"]["file_sha256"]: p.append("ledger file hash differs from the pinned file")
            idx = lean_index(txt); n = u["lean"]["decl"]
            if n not in idx: p.append("declaration %s not found" % n)
            else:
                if idx[n] != u["lean"]["line"]: p.append("declaration at line %d, ledger says %d" % (idx[n], u["lean"]["line"]))
                if lean_statement(txt, idx[n]) != u["lean"]["statement"]: p.append("statement text differs from the Lean file")
                if grp in ("pd", "il") and re.sub(r"\s+", " ", u["math"]).strip() not in lean_statement(txt, idx[n]): p.append("record statement is not in the declaration")
            clean = strip_lean_comments(txt)
            for tok in ("sorry", "admit", "axiom", "native_decide"):
                if re.search(r"(?<![A-Za-z0-9_])" + tok + r"(?![A-Za-z0-9_])", clean): p.append("source contains %s" % tok)
            a = ax.get(fkey + n)
            if a is None and grp == "il": p = p + ["__NORECEIPT__"]
            elif a is None: p.append("no axiom receipt for %s" % n)
            elif "sorryAx" in a: p.append("depends on sorryAx")
            elif a != sorted(u["lean"].get("axioms") or []): p.append("ledger axioms differ from the receipt")
            if p == ["__NORECEIPT__"]: g["G3"] = gate("NOT_ESTABLISHED", "declaration and statement agree with the Lean file; no compile receipt yet (run lean/run_lean.sh)")
            elif p: g["G3"] = gate("FAIL", "; ".join(x for x in p if x != "__NORECEIPT__"))
            else:
                g["G3"] = gate("PASS_BY_RECEIPT", "declaration, statement and axioms %s agree with the %s; this checker did not compile the file (Lean unavailable)" % (a, "fail-closed v2 receipt" if (grp == "il" or (grp == "pd" and isinstance(v2_pd, dict)) or (grp == "pg" and isinstance(v2_pg, dict))) else "legacy receipt (not re-run under v2)"))
        # ---- G4, G5
        g["G4"] = review_gate(u, "G4", reviews, dg)
        if g["G4"]["status"] == "NOT_ESTABLISHED" and u["correspondence"]["status"] == "SYNTACTIC_MATCH":
            g["G4"]["detail"] += "; only text-level agreement of PHAT record and Lean is established"
        g["G5"] = review_gate(u, "G5", reviews, dg)
        acc = g["G1"]["status"] == g["G2"]["status"] == g["G4"]["status"] == g["G5"]["status"] == "PASS" and g["G3"]["status"] in ("PASS", "PASS_BY_RECEIPT")
        out[i] = {"gates": g, "accepted": acc, "digest": dg}
    return out


def _equiv_ok(u, pdl, pgl, ax_pd, ax_pg):
    for e in u["correspondence"]["evidence"]:
        if e.get("kind") == "lean-equivalence-proof":
            d = e.get("decl", "")
            for txt, ax in ((pdl, ax_pd), (pgl, ax_pg)):
                if d.split(".")[-1] in lean_index(txt) and d in ax and "sorryAx" not in ax[d]: return True
    return False


def summarize(res):
    c = {}
    for r in res.values():
        for k, v in r["gates"].items(): c.setdefault(k, {}).setdefault(v["status"], 0); c[k][v["status"]] += 1
    return {"units": len(res), "accepted": sum(r["accepted"] for r in res.values()), "by_gate": c}


def main():
    p = argparse.ArgumentParser(); p.add_argument("--repo", default="."); p.add_argument("--out", default=None)
    a = p.parse_args()
    led = json.load(open(os.path.join(ROOT, "ledger", "ledger.json"), encoding="utf-8"))
    src = json.load(open(os.path.join(ROOT, "sources.json"), encoding="utf-8"))
    rp = os.path.join(ROOT, "ledger", "reviews.json")
    rev = json.load(open(rp))["reviews"] if os.path.exists(rp) else []
    res = run(led, src, rev, git_getter(a.repo), root=a.repo)
    s = summarize(res)
    print(json.dumps(s, indent=1))
    if a.out: json.dump({"summary": s, "units": res}, open(a.out, "w"), indent=1, sort_keys=True)
    fails = [(i, k, v["detail"]) for i, r in res.items() for k, v in r["gates"].items() if v["status"] == "FAIL"]
    for f in fails[:20]: print("FAIL", *f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__": main()
