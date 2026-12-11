# 100M retrieval bottleneck: diagnosis from recorded logs (Stage 0)

Source: phat/perf/RESULT-PERF.md, RESULT-FANOUT.md, RESULT-FANOUT-INDEX.md, RESULT-MATHLIB-GRAPH.md, RESULT-PLACEMENT.md on branch phat-reverify (commit c8b3e1b6 in the cloud copy; raw profiles results/profile-100m-new10.json, profile-10m-new10.json). Not re-measured. Frozen results are not modified.

Checks of the figures in the briefing (all confirmed against RESULT-PERF.md): baseline bin 10000 is 55.78 ms at 1M and 162.40 ms at 100M; C2m is 5.84, 7.44 and 59.31 ms at 1M, 10M and 100M; 162.4/59.31 = 2.74x, a 63.5% reduction; C2m 100M/10M = 8.0x. The 100M figures are a diagnostic, not a PHAT-versus-Lean comparison and not a re-score of the 3x criterion.

Causes, with evidence:
1. Environment. First touch after idle took 1,262 to 4,998 ms (7 ms of CPU in 2.5 s wall) against 2 to 192 ms on repeats 1 and 2. The frozen cold figures sit at uncontrolled points of this range. This is why a same-state protocol is required (see 04).
2. Per-node CPU in Python and SQLite: 55 to 70 percent of baseline wall time, about 10 to 12 microseconds per node at every scale. C2m removes most of it (55.8 to 5.8 ms at 1M).
3. Partition opens and first touches: about 0.3 ms per partition touched, rising from 1 partition (1M) to up to 17 (100M, largest bin; 7 for the 14-object closure, 2.3 ms). This is the floor that C2m exposes and that makes C2m 10 to 67 times its own 1M figure.
4. Page-touch growth: about 0.15 pages per query at 1M against 0.33 at 100M, because a closure spread over many partitions shares fewer pages.
5. Workload locality: the generator draws dependencies uniformly from all earlier history, so locality is absent by construction. The real Mathlib graph (567,030 declarations, 100 partitions) shows the baseline touching 25 to 33 partitions for closures of 1,000 to 3,000 nodes; placement orderings reduce fan-out by at most 5 to 9 percent.

Partition-independence already shown: a global compact index (C2g) removed the partition-count dependence at 10M (P100/P1 about 1.0 to 1.1) and on the real Mathlib graph (0.93 to 1.17). It was not measured at 100M, and its index size was 14.3 to 15.1 percent of the store against the registered 10 percent (not met). D4 (a 10M store split into 100 partitions of 100,000 objects) was not built.

Consequence for the trunk hypothesis. The existing 100M store is already 100 partitions of 1,000,000 objects: bounded units. A trunk of B = 1M with a per-trunk index is the current layout. Bounded size alone is therefore not new, and a global index already neutralizes the partition count. Whatever the forest claims beyond this has to come from the shared-seed mechanism, and it has to beat a global index and memoized hub closures built with the same boundaries. That is the comparison 04 is designed to isolate.

Not established: which of causes 3 and 4 dominates at 100M (C2g at 100M and D4 are the discriminating measurements); anything on real payloads; anything about incremental index maintenance.
