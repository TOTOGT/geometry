#!/usr/bin/env python3
"""Fail-closed Lean compile receipts (stdlib only), reusable for every file in the opus.

compile:  python3 lean_receipt.py compile FILE --root PROJECT_ROOT [--lean-cmd "lake env lean"] [--allow-axioms a,b,c] [--out DIR]
verify:   python3 lean_receipt.py verify RECEIPT.json FILE

A success receipt (FILE.receipt.json) exists only if ALL hold: the executable ran, exit status 0, no error lines, no
'sorry' warning, the source has no sorry/admit/axiom/native_decide, every theorem/lemma has a `#print axioms` report,
and every reported axiom is in the allowed set (default propext, Classical.choice, Quot.sound).  Every run first deletes
any previous success receipt, so a failed rerun can never leave a stale success active.  Failures write FILE.failed.json
and exit nonzero.  The receipt binds: file sha256, Lean version, Mathlib revision, exact command, exit status, full
output, per-declaration axioms, and a sha256 over the receipt body.
"""
import argparse, hashlib, json, os, re, shlex, subprocess, sys

DEFAULT_AXIOMS = ["Classical.choice", "Quot.sound", "propext"]
FORBIDDEN_TOKENS = ("sorry", "admit", "axiom", "native_decide")


def sha(b): return hashlib.sha256(b).hexdigest()


