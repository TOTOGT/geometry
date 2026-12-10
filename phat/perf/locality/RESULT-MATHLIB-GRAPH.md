# Result: real Mathlib graph workload (follows PREREG-MATHLIB-GRAPH.md, Amendment 1)

2026-12-10. 567,030 declarations, 8,014,775 edges, synthetic records, SQLite store of 242 MB (100 partitions) and 237 MB (1 partition). Six configurations: base, C2m, C2g at 1 and 100 partitions; 16 targets per bin; cold method, warm-up pass, 3 repeats, interleaved. Every retrieval equals the in-memory oracle and every retrieved record equals the written record in all six configurations. Raw: `../results/real-mathlib-567k.json`; code: `build_real.py`, `real_bench.py`.

Median wall ms (p95 / max), median closure size per bin in the first column, per-node microseconds in the last row of each cell:

| bin (median closure) | P1 base | P100 base | P1 C2m | P100 C2m | P1 C2g | P100 C2g |
|---|---|---|---|---|---|---|
| 10 (8) | 0.85 (1.3/1.5) | 1.38 (3.0/3.7) | 0.71 (1.4/18) | 0.64 (1.1/1.4) | 0.71 (1.4/1.5) | 0.83 (1.4/1.9) |
| 100 (76) | 2.37 (4.3/5.0) | 4.02 (6.8/7.2) | 1.35 (2.3/2.3) | 1.41 (2.4/6.7) | 1.45 (2.1/5.4) | 1.50 (2.5/3.0) |
| 1000 (1,139) | 25.2 (41/55) | 44.0 (92/103) | 7.5 (11/14) | 8.4 (13/15) | 8.6 (14/21) | 8.0 (12/14) |
| 3000 (2,075) | 50.7 (84/90) | 105.8 (247/255) | 12.2 (23/34) | 14.4 (22/25) | 13.5 (20/21) | 12.6 (22/28) |

Partitions touched by the baseline at 100 partitions (median): 2.5, 5.5, 25, 33.

## Registered rules
1. Fan-out on real structure: baseline P100/P1 per-node ratio 1.5 (bin 10), 1.6 (bin 100), 1.9 (bin 1000), 2.5 (bin 3000). The rule asks at least 1.3 for bins of 100 nodes or more: **met**. Unlike the synthetic new10 workload, the penalty grows with closure size here, because real closures spread across many partitions.
2. Index partition-independence: P100/P1 wall ratio for C2m 0.90, 1.04, 1.13, 1.18 and for C2g 1.17, 1.03, 0.93, 0.93; the rule asks at most 1.2 in every bin: **met** for both. The index is faster than the baseline in every bin at either partition count (3.4 to 7.4 times for closures of 1,000 or more at 100 partitions).
3. Both new10 conclusions (fan-out costs real time; a partition-independent index removes the dependence) are **confirmed** on a real dependency structure, at 567k objects.

## Caveats
- The global index is 36.6 MB against a 242 MB store (15.1 percent), above the registered 10 percent, but the records here are placeholders of a few bytes; the percentage is not comparable to a store with real Lean payloads and should not be quoted as a storage result.
- 567k objects, one machine, one real graph (Mathlib), cold method as before. The registered absolute latency criteria are stated for 100M and are not evaluated here. The 3x criterion was not applied (no 1M reference on this workload).
- The records are synthetic, so there is no Lean-level verification content; retrieval structure only.
