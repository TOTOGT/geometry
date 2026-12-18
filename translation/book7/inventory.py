#!/usr/bin/env python3
"""Book VII inventory: every chapter page, its verify script (if any), and the recorded result of running that script.

Honest by construction: a chapter without a script is 'NO_SCRIPT', a script that timed out is 'TIMEOUT', a script that exits non-zero is 'FAIL'.
Nothing here says a chapter's mathematics is right; a passing script says only what its HONESTY block says it checks.
usage: inventory.py build --repo GIT_CHECKOUT --commit SHA --runs DIR [--runs2 DIR] --out DIR
  runs/runs2 hold <name>.out/.exit/.sec written by running `python3 -I book7/<name>.py` (runs2 takes precedence: a git checkout)."""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys
GENERATED = re.compile(rb"\n<!--pa-verify-7:begin-->.*?<!--pa-verify-7:end-->\n", re.S)
def sha(b): return hashlib.sha256(GENERATED.sub(b"", b)).hexdigest()  # generated navigation is not authored text

def rd(p, d=""):
    try: return open(p, encoding="utf-8", errors="replace").read()
    except OSError: return d

def build(a):
    repo = a.repo; b7 = os.path.join(repo, "book7"); out = a.out
    os.makedirs(os.path.join(out, "data", "runs"), exist_ok=True)
    pages = sorted(f for f in os.listdir(b7) if f.endswith(".html"))
    notes = json.load(open(a.notes)) if getattr(a, "notes", None) else {}
    struct = json.load(open(a.structure, encoding="utf-8"))["results"] if getattr(a, "structure", None) else {}
    dirty = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--", "book7"], capture_output=True, text=True).stdout.split("\n")
    dirty = sorted(l[3:] for l in dirty if l.strip())
    recs = []
    for pg in pages:
        stem = pg[:-5]; script = stem + "-verify.py"; has = os.path.exists(os.path.join(b7, script))
        html = open(os.path.join(b7, pg), "rb").read(); txt = html.decode("utf-8", "replace")
        title = re.search(r"<title>(.*?)</title>", txt, re.S); title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", title.group(1))).strip() if title else stem
        lean = sorted(set(re.findall(r"[\w\-/]+\.lean", txt)))
        r = {"id": "b7." + stem, "page": "book7/" + pg, "page_sha256": sha(html), "title": title, "lean_files_named": lean[:12],
             "script": ("book7/" + script) if has else None, "status": "NO_SCRIPT"}
        if has:
            r["script_sha256"] = sha(open(os.path.join(b7, script), "rb").read()); n = stem + "-verify"
            for env, d in (("git checkout", a.runs2), ("source archive without .git", a.runs)):
                if d and os.path.exists(os.path.join(d, n + ".exit")): break
            else: env = d = None
            if d:
                code = int(rd(os.path.join(d, n + ".exit")).strip() or 1); o = rd(os.path.join(d, n + ".out")); secs = float(rd(os.path.join(d, n + ".sec")).strip() or 0)
                p = len(re.findall(r"^\s*PASS\b", o, re.M)); f = [l.strip()[:200] for l in o.splitlines() if re.match(r"^\s*FAIL\b", l)]
                r.update(exit=code, seconds=round(secs, 1), environment=env, pass_lines=p, fail_lines=len(f), first_failures=f[:4],
                         status={0: "PASS", 124: "TIMEOUT"}.get(code, "FAIL"), output_sha256=sha(o.encode()))
                open(os.path.join(out, "data", "runs", stem + ".out.txt"), "w", encoding="utf-8").write(o)
            else: r["status"] = "NOT_RUN"
        if stem in struct and not has: r["structure"] = {"status": struct[stem]["status"], "issues": struct[stem]["issues"], "info": struct[stem]["info"]}
        if "b7." + stem in notes: r["note"] = notes["b7." + stem]
        recs.append(r)
    cnt = {}
    for r in recs: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    inv = {"book": "VII", "repo_commit": a.commit, "note": "Script results are author-run records from this inventory run, not independent review. A passing script checks only what its HONESTY block says.", "counts": cnt, "working_tree_changes_at_run": dirty, "pages": len(recs), "records": recs}
    json.dump(inv, open(os.path.join(out, "data", "inventory.json"), "w"), indent=1, ensure_ascii=False)
    if getattr(a, "structure", None): shutil.copy(a.structure, os.path.join(out, "data", "structure.json"))
    if getattr(a, "diagnosis", None): shutil.copy(a.diagnosis, os.path.join(out, "data", "diagnosis.json"))
    print(len(recs), cnt)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["build"]); ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--runs"); ap.add_argument("--runs2"); ap.add_argument("--notes"); ap.add_argument("--diagnosis"); ap.add_argument("--structure"); ap.add_argument("--out", required=True); build(ap.parse_args())
