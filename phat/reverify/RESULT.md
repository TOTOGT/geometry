# Result: sound incremental re-verification sample (follows SPEC-AND-PREREG.md)

Run 2026-12-10 on the 6,000-object new10 corpus, 50 definition mutations (seed 20261210; strata 2-5, 6-20, 21-60 and 61 or more by declared reverse-closure size, all strata filled: 13, 12, 13, 12). Lean 4.32.0. Raw data: `results/`; summary: `results/summary.json`; code: `reverify_sample.py`.

## Outcome: A (as preregistered)

| rule | sound (T subset of R) | objects missed | extra objects flagged | median |R| / |T| |
|---|---|---|---|---|
| declared reverse closure (all edge classes) | 50 of 50 | 0 | 151 | 1.05 (max 5.0) |
| reverse closure of edges extracted from Lean terms | 20 of 50 | 2,930 | 151 | 1.00 |
| extracted proof-term edges only | 0 of 50 | 5,425 | 151 | 0.05 |
| module granularity (everything in range) | 50 of 50 | 0 | 294,525 | 315.7 |

- Rule (a), the declared closure, missed nothing in 50 of 50 changes. The 95 percent upper bound on its per-change miss rate is about 5.8 percent (rule of three), and only for this generator and this mutation class.
- Every miss by the extracted-edge rule is a programme node (kind 3): Lean erases the references that programme proofs make, so edges read back from Lean terms cannot see them.
- The declared closure is also tight here: it flagged 151 unaffected objects in total across 50 changes (median 1 to 3 per stratum), against 294,525 for module granularity.

## A defect found and corrected during the run

Lean stops after 100 errors by default (`maxErrors`) and then prints no axiom reports. Four mutations (20, 160, 320, 650) hit that cap, so their truth sets were truncated at 101 and made the declared closure look over-inclusive (up to 1,357 predicted against 101). Those four were re-run with `-DmaxErrors=1000000` (`results/rerun-4-capped-maxErrors1000000.json`, truth sets 812, 1,342, 352 and 1,006); the merged figures above use the reruns. The first-run file is kept unchanged. The earlier 5-mutation sample (`phat/scale-100m`) was not affected: its largest truth set was 35.

## What this does not show

- Soundness on real corpora, other mutation classes (statement changes, universe or instance changes), or generators that declare programme dependencies inconsistently with their source. The declared edges here are consistent with the sources by construction; Lean cannot check a declared programme dependency.
- Any 100M behaviour.

## Next

Mutate a declared programme edge so it disagrees with the source (an under-declared dependency) and test whether any rule, including one that cross-checks declared against extracted edges, detects it.