def strip_comments(t):
    t = re.sub(r"/-.*?-/", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
    return re.sub(r"--[^\n]*", "", t)


def declared_theorems(src):
    return sorted(set(re.findall(r"(?m)^\s*(?:private\s+|protected\s+)*(?:theorem|lemma)\s+([A-Za-z0-9_.']+)", strip_comments(src))))


def parse_axioms(out):
    d = {}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        d[m.group(1)] = sorted(x.strip() for x in m.group(2).split(",") if x.strip())
    for m in re.finditer(r"'([^']+)' does not depend on any axioms", out):
        d[m.group(1)] = []
    return d


def mathlib_rev(root):
    try:
        m = json.load(open(os.path.join(root, "lake-manifest.json")))
        for p in m.get("packages", []):
            if p.get("name") == "mathlib": return p.get("rev")
    except Exception:
        pass
    return None


def body_sha(r):
    return sha(json.dumps({k: v for k, v in r.items() if k != "body_sha256"}, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def judge(src, output, exit_status, allowed):
    """Return list of reasons the compile is NOT a success."""
    why = []
    if exit_status != 0: why.append("exit status %s" % exit_status)
    clean = strip_comments(src)
    for tok in FORBIDDEN_TOKENS:
        if re.search(r"(?<![A-Za-z0-9_])" + tok + r"(?![A-Za-z0-9_])", clean): why.append("source contains %r" % tok)
    if re.search(r"(?m)(^|\s)error(\(|:)", output): why.append("output contains an error")
    if "declaration uses 'sorry'" in output or "declaration uses `sorry`" in output: why.append("output reports sorry")
    ax = parse_axioms(output)
    for t in declared_theorems(src):
        if not any(k == t or k.endswith("." + t) for k in ax): why.append("no axiom report for theorem %s" % t)
    for k, v in ax.items():
        bad = [a for a in v if a not in allowed]
        if bad: why.append("%s depends on unauthorised axiom(s) %s" % (k, bad))
    return why, ax


def compile_file(file, root, lean_cmd, allowed, out=None):
    out = out or os.path.dirname(os.path.abspath(file))
    base = os.path.join(out, os.path.basename(file)[:-5] if file.endswith(".lean") else os.path.basename(file))
    ok_p, bad_p = base + ".receipt.json", base + ".failed.json"
    for p in (ok_p, bad_p):
        if os.path.exists(p): os.remove(p)       # a failed rerun can never leave a stale success
    srcb = open(file, "rb").read(); src = srcb.decode()
    cmd = shlex.split(lean_cmd)
    rec = {"schema": "lean-receipt/1", "file": file, "file_sha256": sha(srcb), "command": cmd + [file], "allowed_axioms": sorted(allowed),
           "mathlib_rev": mathlib_rev(root), "lean_version": None}
    try:
        rec["lean_version"] = subprocess.run(cmd + ["--version"], cwd=root, capture_output=True, text=True, timeout=120).stdout.strip() or None
        p = subprocess.run(cmd + [file], cwd=root, capture_output=True, text=True, timeout=3600)
        output, status = p.stdout + p.stderr, p.returncode
    except FileNotFoundError as e:
        output, status = "executable not found: %s" % e, 127
    except subprocess.TimeoutExpired:
        output, status = "timeout", 124
    why, ax = judge(src, output, status, set(allowed))
    if rec["lean_version"] is None: why.append("could not determine Lean version")
    if rec["mathlib_rev"] is None: why.append("could not determine Mathlib revision from lake-manifest.json")
    rec.update({"exit_status": status, "output": output, "output_sha256": sha(output.encode()), "axioms": ax, "declared_theorems": declared_theorems(src)})
    if why:
        rec.update({"status": "FAILED", "reasons": why}); rec["body_sha256"] = body_sha(rec)
        with open(bad_p, "w") as f: json.dump(rec, f, indent=1, sort_keys=True)
        print("COMPILE FAILED:", *why, sep="\n  "); print(output[-2000:]); return 1, None
    rec["status"] = "OK"; rec["body_sha256"] = body_sha(rec)
    tmp = ok_p + ".tmp"
    with open(tmp, "w") as f: json.dump(rec, f, indent=1, sort_keys=True)
    os.replace(tmp, ok_p)
    print("OK: %s (%d declarations, axioms within %s)" % (ok_p, len(ax), sorted(allowed))); return 0, ok_p


def verify_receipt(rec, srcb, allowed=None):
    """Return list of problems; empty means the receipt is a valid success receipt for exactly these source bytes."""
    p = []
    if rec.get("schema") != "lean-receipt/1": p.append("unknown schema")
    if rec.get("status") != "OK": p.append("status is not OK")
    if rec.get("exit_status") != 0: p.append("exit status is not 0")
    if rec.get("body_sha256") != body_sha(rec): p.append("receipt body hash does not recompute")
    if rec.get("file_sha256") != sha(srcb): p.append("receipt is for different source bytes")
    if rec.get("output_sha256") != sha(rec.get("output", "").encode()): p.append("output hash does not recompute")
    for k in ("lean_version", "mathlib_rev", "command"):
        if not rec.get(k): p.append("missing " + k)
    why, ax = judge(srcb.decode(), rec.get("output", ""), rec.get("exit_status"), set(allowed or rec.get("allowed_axioms", DEFAULT_AXIOMS)))
    p += ["re-judged: " + w for w in why]
    if ax != rec.get("axioms"): p.append("axiom table differs from the recorded output")
    return p


def main():
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="c")
    c = s.add_parser("compile"); c.add_argument("file"); c.add_argument("--root", default="."); c.add_argument("--lean-cmd", default="lake env lean")
    c.add_argument("--allow-axioms", default=",".join(DEFAULT_AXIOMS)); c.add_argument("--out")
    v = s.add_parser("verify"); v.add_argument("receipt"); v.add_argument("file")
    x = a.parse_args()
    if x.c == "compile":
        code, _ = compile_file(x.file, x.root, x.lean_cmd, [t for t in x.allow_axioms.split(",") if t], x.out); sys.exit(code)
    if x.c == "verify":
        pr = verify_receipt(json.load(open(x.receipt)), open(x.file, "rb").read())
        print("VALID" if not pr else "INVALID: " + "; ".join(pr)); sys.exit(1 if pr else 0)
    a.print_help(); sys.exit(2)


if __name__ == "__main__": main()
