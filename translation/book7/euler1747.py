#!/usr/bin/env python3
"""Euler 1747 register builder.  Joins the authored register (euler1747-register.json) to facts read from a git checkout:
file sha256, declaration presence and line, sorry count, and the output of the audit scripts that were run.
It never marks anything verified: Lean status stays author-reported until a receipt exists and is replayed independently.
  python3 euler1747.py build --repo CHECKOUT --commit SHA --audits DIR --register euler1747-register.json --out DIR"""
import argparse, hashlib, json, os, re, subprocess, sys
LEAN_OK = {"KERNEL_AUTHOR_REPORTED", "NATIVE_AUTHOR_REPORTED", "CONDITIONAL"}
def sha(b): return hashlib.sha256(b).hexdigest()
def git_show(repo, commit, path): return subprocess.run(["git", "-C", repo, "show", "%s:%s" % (commit, path)], capture_output=True, check=True).stdout
def strip_comments(s):
    s = re.sub(r"/-.*?-/", "", s, flags=re.S); return re.sub(r"--[^\n]*", "", s)

def receipts(dep, dm3, problems):
    """Re-hash the two original CI archives in the deposit folder, check them against the manifest and the DM3-lab sources, and read the compiler output."""
    import zipfile, io
    man = open(os.path.join(dep, "EVIDENCE-MANIFEST.md"), encoding="utf-8").read(); out = {"archives": {}}
    for n in ("f8u-final-evidence.zip", "f8u-final-receipt.zip"):
        raw = open(os.path.join(dep, n), "rb").read(); h = sha(raw); declared = re.search(re.escape(n) + r"\s*\|\s*([0-9a-f]{64})", man)
        out["archives"][n] = {"sha256": h, "bytes": len(raw), "matches_manifest": bool(declared and declared.group(1) == h)}
        if not out["archives"][n]["matches_manifest"]: problems.append("archive %s does not match the manifest" % n)
    ev = zipfile.ZipFile(os.path.join(dep, "f8u-final-evidence.zip")); rc = zipfile.ZipFile(os.path.join(dep, "f8u-final-receipt.zip")); rd = lambda z, n: z.read(n)
    sums = {}
    for line in rd(ev, "SHA256SUMS").decode().splitlines():
        if line.strip(): h, f = line.split(None, 1); sums[f.strip().lstrip("*")] = h
    bad = [f for f, h in sums.items() if sha(rd(ev, f)) != h]; out["internal_sums"] = {"files": len(sums), "mismatches": bad}
    if bad: problems.append("internal SHA256SUMS mismatch: %s" % bad)
    fo = rd(ev, "F8Final.out").decode(); axl = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", fo)
    out["axioms"] = [{"decl": n, "axioms": [x.strip() for x in a.split(",")]} for n, a in axl]
    out["statement_printed"] = " ".join(fo.split("'")[0].split())[:240]
    pins = dict(l.split("=", 1) for l in rd(ev, "PINS.txt").decode().splitlines() if "=" in l); out["pins"] = pins
    gate = rd(rc, "F8Verify.gate.txt").decode(); out["gate"] = [l for l in gate.splitlines() if l.startswith("GATE") or "F8VERIFY" in l]
    cl = rd(rc, "classification.txt").decode(); out["classification"] = dict(l.split("=", 1) for l in cl.splitlines() if "=" in l)
    F = dm3["files"]
    out["sources_match_dm3_lab"] = {"F8Final.lean": sha(rd(ev, "F8Final.lean")) == F["f8-final/F8Final.lean"]["sha256"], "SinglePrime.lean": sha(rd(ev, "SinglePrime.lean")) == F["rp-cert/RPCert/SinglePrime.lean"]["sha256"]}
    out["pins_match_workflow"] = {"mathlib": pins.get("mathlib") == dm3["pins"]["MATHLIB_REV"], "rp": pins.get("rp") == dm3["pins"]["RP_REV"], "stacks": pins.get("stacks") == dm3["pins"]["STACKS_REV"]}
    for k, v in list(out["sources_match_dm3_lab"].items()) + list(out["pins_match_workflow"].items()):
        if not v: problems.append("receipt does not match the DM3-lab checkout: " + k)
    top = [x for x in out["axioms"] if x["decl"] == "F8Final.euler_1747_unconditional"]
    if not top or set(top[0]["axioms"]) != {"propext", "Classical.choice", "Quot.sound"}: problems.append("final theorem axioms are not the standard three")
    z = open(os.path.join(dep, "ZENODO-METADATA.md"), encoding="utf-8").read(); m = re.search(r"Reserved DOI: (\S+) \(([^)]*)\)", z)
    out["zenodo"] = {"doi": m.group(1) if m else None, "status_in_draft": m.group(2) if m else None, "verified_published_here": False}
    return out

