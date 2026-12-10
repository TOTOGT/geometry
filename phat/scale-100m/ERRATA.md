# Erratum to REPORT.md (frozen at 9d7ae37)

Added 2026-12-10. `REPORT.md` is not edited; this file corrects two statements in it.

## What was wrong

`REPORT.md` section 5 (H1) and section 7 (NASA note) say that, on the 6,000-object Lean sample (`results/s1-deps-lean-new10.json`), the declared reverse closure for one mutated definition "missed 2 objects" and that "the declared prediction was not sound". That reading is incorrect. The figures quoted came from the rows suffixed `_no_programmes`, which delete programme nodes from the prediction but leave the two programme objects Lean flagged in the truth set. They measure that deletion, not the declared edges.

## What the data show (all five mutations, `results/s1-deps-lean-new10.json`)

| mutated def | truth | declared closure (programme nodes kept): predicted / missed / extra | extracted from Lean terms: missed | proof-term edges only: missed |
|---|---|---|---|---|
| 2420 | 35 | 44 / 0 / 9 | 2 | 35 |
| 3110 | 9 | 11 / 0 / 2 | 0 | 9 |
| 1050 | 12 | 12 / 0 / 0 | 1 | 12 |
| 4130 | 1 | 1 / 0 / 0 | 0 | 1 |
| 5120 | 18 | 33 / 0 / 15 | 0 | 18 |

- The declared reverse closure missed nothing in five of five mutations and over-invalidated in three of five.
- Edges extracted from Lean's own terms missed objects in two of five (2 and 1), because Lean erases the references programme nodes make; proof-term edges alone missed objects in all five.
- Five mutations in one generated corpus do not establish soundness of declared edges. Declared programme-node dependencies cannot be enforced or checked by Lean. A sound, minimal and checkable rule for incremental re-verification remains open.

## Consequence

The H1 note and the NASA note in `REPORT.md` should be read with this table. Nothing else in the report depends on the corrected statement: fidelity, reconstruction, retrieval, storage and interruption results are unchanged.
