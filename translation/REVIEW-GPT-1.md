# GPT review of the Book VI chapter: item-by-item status (2026-12-15)

DONE = evidence in repo; PARTIAL; OPEN. Nothing is accepted until an independent review is recorded in ledger/reviews.json.

| item | status | note |
|---|---|---|
| A1 normalised sine basis, norms | OPEN | chapter prose and records not yet changed |
| A2 exact Theorem 3 and hypotheses | OPEN | needs the PDF text (not extractable with the tools used so far) |
| A3 conditioning vs iteration counts | OPEN | prose |
| A4 modes vs modal observations vs point sensors | OPEN | prose and gil mode-count records |
| A5 LP maximises V (squared norm) | OPEN | prose |
| A6 b_j piecewise definition | OPEN | prose and a Lean definition |
| A7 dual tail reduction | PARTIAL | `dual_tail` written (abstract hypotheses); not compiled |
| A8 primal tail reduction | PARTIAL | `tail_mass_a`, `tail_mass_b` written; assembling the reduced admissible point is OPEN; not compiled |
| A9 identity: variables, symbolic check, Lean | PARTIAL | `identity`, `identity_nonneg`, `decoder_error`, `err_sq_le`, `err_sq_le_of_one_le` written; variable mapping is a reconstruction (flagged); `check/identity_check.py` passes; Lean not compiled |
| A10 rigorous certificates | OPEN | |
| A11 attainment and lower bound | PARTIAL | `antipodal_lower_bound` (normed-space core) written; witness construction and minimax assembly OPEN |
| A12 time-stepping heading | OPEN | |
| B preserve confirmed results | DONE | `ledger/confirmations.json`; gil records untouched |
| C machinery | DONE for 110 units | `tl.py`, `check/independent_check.py`; corpus coverage partial |
| D separate statuses | PARTIAL | five gates per unit never substitute for each other; the review's nine-status vocabulary is not yet one-to-one |
| D adversarial controls | DONE (16 cases) for altered quantifier, omitted hypothesis, sorry, sorryAx receipt, forged axioms, wrong dependency, semantic drift, invalid equivalence, tampered source excerpt, self-review | incorrect normalisation, nonzero weights on invisible modes, incorrect tail reduction, invalid optimality certificate: OPEN until the formal statements exist |
| E website | OPEN | commit 04a5759c has the PDF link; verify it on the deployed branch |

Lean: `AlgebraicBound.lean` compiled on the founder's machine on 2026-12-15 (all 9 axiom reports within propext, Classical.choice, Quot.sound). The original receipt script could record a failed run as success (defect, fixed; `failed-receipt-1.txt` kept). The ledger accepts only a JSON receipt from `lean/lean_receipt.py`; run `sh translation/lean/run_lean.sh` once more to produce it.
