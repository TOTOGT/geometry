# PHAT LƎ∀N SLU • Declaration dependencies • Books VI–VIII
Local author-side run against TOTOGT/geometry 7955588cec55ac4a1e86bc15c40235f06d4e5779. No changes to GitHub or workflows. No semantic or human certification.

## Replay
Use Lean 4.32.0 and Mathlib 81a5d257c8e410db227a6665ed08f64fea08e997. From this extracted directory, with the Mathlib project and package build directories on LEAN_PATH, use sh replay.sh in a disposable copy. Use standard Python 3 without optimization. Verify SHA256SUMS before running. The inputs match the branch copies byte for byte. Flatten the five files into one clean build directory in CI as here. Do not replace the current gate. Run alongside it and publish logs and the graph only after success. Keep roots.txt under review and compare to the register. Recheck after toolchain changes.

## Reading the graph
summary.json lists each root, its direct statement and proof references, other registered roots reached, reachable constant count including itself, and axioms. graph.jsonl uses [kind,[name,[typeReferences,bodyReferences]]] for nodes and ["root",[name,axioms]] for root records. Inductive nodes include constructors in bodyReferences. Names are printed Lean names. Duplicate names and missing referenced nodes fail. The graph follows the checked environment's constant types, definition and proof values, opaque bodies and inductive constructors. It is a shared graph, not module imports. The counts include library internals, generated constants and types. They do not count independent lemmas, measure proof difficulty or establish minimal logical necessity.

check.py compares graph reachability against Lean.collectAxioms and checks the allowlist and exact registered roots. Both rely on the same Lean environment. Control.lean is an isolated test fixture containing one intentionally disallowed axiom. Never import it into a proof or production dump. controls.py accepts an unrelated proof in its presence and rejects an indirect use, a wrong name and a duplicate expected name.
 
This is a local trace. No cross-toolchain guarantee. The separate DM3-lab Euler build needs its own pinned tracer and tests. None of the 107 ledger classifications is adjudicated by this run.
