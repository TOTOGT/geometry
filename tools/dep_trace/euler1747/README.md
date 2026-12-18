# Euler 1747 adaptation of the dependency tracer (UNTESTED, not run anywhere)

Target: DM3-lab `euler/lean`, pinned Lean v4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679, 49-module chain ending in
`FullLevelEuler` (workflow `euler-l10a-lean435.yml`). Nothing from the Book VI-VIII run (Lean 4.32.0) is assumed to carry over.

Files: `roots.txt` is the four declarations the chain's `#print axioms` lines cover (read from `EulerLean/ED/FullLevelEuler.lean`);
`Dump.lean` imports `FullLevelEuler` instead of the three Book VI-VIII files. `Trace.lean`, `check.py`, `controls.py` come unchanged from
the parent directory and must NOT be reused until they compile and pass on 4.35.

Known risks to settle on the pinned toolchain before any result is believed:
1. `Trace.lean` uses `Environment.checked`, `Environment.setExporting`, `NameSet`, `getUsedConstants` and tuple `toJson`; any may have changed between 4.32 and 4.35. A compile error is expected information, not a failure to hide.
2. The graph includes the Mathlib import closure under the 49 modules and will be much larger than the 7 MB Book VI-VIII graph. Decide whether to store it in the repository or as a CI artifact with its hash.
3. `check.py` requires roots to be theorems, the allowlist propext/Classical.choice/Quot.sound, and `collectAxioms` agreement. Those are the same gate semantics as `agents/check_axioms.py`; both must agree.
4. The Euler theorems are conditional: `FullLevelBound` is an explicit hypothesis, so reachability shows what the statements mention, not that the hypothesis is discharged. The tracer must not be read as evidence for the unconditional route; that stays on the Euler 1747 page with its layers apart.
5. Run it in the same Lake workspace as the strict build: `lake env lean Dump.lean` after `lake build FullLevelEuler`, with Trace.lean compiled into the workspace path, in a CI job that carries the pinned cache. The 49-module chain is built by `agents/build_cached.py`, so the dump belongs after that step, in the isolated task, not in a second build.
6. Controls: re-create `Control.lean` and `controls.py` on 4.35 and confirm all four reject/accept as on 4.32.

Status: prepared for review only. No Lean run, no workflow edited.
