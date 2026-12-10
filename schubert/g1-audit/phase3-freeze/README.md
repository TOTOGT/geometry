# Schubert Phase III freeze: literature dependency audit of the G1 hypothesis

Prepared for independent replay by Robin and Dan. Report-only audit. Nothing in this directory was sent to anyone by the author of the audit; nothing here modifies either frozen baseline.

## Revision note

Revision 2 (2026-12-10): one heading in `reports/SCHUBERT-PHASE-II-CORRESPONDENCE.md` (the one introducing the single external statement, section 7) had its parenthesised acronym replaced by an in-sentence abbreviation, because the host repository's vocabulary guard (`tools/terms.py`) read the expansion-plus-acronym form as an undeclared term and failed CI. No Lean file, transcript, numeric script or result, register or status statement changed. `SHA256SUMS` was regenerated; revision 1 had a different hash for that one report file.

## Status (unchanged by this freeze)

- G1 (`GeomIdW`, `lean/LGCanonical.lean:36` in baseline 2) remains UNRESOLVED. Theorem 1.1(a) is conditional on it. No unconditional verification is claimed.
- No literature dependency is labelled "literature match verified". The primary texts of Demazure, Kempf, Brion-Kumar, De Concini, Lakshmibai-Musili-Seshadri, Littelmann (JAMS 1998 itself), Mehta-Ramanathan and Ramanathan were not read. Where a source was read, how far is stated in `reports/SCHUBERT-PHASE-II-CORRESPONDENCE.md` Section 4 and `reports/SCHUBERT-PHASE-III-BRIDGE.md` Section C.
- The geometric implementation route is not chosen. It waits for Robin's development.

## Baselines (recorded separately, see `BASELINES.md`)

1. `thinkthoughts/rlt` @ `ef4a99aa58a9c7a94dca1befa6a72db6a81031de` (Dan's publication and sealed evidence).
2. `TOTOGT/schubert-verification` @ `74c942e63247e06987d792012dfb4d828196ead9` (independent Lean formalization v9).

## What is new in this freeze (audit artifacts)

| Path | Content |
|---|---|
| `reports/SCHUBERT-LITERATURE-DEPENDENCY-AUDIT.md` | Phase I inventory |
| `reports/SCHUBERT-PHASE-II-CORRESPONDENCE.md` | exact G1 statement, correspondence matrix, bridge spec, pathways |
| `reports/SCHUBERT-PHASE-III-BRIDGE.md` | compiled equivalence, numerical audit, minimal bridge specification, revised dependency graph |
| `registers/dependency-register.json`, `registers/correspondence-matrix.json` | machine-readable registers (`mk_dependency_register.py` regenerates the first) |
| `lean/LGEquivG1.lean` | the new theorems `geomIdW_iff_count`, `geomIdW_unique` (new file; not part of either baseline) |
| `lean/LGEquivTargets.lean`, `lean/LGEquivAxioms.lean` | dependency-closure and axiom reports (the closure tool is the one of baseline 2's `LGTargets.lean`) |
| `lean/transcripts/` | compiler output for each module and the closure and axiom reports; `lean/compile-log.txt` is the build log with timings |
| `numeric/g1_numeric_v2.py`, `sweep.sh`, `aggregate.py` | independent numeric audit; `case-table.md` is the full 68-case table; `g1v2_*.json` the 26 run files; `legacy-v1/` the earlier v1 script and its two result files |
| `reproduce/replay.sh` | one-command replay |
| `SHA256SUMS` | integrity of every file in this directory |

## The central results

1. Compiled, on source copies byte-identical to baseline 2: for every function `H`, `GeomIdW H` is equivalent to "for all `S0`, `j >= 1`: `H S0 j = Nat.card (MonoParityMap j (Dg S0))`", and determines `H` uniquely on `j >= 1`. Lean 4.32.0, Mathlib `81a5d257c8e410db227a6665ed08f64fea08e997`. All 54 compile steps rc=0. Axioms: `propext`, `Classical.choice`, `Quot.sound` only. Project closure: 1105 constants for `geomIdW_iff_count`, 1106 for `geomIdW_unique`. See `lean/transcripts/LGEquivAxioms.txt` and `LGEquivTargets.txt`.
2. Numerical evidence (not a proof, not a certified computation): the Plucker-embedding Hilbert function of every Lagrangian Schubert variety equals `aug(D_w e^{j omega_m})` in 68 distinct cases (m = 2, 3 with j <= 3; m = 4 with j <= 2), 928 evaluations, 8 primes from 7 to 2^31, 3 seeds, no mismatch, no saturated sample. Sampled ranks are rigorous lower bounds; the upper bound is probabilistic.

## Replay

Requirements: bash, git, Lean via elan (`elan` installs the toolchain named by the baseline), python3 with numpy, network access to GitHub and the Mathlib cache, about 20 GB of disk. Expected duration: the Lean compile took about 80 minutes on 2 cores at low priority in the original run, the numeric sweep about 5 minutes.

```
tar xzf schubert-phase3-freeze.tgz && cd schubert-phase3-freeze
sha256sum -c SHA256SUMS --quiet && echo FREEZE_OK
bash reproduce/replay.sh /path/to/scratch
```

Expected outputs: `FREEZE_OK`, `BASELINE2_OK`, 54 lines `rc=0`, `AXIOM_REPORT_IDENTICAL`, `CLOSURE_REPORT_IDENTICAL`, the printed line `distinct cases 68 mismatches 0 evaluations 928 saturated 0` and `CASE_TABLE_IDENTICAL_STRUCTURE`. The replay script was syntax-checked; the Lean part of it was executed in the original audit in an equivalent form (`lean/build_equiv.sh`), not re-executed in this freeze. The numeric part and the checksum part were re-executed when the freeze was built.

## How the audit stayed read-only

All Lean compilation happened on copies in a separate directory; the frozen clones were checked with `git status` (clean) and `sha256sum -c SHA256SUMS` (rc=0) before and after. The new theorem file is not committed to either baseline. Adopting it would mean a new release of baseline 2, which is a decision for its owner and was not made.

## Known limits

- The compiled equivalence says nothing about whether G1 is true of varieties. It shows that, as a Lean hypothesis, G1 is a restatement of the conclusion for the function of interest.
- The numeric audit shares the type C weight convention with the Lean Demazure operator (same `alpha_i`, same coroot functional, same string formula); it is independent of the Lean code and of the geometry-free count, not of conventions.
- Literature statements come from lecture notes and partial readings; see the reports for exact depth.
