# PHAT: external review entry point

If you read one file, read this one. PHAT is a formal language (sources `.ckfu`; spoken language SLU; Lean implementation "PHAT Lean") being developed as a testbed for cumulative formalization at scale. This is a research project with measured results and stated limits, not a product.

**Not claimed:** that PHAT outperforms optimized Lean (on bytes the evidence says it does not); that PHAT formalizes all mathematics (that is the long-term objective); that SLU or notation text means to a human what the Lean statement says (Lean cannot read SLU; no human study).

## Read in this order

1. `spec-v0.2/review/BRIEF-2pp.md`: two pages. Question, what exists, evidence, what is not shown, the decision we want help with.
2. `spec-v0.2/review/WHY-PHAT.md`: why a separate layer at all, against Lean alone. Contains the result that goes against PHAT.
3. `demo.html`: one object in SLU, notation and Lean; deliberate breakages with the real decoder errors.
4. `spec-v0.2/review/SPEC-CONCISE.md` and `spec-v0.2/grammar/phat.ebnf`: the language.
5. `spec-v0.2/results/BENCHMARK-v02.md`: four architectures, whole infrastructure counted, with equivalence checks.
6. `spec-v0.2/review/LEAN-VERIFICATION-SCOPE-v0.1.md`: exactly what Lean checked for the frozen baseline.
7. `spec-v0.2/review/DSL-STUDY.md`, `spec-v0.2/review/MATHLIB-PILOT.md`: Lean-native prototype and Mathlib pilot.
8. `spec-v0.2/review/CLAIMS-REGISTER.md`: every claim, its evidence, its status.
9. `spec-v0.2/LIMITATIONS.md`: 25 numbered limitations, with status.
10. `spec-v0.2/review/AUDIT-EVIDENCE-2026-12-09.md`: exact commits, CI runs, artifact digests, known failures.

## Status in one table

| item | state |
|---|---|
| v0.1 baseline (frozen, tag `phat-v0.1-baseline`) | tested: 36 tests; 29 theorems in Lean 4.32.0; GitHub Actions run 48284428218 Success; `positive.lean` and `manifest.json` hashes match the local run; other files not yet compared; the tagged commit fails the corpus audit on terms (see `spec-v0.2/review/AUDIT-EVIDENCE-2026-12-09.md`) |
| v0.2 identity-preserving codec | tested: 51 tests (47 at the audited head `c9438caf`, plus 4 gate regression tests added after the Phase D audit; the 51 not yet run in CI) |
| v0.2 four-architecture benchmark | tested on one machine; Lean timings beyond 10,000 objects not measured |
| Mathlib pilot | tested in a cloud workspace; GitHub workflow run 48300820673 Success at `cd603d55`; artifact not opened |
| Lean-native prototype | tested; small fragment only |
| v0.2 and Mathlib GitHub workflows | run 48300820796 (v0.2) and 48300820673 (Mathlib) Success at `cd603d55`; artifact digests recorded, contents not yet compared |
| Release audit by GPT, a second AI reviewer (not a human review) | preliminary report received on `c9438caf` (archive checksums 98/98; Lean not run in its environment). Findings D-001 to D-005 confirmed and fixed at `c8f11877`; remediation verification and the Lean, benchmark and adversarial steps pending. See `spec-v0.2/review/AUDIT-EVIDENCE-2026-12-09.md` |
| External expert review | not yet requested |

## Reproduce

From `phat/spec-v0.2`: `scripts/reproduce.sh` (about a minute). Add `--bench` (about 25 minutes) and `--mathlib` (about 8 GB). Pinned: Lean `v4.32.0`; Mathlib `v4.32.0` via `mathlib-pilot/lake-manifest.json`; Python standard library only. `SHA256SUMS` (repository root) covers `phat/REVIEW.md`, `demo.html`, `index.html`, `research-record.html`, all of `phat/spec-v0.1/` and `phat/spec-v0.2/`, the three PHAT workflows, `TERMS.md` and `tools/terms.py`; `spec-v0.2/scripts/check_sums_scope.py` fails if any file in that scope is unlisted. Not covered: the earlier programme files directly under `phat/` (manifesto, Series A reports, archives), which are frozen and identified by git history, and `SHA256SUMS` itself.

## Preserved, untouched

Earlier PHAT programme experiments v0.1 to v0.7 and all their negative results (`research-record.html`, Series A); the frozen manifesto; reports and packages listed on `index.html`.
