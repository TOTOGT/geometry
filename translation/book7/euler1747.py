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
        l = r["lean"]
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
    cnt = lambda k, f: sum(1 for r in reg["rows"] if f(r) == k)
    summary = {"rows": len(ids), "computational_reproduced": cnt("REPRODUCED", lambda r: r["computational"]["status"]),
               "lean": {k: cnt(k, lambda r: r["lean"]["status"]) for k in sorted({r["lean"]["status"] for r in reg["rows"]})}, "independent_review": 0}
    out = {"commit": a.commit, "register": reg, "files": files, "audits": audits, "summary": summary, "problems": problems}
    os.makedirs(os.path.join(a.out, "data", "euler1747"), exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "data", "euler1747.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for fn in os.listdir(a.audits):
        if fn.endswith(".out"): open(os.path.join(a.out, "data", "euler1747", fn[:-4] + ".out.txt"), "wb").write(open(os.path.join(a.audits, fn), "rb").read())
    print(json.dumps(summary)); print("problems:", problems)
    return 1 if problems else 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["build"]); ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--audits", required=True); ap.add_argument("--register", required=True); ap.add_argument("--out", required=True); sys.exit(build(ap.parse_args()))
