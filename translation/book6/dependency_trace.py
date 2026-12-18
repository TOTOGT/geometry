#!/usr/bin/env python3
"""Build book6/verify/data/dependency-trace.json from the stored declaration-dependency run.
Re-runs the tracer's own checker (tools/dep_trace/check.py) on the stored graph; needs no Lean.
  python3 dependency_trace.py --repo REPO --out book6/verify/data/dependency-trace.json"""
import argparse, hashlib, json, os, re, sys
EVID = "book6/lean-receipts/dependency-trace-2026-12-18"
SRC = {"Grodzins": "book7/Grodzins.lean", "NuclearPhysicsB": "book8/lean-candidates/profile-audit-2026-12-16/Candidate.lean",
       "Profile": "book8/lean-candidates/profile-audit-2026-12-16/Profile.lean"}
def src_of(name):
    if name == "HeatLoss.infiniteRecovery": return "book6/HeatLimit.lean"
    if name.startswith("HeatLoss."): return "book6/HeatLoss.lean"
    return SRC[name.split(".")[0]]
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def build(repo):
    sys.path.insert(0, os.path.join(repo, "tools/dep_trace")); import check as C
    ev = os.path.join(repo, EVID); roots_txt = open(os.path.join(ev, "roots.txt"), encoding="utf-8").read().splitlines()
    rows = C.check(os.path.join(ev, "graph.jsonl"), roots_txt)
    graph = set(); n = 0
    for line in open(os.path.join(ev, "graph.jsonl"), encoding="utf-8"):
        k, (name, _) = json.loads(line)
        if k != "root": graph.add(name); n += 1
    used_by = {r: [] for r in roots_txt}
    for r in roots_txt:
        for o in rows[r]["other_roots"]: used_by[o].append(r)
    log = open(os.path.join(ev, "replay.log"), encoding="utf-8").read()
    out = {"recorded": "2026-12-18", "kind": "stored_author_side_run_by_another_agent",
        "status": "STORED_OUTPUT: produced by another agent on the author's machine; this repository re-ran only the Python checker and the Python controls on the stored graph, not Lean. Not CI. Not independent review.",
        "independent_review": 0, "repo_commit_traced": "7955588cec55ac4a1e86bc15c40235f06d4e5779",
        "toolchain": "Lean 4.32.0, Mathlib 81a5d257c8e410db227a6665ed08f64fea08e997 (as stated in the run's README)",
        "reported": {"leanchecker_passes": len(re.findall(r"checker passed", log)), "controls": "4 controls passed" in log},
        "roots": len(roots_txt), "distinct_constants": len(graph),
        "graph_sha256": sha(os.path.join(ev, "graph.jsonl")), "summary_sha256": sha(os.path.join(ev, "summary.json")),
        "sources": {f: sha(os.path.join(repo, f)) for f in sorted({src_of(r) for r in roots_txt})},
        "scope": "Shared dependency graph of the checked Lean environment: constant types, definition and proof values, opaque bodies, inductive constructors. Counts include library internals and generated constants. They are not a measure of proof difficulty or minimal logical necessity, and they do not say what a statement means.",
        "declarations": [{"name": r, "file": src_of(r), "constants": rows[r]["constants"], "axioms": rows[r]["axioms"], "reaches_roots": rows[r]["other_roots"],
                          "reached_by_roots": sorted(used_by[r]), "direct_type": rows[r]["direct_type"], "direct_proof": rows[r]["direct_proof"]} for r in roots_txt]}
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    d = build(os.path.abspath(a.repo)); open(a.out, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print("roots %d constants %d" % (d["roots"], d["distinct_constants"]))
