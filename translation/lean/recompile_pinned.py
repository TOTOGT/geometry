#!/usr/bin/env python3
"""Re-run the pinned Lean files of the ledger (PhaseDrift, PhaseGeneral) under the fail-closed receipt tool.
Run from the geometry repo root:  python3 translation/lean/recompile_pinned.py
Extracts each pinned file from its commit (git show) into translation/lean/pinned/, compiles it with `lake env lean`
(augmented with `#print axioms` for theorems lacking a report) and writes translation/receipts/<File>.receipt.json
or <File>.failed.json.  Exit status is nonzero if any file fails."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lean_receipt as lr
root = os.getcwd()
src = {s["key"]: s for s in json.load(open(os.path.join(HERE, "..", "sources.json")))["sources"]}
pin = os.path.join(HERE, "pinned"); out = os.path.join(HERE, "..", "receipts")
os.makedirs(pin, exist_ok=True); os.makedirs(out, exist_ok=True)
bad = 0
for k in ("pd.lean", "pg.lean"):
    s = src[k]
    b = subprocess.run(["git", "-C", root, "show", s["commit"] + ":" + s["path"]], capture_output=True, check=True).stdout
    assert lr.sha(b) == s["sha256"], "pinned content differs from sources.json: " + k
    f = os.path.join(pin, os.path.basename(s["path"])); open(f, "wb").write(b)
    print("== " + k, s["commit"][:8], s["path"])
    code, _ = lr.compile_file(os.path.relpath(f, root), root, "lake env lean", lr.DEFAULT_AXIOMS, out=out, aug=True)
    bad += code != 0
sys.exit(1 if bad else 0)
