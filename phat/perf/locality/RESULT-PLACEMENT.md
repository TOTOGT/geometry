# Result: placement ordering versus partition fan-out (offline, real graphs)

2026-12-10. `placement.py` places declarations into equal-size partitions under four orderings and counts partitions touched by closures of 2,000 random declarations (same sample for every ordering). Orderings: `decl` (environment order, baseline), `dfs_post` (each declaration placed after its unplaced dependencies), `hubs_first` (top 1 percent most-referenced first), `module_dfs` (dfs_post module by module). Graph: Mathlib, 567,030 declarations, 100 partitions of 5,671. Raw: `../results/placement-mathlib-p100.json`, `placement-schubert-p10.json`.

Median / p95 partitions touched, by closure-size decade:

| closure size | decl | dfs_post | hubs_first | module_dfs |
|---|---|---|---|---|
| 10 to 99 | 4 / 8 | 4 / 8 | 4 / 7 | 4 / 8 |
| 100 to 999 | 11 / 22 | 11 / 22 | 10 / 19 | 11 / 22 |
| 1000 to 9999 | 30 / 44 | 30 / 43 | 28 / 40 | 30 / 43 |

## Reading
Declaration order is already as good as the dependency-clustered orderings, because Lean's environment order is itself a topological order with strong module locality. Putting the most-referenced 1 percent first reduces fan-out by about 5 to 9 percent. No placement tested reduces fan-out by more than 10 percent. On this graph, placement is therefore not a substitute for a partition-independent index (which removed the partition dependence completely at 10M, RESULT-FANOUT-INDEX.md). The Schubert graph (1,439 declarations, 10 partitions) shows the same pattern at small scale.

## Limits
Offline counts only: partitions touched, not latency. One real graph of scale (Mathlib). More elaborate clustering (graph partitioners such as METIS, closure-aware replication of hub objects) is untested.