def build(a):
    reg = json.load(open(a.register, encoding="utf-8")); ids = [r["id"] for r in reg["rows"]]; problems = []
    if len(set(ids)) != len(ids): problems.append("duplicate row ids")
    for r in reg["rows"]:
        for d in r["depends_on"]:
            if d not in ids: problems.append("%s depends on unknown %s" % (r["id"], d))
    # acyclic
    seen, stack = {}, []
    def visit(i):
        if seen.get(i) == 2: return
        if seen.get(i) == 1: problems.append("cycle through %s" % i); return
        seen[i] = 1; [visit(d) for d in next(r for r in reg["rows"] if r["id"] == i)["depends_on"] if d in ids]; seen[i] = 2
    [visit(i) for i in ids]
    files = {}; texts = {}
    for r in reg["rows"]:
        l = r["historical_lean"]
        if "file" in l and l["file"] not in files:
            raw = git_show(a.repo, a.commit, "EulerLean/" + l["file"]); texts[l["file"]] = raw.decode("utf-8")
            files[l["file"]] = {"path": "EulerLean/" + l["file"], "sha256": sha(raw), "lines": raw.count(b"\n"), "sorry": len(re.findall(r"\bsorry\b", strip_comments(texts[l["file"]])))}
        found = []
        for dcl in l.get("decls", []):
            m = re.search(r"^(?:private\s+|protected\s+|noncomputable\s+)*(theorem|lemma|def)\s+%s\b" % re.escape(dcl), texts.get(l.get("file", ""), ""), re.M)
            if m: found.append({"name": dcl, "line": texts[l["file"]][:m.start()].count("\n") + 1, "kind": m.group(1)})
            elif not dcl.startswith("Euler1747.lean (") and l["status"] != "PLANNED": problems.append("%s: declaration %s not found in %s" % (r["id"], dcl, l["file"]))
            elif l["status"] == "PLANNED" and dcl not in texts.get(l["file"], ""): problems.append("%s: declaration %s not found in %s" % (r["id"], dcl, l["file"]))
        l["found"] = found
        if l["status"] in LEAN_OK and not found and l.get("decls"): problems.append("%s: Lean status claimed but no declaration found" % r["id"])
        l["receipt"] = "none stored in the repository"
        r["review"] = {"independent": 0, "status": "none"}
        if r["current"].get("modules") and False: pass
    for n, f in files.items():
        if f["sorry"]: problems.append("%s contains sorry" % n)
    audits = {}
    for fn in sorted(os.listdir(a.audits)):
        if fn.endswith(".out"):
            stem = fn[:-4]; raw = open(os.path.join(a.audits, fn), "rb").read(); ex = open(os.path.join(a.audits, stem + ".exit")).read().strip()
            src = git_show(a.repo, a.commit, "EulerLean/%s.py" % stem)
            audits[stem + ".py"] = {"script_sha256": sha(src), "output_sha256": sha(raw), "exit": int(ex), "lines": raw.count(b"\n")}
    for r in reg["rows"]:
        c = r["computational"]
        if c["status"] == "REPRODUCED" and c.get("script", "").endswith(".py"):
            if c["script"] not in audits: problems.append("%s: audit %s was not run" % (r["id"], c["script"]))
            elif audits[c["script"]]["exit"] != 0: problems.append("%s: audit %s exited non-zero" % (r["id"], c["script"]))
    dm3 = json.load(open(a.dm3_facts, encoding="utf-8")); rec = receipts(a.deposit, dm3, problems)
    cnt = lambda k, f: sum(1 for r in reg["rows"] if f(r) == k)
    summary = {"rows": len(ids), "computational_reproduced": cnt("REPRODUCED", lambda r: r["computational"]["status"]),
               "historical_lean": {k: cnt(k, lambda r: r["historical_lean"]["status"]) for k in sorted({r["historical_lean"]["status"] for r in reg["rows"]})},
               "current": {k: cnt(k, lambda r: r["current"]["status"]) for k in sorted({r["current"]["status"] for r in reg["rows"]})}, "independent_review": 0}
    out = {"commit": a.commit, "register": reg, "files": files, "audits": audits, "dm3": dm3, "receipts": rec, "summary": summary, "problems": problems}
    os.makedirs(os.path.join(a.out, "data", "euler1747"), exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "data", "euler1747.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for fn in os.listdir(a.audits):
        if fn.endswith(".out"): open(os.path.join(a.out, "data", "euler1747", fn[:-4] + ".out.txt"), "wb").write(open(os.path.join(a.audits, fn), "rb").read())
    print(json.dumps(summary)); print("problems:", problems)
    return 1 if problems else 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["build"]); ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--audits", required=True); ap.add_argument("--register", required=True); ap.add_argument("--out", required=True); ap.add_argument("--dm3-facts", required=True); ap.add_argument("--deposit", required=True); sys.exit(build(ap.parse_args()))
