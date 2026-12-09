# Claims register

Every claim made in the release, the evidence for it, and its status. Status words: **tested** (run and passed in this release; where, by whom), **completed** (exists as a file or tool, not itself an experimental claim), **proposed** (written, not run), **negative** (the evidence goes against the idea), **not shown** (explicitly outside what is claimed). Paths are relative to `phat/spec-v0.2/` unless stated.

| # | claim | evidence | status |
|---|---|---|---|
| 1 | PHAT v0.1 baseline is frozen | git tag `phat-v0.1-baseline`; `../spec-v0.1/` unchanged | completed |
| 2 | v0.1: 36 Python tests pass (normal and -O) | `../spec-v0.1/tests`; run in cloud workspace, on author machine, and by a second AI reviewer | tested |
| 3 | v0.1: 29 theorems elaborate in Lean 4.32.0 with allowed axioms | `review/LEAN-VERIFICATION-SCOPE-v0.1.md`; local rerun 6/6; GitHub Actions run 48284428218 Success; `positive.lean` and `manifest.json` hashes match the local rerun (other artifact files not compared) | tested (CI artifact not yet read by the author of this register) |
| 4 | Four negative Lean controls fail for their intended reasons | same file, section 4 (verbatim Lean messages) | tested |
| 5 | Lean cannot detect a consistent but misleading SLU sentence | `pos_misleading_slu_not_detected_by_lean`; native `pn6` | tested (a limit) |
| 6 | The gate is fail-closed | 22 regression tests with a fake Lean; two real defects found and fixed (`../spec-v0.1/results/gate-defect-repro.md`) | tested (gate logic only) |
| 7 | v0.2: encoder preserves object ids; D(E(X)) equals X in ids, contexts, statements, dependencies, proofs, renderings, relations | `tests/test_codec.py` (11 tests); every corpus; idempotence | tested |
| 8 | v0.2: 51 Python tests pass (normal and -O); 47 at the audited head, 4 gate regression tests added after the audit | `tests/`; local run (Python 3.10); CI run of the 51 pending | tested locally |
| 9 | v0.2: 85 theorems (corpora A+B+S) elaborate with allowed axioms | `scripts/reproduce.sh`; `ci/lean-inventory-v02.json`; cloud workspace; GitHub Actions phat-ci-v02 runs 48300820796 (`cd603d55`) and 48361453096 (`c9438caf`) Success, with identical generated-Lean and log hashes in both | tested |
| 10 | Four architectures have identical inventories, statement types and axioms in Lean | `results/benchmark-v02.json` (`lean_equivalence`), 7 corpora | tested |
| 11 | PHAT is smaller than explicit Lean above a few thousand repetitive objects | `results/BENCHMARK-v02.md` (0.22 at 10,000; 0.21 at 100,000, whole infrastructure) | tested (one synthetic structure) |
| 12 | PHAT is larger than optimized Lean at every size tested | same (1.46 at 10,000; 1.20 at 100,000; 5.85 on corpus S at 77 objects) | **negative** for PHAT |
| 13 | PHAT outperforms optimized Lean | none | **not shown** (contradicted on bytes) |
| 14 | On hand-written corpus S the PHAT artifact is smaller than optimized Lean (47.6 against 71.0 bytes per object, prelude excluded) | `results/benchmark-v02.json` | tested; extrapolation to a break-even near 1,400 objects is **proposed**, from 77 objects of one corpus |
| 15 | PHAT-emitted Lean costs about twice the Lean time of explicit Lean at 10,000 objects | 56.4 s against 26.9 s, one machine, median of 3 | tested (one machine) |
| 16 | Optimized Lean costs more memory (2.1 GB against 1.1 GB at 10,000; 1.5 GB against 0.47 GB at 27 objects) | same | tested (one machine) |
| 17 | The v0.1 lexer was quadratic; fixed | `LIMITATIONS.md` L19; `tests/test_codec.py::test_lexer_is_linear_enough` | tested |
| 18 | Mathlib pilot: 28 objects bound to Mathlib constants elaborate against Mathlib v4.32.0 | `results/mathlib-pilot.json`; `review/MATHLIB-PILOT.md` | tested (cloud workspace; GitHub Actions phat-mathlib-pilot run 48300820673 Success at `cd603d55`; artifact contents not compared) |
| 19 | Two bridge theorems equate this project's fib and factorial with Mathlib's | `mathlib-pilot/Bridge.lean` | tested |
| 20 | A Lean-native prototype (84 lines) checks three dimensions and inherits ambiguity, collision, unresolved errors | `lean-native/`; `scripts/run_native_checks.py` | tested (small fragment) |
| 21 | An unscoped native syntax reserves English words globally; scoping fixes it | `review/DSL-STUDY.md` section 3 | tested |
| 22 | PHAT should be implemented as a Lean library | `review/DSL-STUDY.md` section 6 | **proposed** |
| 23 | SLU or math text conveys the intended meaning to humans | none | **not shown** |
| 24 | Readability for human readers | none | **not shown** |
| 25 | PHAT formalizes all mathematics | none; long-term objective | **not shown** |
| 26 | Corpora are independently developed | corpora are written by the project author; Mathlib pilot is a first step | **not shown** (`LIMITATIONS.md` L23) |
| 27 | Earlier programme experiments v0.1 to v0.7, including negative results, are preserved | `../research-record.html` Series A, `../programme-overview.html` section "Research record: programme experiments v0.1 to v0.7" | completed |
| 28 | v0.1 published byte counts (decoder 29,839 bytes) are the v0.1 decoder; v0.2 decoder is 32,371 bytes | `../spec-v0.1/results/benchmark.json`; `results/benchmark-v02.json` | tested; both series are kept and labelled |
| 29 | The v0.1 3.1x advantage (at 100,000 objects) was against a naive Lean baseline | `../spec-v0.1/LIMITATIONS.md` L16; this register, 11 and 12 | completed (disclosed on the public page) |
