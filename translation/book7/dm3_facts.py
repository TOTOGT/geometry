#!/usr/bin/env python3
"""Facts read from a checkout of TOTOGT/DM3-lab: the pinned 89-module Euler chain, the final entry point, the certificate component and the
workflow pins.  Static reading only: no Lean is run.  Output feeds euler1747.py.
  python3 dm3_facts.py --dm3 CHECKOUT --out dm3-facts.json [--names A.lean B.lean ...]"""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path
def sha(b): return hashlib.sha256(b).hexdigest()
def strip(s): return re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", s, flags=re.S))
ap = argparse.ArgumentParser(); ap.add_argument("--dm3", required=True); ap.add_argument("--out", required=True); ap.add_argument("--names", nargs="*", default=[]); a = ap.parse_args()
root = Path(a.dm3).resolve(); sys.path.insert(0, str(root / "euler/lean/agents")); from build_cached import make_plan
head = subprocess.run(["git", "-C", a.dm3, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
plan = make_plan(root / "euler/lean", "F8Join"); mods = []
for m in plan["modules"]:
    p = Path(m["source"]); p = p if p.is_absolute() else (root / "euler/lean" / p); raw = p.read_bytes(); t = raw.decode("utf-8", "replace"); c = strip(t); d = re.search(r"/-!?(.*?)-/", t, re.S); head_txt = " ".join((d.group(1) if d else "").split())
    mods.append({"module": m["module"], "path": str(p.resolve().relative_to(root)), "sha256": sha(raw), "lines": t.count("\n"), "sorry": len(re.findall(r"\bsorry\b", c)),
                 "native_decide": len(re.findall(r"native_decide", c)), "axiom_decls": len(re.findall(r"^\s*axiom\s", c, re.M)), "header": head_txt[:200],
                 "caveat": sorted(set(re.findall(r"UNREVIEWED|UNTESTED|cloud-compiled only|PRODUCTION-FACING|scratch", head_txt)))})
files = {}
for rel in ["f8-final/F8Final.lean", "rp-cert/RPCert/SinglePrime.lean", "rp-cert/RPCert/Axioms.lean", "rp-cert/lakefile.lean", "rp-cert/lean-toolchain", "euler/lean/lean-toolchain", "euler/lean/lakefile.toml", ".github/workflows/f8-unconditional-euler.yml"]:
    raw = (root / rel).read_bytes(); files[rel] = {"sha256": sha(raw), "lines": raw.count(b"\n")}
wf = (root / ".github/workflows/f8-unconditional-euler.yml").read_text(encoding="utf-8"); pins = dict(re.findall(r"^\s+(MATHLIB_REV|RP_REV|STACKS_REV|BASE_L10A):\s*(\S+)", wf, re.M))
idx = {}
tracked = subprocess.run(["git", "-C", a.dm3, "ls-files", "*.lean"], capture_output=True, text=True).stdout.split("\n")
for n in a.names:
    hits = [t for t in tracked if t.endswith("/" + n) or t == n]
    idx[n] = [{"path": h, "sha256": sha((root / h).read_bytes()), "code_sorry": len(re.findall(r"\bsorry\b", strip((root / h).read_text(encoding="utf-8", errors="replace"))))} for h in hits]
out = {"repo": "TOTOGT/DM3-lab", "commit": head, "note": "Static reading of a checkout. No Lean was run.", "pins": pins, "files": files, "chain": {"count": len(mods), "last": mods[-1]["module"], "modules": mods,
       "with_sorry": [m["module"] for m in mods if m["sorry"]], "with_native_decide": [m["module"] for m in mods if m["native_decide"]], "with_axiom_decls": [m["module"] for m in mods if m["axiom_decls"]],
       "with_caveat_in_header": sum(1 for m in mods if m["caveat"])}, "lean_index": idx}
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False); print(len(mods), out["chain"]["with_sorry"], out["chain"]["with_native_decide"], out["chain"]["with_axiom_decls"], out["chain"]["with_caveat_in_header"], pins, head[:8])
