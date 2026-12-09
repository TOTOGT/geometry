# PHAT language v0.1: exact Lean verification scope

Status of this document: written 9 December 2026 from a Lean run in a separate environment (Lean 4.32.0, commit 8c9756b2) and from the committed source. The record of authority is the GitHub Actions evidence artifact for the commit named in `results/lean-ci.json`; compare its hashes with the ones below. Where they differ, trust the artifact and file a correction here.

## 1. What was run

| item | value |
|---|---|
| toolchain | `leanprover/lean4:v4.32.0`, Lean (version 4.32.0, x86_64-unknown-linux-gnu, commit 8c9756b28d64dab099da31a4c09229a9e6a2ef35, Release) |
| libraries | Lean core only. No Mathlib, no Batteries, no lakefile. One `lean file.lean` call per file. |
| corpus | `examples/arith.ckfu` + `examples/corpus_b.ckfu` (22 + 5 objects, 5 relations) |
| generator | `python -m phat lean examples/arith.ckfu examples/corpus_b.ckfu --out out` (Python standard library only) |
| gate | `scripts/run_lean_checks.py`: fail-closed; manifest must equal `ci/lean-inventory.json`; one axiom report per expected theorem; allowed axioms propext, Classical.choice, Quot.sound; negative controls must exit non-zero with the error after the marker and matching the intended-reason regex |
| determinism check | generating from the frozen v0.1 source gives `positive.lean` sha256 `7232df57fa9d2cd63a8216164510f9453d321bbabe831bae19b7d8a03fe737c4` and `manifest.json` sha256 `4e02ad5de1a4191ec37e128c8fdbe944874e1cb2592f084e5b4ab004912211b4` |

Result in the separate environment: 6 of 6 Lean files met expectation (gate exit 0). This is corroboration, not the CI record.

## 2. Declaration inventory (positive.lean)

29 theorems, each followed by `#print axioms`:

`phat_pi_ge_three, phat_pi_count_10, phat_dbl_def, phat_sq_def, phat_dbl_dbl, phat_dbl_two, phat_sq_val_0..5, phat_pcount_0..5, phat_dbl_iter_0..3, phat_cube_two, phat_cube_val_0..2, phat_dbl_cube, phat_rel_r_def, phat_rel_r_prov`

Each object also has an `example : (decoded statement) ↔ (authored statement) := Iff.rfl`, which fails to elaborate if the statement decoded from the PHAT dimensions is not definitionally the authored Lean statement.

## 3. Axiom reports

23 theorems depend on no axioms. Six depend on exactly `[propext, Quot.sound]`: `phat_dbl_dbl, phat_dbl_iter_0, phat_dbl_iter_1, phat_dbl_iter_2, phat_dbl_iter_3, phat_rel_r_prov` (their proofs use `omega`). No theorem uses `sorryAx`, `Lean.ofReduceBool` or `Classical.choice`. Nothing uses `native_decide`.

## 4. Negative controls (real Lean output)

| file | exit | first error (verbatim) | what it shows |
|---|---|---|---|
| `neg_altered_statement.lean` | 1 | `Tactic \`decide\` proved that the proposition PhatDemo.piApprox ≥ 4 is false` | a false statement is not provable by the proof that proves the true one |
| `neg_altered_statement_iff.lean` | 1 | `Type mismatch Iff.rfl ... expected to have type PhatDemo.piApprox ≥ 3 ↔ PhatDemo.piApprox ≥ 4` | the decode check detects an altered statement |
| `neg_wrong_decoding.lean` | 1 | `Type mismatch Iff.rfl ... expected to have type PhatDemo.primeCount 10 = 4 ↔ PhatDemo.dbl 10 = 4` | a wrong symbol map is detected |
| `neg_incompatible_declaration.lean` | 1 | `\`PhatDemo.piApprox\` has already been declared` | identity collision is rejected by Lean |
| `pos_misleading_slu_not_detected_by_lean.lean` | 0 | (accepted) | Lean cannot see SLU. A misleading SLU comment passes. This control documents a limit; it does not demonstrate a catch |

The four intended-reason regexes in `ci/lean-inventory.json` match these messages. (They were guesses when written; limitation L21 records that and its closing.)

## 5. What this does and does not establish

Established, for this corpus only: the 29 statements and proofs elaborate in Lean 4.32.0 with allowed axioms; the PHAT decoding of each object equals its authored Lean statement up to `Iff.rfl`; four ways of breaking that are caught.

Not established: that the SLU or math text means to a human what the Lean statement says (no oracle exists; Lean does not read SLU); that the corpus is mathematically interesting (it is arithmetic with a stand-in π); anything about Mathlib or any library not in Lean core; anything about corpora other than this one; or that PHAT "formalizes" anything beyond what each authored Lean statement already states.

## 6. Reconcile with the CI record

From the Actions run for the commit, check: Lean version line; `inventory_sha256` in `lean-ci.json` equals `a882b5b917269b9bc37ec13d6996e26c070dbca3bbbf555ea8bd30a70468445d`; `positive.lean` sha256 in the evidence record equals the value in section 1; 29 theorems with axiom sets equal to section 3; the four negative logs match section 4. Any difference is a finding.
