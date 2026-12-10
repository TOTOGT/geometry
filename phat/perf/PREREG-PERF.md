# Cold-retrieval performance engineering: diagnosis and candidates (registered before measurement)

Written 2026-12-10. The preregistered scale-series criterion is retained unchanged: median cold latency at 100M within 3x of the 1M figure for the same closure-size bin (`phat/scale-100m/PREREG.md`). It was failed in both 100M runs. `phat/scale-100m/` and its baselines are not modified; everything here is new code that imports the frozen harness.

## Diagnosis questions and the measurements that answer them

All on the existing 100M new10 store (read-only), same targets as the frozen benchmark (same seed and pool), page cache evicted per target as in the frozen benchmark.

- D1. Where does cold time go? Per target: connection opens (including the pragmas `connect` runs), first query per partition, later queries, Python traversal, CPU time versus wall time, bytes and read syscalls.
- D2. Does cold latency track the number of distinct partitions touched? Regress wall time on distinct partitions and on queries.
- D3. Why was the quiet rerun slower than the contended run? Repeat the identical cold run three times on the now-quiet machine. If the figures move between repeats by as much as the two frozen runs differ (1.3 to 2.2x), the difference is environmental; if they are stable and match the frozen quiet run, it is not.
- D4. Is fan-out (partition count) or corpus size the driver? Build a 10M store with 100 partitions of 100,000 objects (a copy of the harness with PSIZE changed; the frozen harness is untouched) and measure it against the 10M store with 10 partitions.

## Candidates (isolated, none changes the frozen baseline)

- C1. Lighter connection open for read-only retrieval (no `journal_mode` pragma on open, read-only mode).
- C2. A compact dependency index: per partition, a flat binary array of destination ids with an offset table, memory-mapped, replacing per-query SQL on `edges`.
- Further candidates follow only if D1 to D4 point to them.

## Acceptance rules for a candidate (new criteria, registered now)

A candidate may be considered for a 100M run only if, at 1M and 10M (and the 100-partition 10M store): the closure equals the generator oracle for every target; reconstruction is byte-identical for every target; and its cold median is no worse than the baseline's for every bin. A candidate's own scaling is reported against the original 3x criterion, measured against the same implementation's 1M figure; a candidate is never judged against the baseline's 1M figure alone. No 100M claim is made from smaller-scale results.
