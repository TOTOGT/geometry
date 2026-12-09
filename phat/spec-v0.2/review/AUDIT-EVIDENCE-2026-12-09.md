# Audit evidence record, 9 December 2026

Read this with `../../REVIEW.md`. It lists the exact commits, CI runs and digests the audit should check. Nothing here has been independently verified yet; that is the audit's job.

## Commits

| commit | meaning |
|---|---|
| `41f8f126` | frozen v0.1 baseline (tag `phat-v0.1-baseline`). Corpus audit fails on this commit (undeclared terms, fixed later); that is why a corrected baseline commit exists |
| `4a21f833` | v0.1 plus the TERMS.md reconciliation. Verify Lean proofs #1095 succeeded here |
| `cd603d55` | v0.2 review package. phat-ci-v02 #1 and phat-mathlib-pilot #1 succeeded here. Verify Lean proofs #1096 failed here (one undeclared term in REVIEW.md) |
| `eb801658` | adds SHA256SUMS. Verify Lean proofs #1097 failed (same cause) |
| `c45b9071` | head under audit: REVIEW.md wording fixed, TERMS.md reason corrected, SHA256SUMS refreshed. Verify Lean proofs #1098 succeeded; corpus audit #185 (manual run, phat-development) succeeded |

Between `cd603d55` and `c45b9071` only `phat/REVIEW.md` (one table row), `TERMS.md` (one comment) and `SHA256SUMS` changed. The v0.2 evidence artifacts below were produced at `cd603d55`, not at the head, and should be compared with that in mind.

## Evidence artifacts (GitHub Actions, repository TOTOGT/geometry)

| artifact | run | commit | digest (sha256) |
|---|---|---|---|
| `phat-v0.1-ci-evidence` | phat-ci run 48284428218 | `41f8f126` | `06dc09af45ee2b1e7efef1d8d2800e0c4a54be59261ddeb69b02806a1a989a56` |
| `phat-v0.2-ci-evidence` | phat-ci-v02 run 48300820796 | `cd603d55` | `780cee081161859cb5e5b398ed81993315cdf412dd76ba64c554de0b674bbb93` |
| `phat-mathlib-evidence` | phat-mathlib-pilot run 48300820673 | `cd603d55` | `47062d8b6ee05531db37714bac630dba8418460caa6f381c456c255804019bfa` |

Run summaries record Lean 4.32.0 (commit 8c9756b28d64dab099da31a4c09229a9e6a2ef35). The v0.1 summary lists `positive.lean` 7232df57fa9d2cd63a8216164510f9453d321bbabe831bae19b7d8a03fe737c4 and `manifest.json` 4e02ad5de1a4191ec37e128c8fdbe944874e1cb2592f084e5b4ab004912211b4. These two match an earlier run in a separate cloud environment (`results/local-run-v01-corpus/`). The per-file log hashes differ between that run and CI; they were not diffed, and the cause (paths, timing) is an assumption.

## Reconciliation status

| item | state |
|---|---|
| positive.lean and manifest.json, CI vs local run | matched |
| negative-control Lean files and logs, CI vs local run | not compared |
| v0.2 artifacts against `results/benchmark-v02.json` | not compared (the CI run produced its own `results/benchmark-v02-ci.json`, sha256 edd377f1...645b); timings are expected to differ |
| artifact zip contents | digests recorded from the run pages; the zips were not downloaded or opened |

## Known failures, kept visible

- Verify Lean proofs #1093 (at `41f8f126`), #1096 and #1097 failed. #1093: vocabulary guard (fixed by `4a21f833`). #1096 and #1097: the same guard, one undeclared term in `phat/REVIEW.md`. #1098 succeeded.
- corpus audit #183 (at `41f8f126`) and #184 (tag `phat-v0.1-baseline`) failed on undeclared terms; #185 succeeded on `phat-development`.
- Run #184 shows the tagged baseline does not pass the corpus audit. The tag is unchanged. If a corrected baseline tag is wanted, it must be a new tag.

## Not yet done

- Independent audit (this package is its input).
- Human readability study; independent corpora; Lean timings beyond 10,000 objects.
- External expert review not requested.
