# Sound incremental re-verification: specification and decisive experiment (preregistered before the run)

Written 2026-12-10, after `phat/scale-100m/ERRATA.md` and before any result in this directory. Frozen: `phat/scale-100m/` is not modified. This is a new, separate, small experiment; it does not extend the scale-series protocol.

## 1. Specification

- A corpus is a finite set of objects with source text and a declared dependency relation D (edges, each tagged logical, proof or representational).
- A change is the mutation of one object m (here: the numeric body of a definition, so every dependent that elaborates against its value may fail).
- **Lean truth** T(m) is the set of objects o != m that, after the mutation, fail to elaborate or whose `#print axioms` contains `sorryAx`, in a corpus that elaborates with no errors before the mutation. Truth is defined by Lean, never by the generator.
- A **re-verification rule** R maps (corpus, m) to a predicted set. R is **sound** on a change if T(m) is a subset of R(m). It is **precise** to the extent |R(m) minus T(m)| is small. Cost is |R(m)|.
- Rules compared: (a) declared reverse closure of D (all edge classes, programme nodes included); (b) reverse closure of edges extracted from Lean's elaborated terms; (c) extracted proof-term edges only; (d) module granularity (everything in range). Rule (a) is the candidate; (b) to (d) are the existing baselines.
- Observed in the earlier sample: (a) sound in 5 of 5, (b) in 3 of 5, (c) in 0 of 5 (`ERRATA.md`). That sample is too small to support a claim.

## 2. Question and decision rule

Is rule (a) sound on a larger, stratified sample, and how much does it over-invalidate relative to Lean truth?

- 50 definition mutations on the same 6,000-object new10 corpus (objects 0 to 5,999 of the S1 store), sampled with seed 20261210, stratified by declared reverse-closure size: 12 or 13 each in the bins 2 to 5, 6 to 20, 21 to 60, and 61 or more (fewer if a bin has too few candidates; shortfalls are reported, not refilled from other bins).
- **Outcome A (supports soundness on this corpus):** rule (a) misses nothing in all 50. Report the 95 percent upper bound on the per-change miss rate (about 5.8 percent for 0 of 50) and the mean ratio |R|/|T|.
- **Outcome B (refutes):** any miss by rule (a). Report each missed object with its kind and which declared edge was absent. Nothing is then claimed about soundness.
- Either outcome is reported. This experiment cannot show soundness beyond this generator and mutation class, and cannot address declared programme dependencies that are wrong, because the generator declares them consistently.

## 3. Not done here

No change to the scale-series criteria, no 100M compute, no claim about real corpora. A second experiment (mutating a declared programme edge so it disagrees with the source, to test whether any rule detects an under-declared dependency) is the next step if outcome A holds.
