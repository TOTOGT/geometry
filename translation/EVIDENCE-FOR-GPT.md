# Evidence package for independent review

Branch `book6-translation-ledger` of the geometry repo (baseline 04a5759c). Everything is in `translation/`:

| what | where |
|---|---|
| Lean source (13 declarations) | `lean/AlgebraicBound.lean` |
| compile receipt (real, from the founder's machine) | `lean/AlgebraicBound.receipt.json` (+ v1 and failed attempts as history) |
| receipt generator / verifier | `lean/lean_receipt.py` (stdlib only) |
| independent checker (shares no code with tl.py) | `check/independent_check.py` |
| ledger tools and schema | `tl.py`, `ledger/ledger.json`, `sources.json` (every input pinned by commit and sha256) |
| tests (62) | `tests/` (unit, adversarial, receipts incl. real compiler output, end-to-end ingestion) |
| review packets | `ledger/review-packet.json`; reviews are added to `ledger/reviews.json` bound to a unit digest |
| symbolic check | `check/identity_check.py` |

Reproduce: see `REPRODUCE.md`. What to challenge first: the variable mapping (GAPS 4), the statements of `identity`, `err_sq_le_of_one_le`, `decoder_upper_bound`, `diagonal_minimax` against the book, and whether the checker's blind spots (documented in `tests/test_adversarial.py::test_semantic_drift_everywhere_is_not_accepted`) matter.
Nothing here is an acceptance: independent acceptance = 0.

## First end-to-end target
`EXEMPLAR-delta_rate.md` is the dossier for one unit (`b6.pd.delta_rate`): source passage and context, SLU, Lean statement and definitions, machine gates, and the exact JSON to append to `ledger/reviews.json` for gates G1, G4, G5. Machine gates G2 and G3 already pass; no unit is accepted until the three review gates are recorded by a reviewer other than the translating agent.
