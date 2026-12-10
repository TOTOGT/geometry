# Result: partition fan-out versus corpus size (follows PREREG-FANOUT.md)

2026-12-10. 10,000,000-object new10 tower corpus stored with 1, 10 and 100 partitions; same targets (16 per closure-size bin, identical closure sizes in every configuration), same retrieval code, three timed repeats after one warm-up pass, configurations interleaved per target. Closure equals the oracle and reconstruction is byte-identical for every target in every configuration. Raw: `results/fanout-10m.json`, `results/fanout-1m-reference.json`; analysis: `results/fanout-10m-analysis.txt`; code: `fanout_bench.py`, `analyze_fanout.py`, `build_psize.py`.

## Measurements (median ms; per-node cost in microseconds; cold = guest page cache evicted, lower layers as they are)

| bin | partitions | wall | p95 | max | per node | partitions touched | open time | CPU share |
|---|---|---|---|---|---|---|---|---|
| 10 | 1 / 10 / 100 | 1.51 / 2.95 / 4.34 | 2.2 / 4.4 / 7.1 | 2.2 / 4.5 / 7.4 | 107 / 205 / 310 | 1 / 4 / 6 | 0.26 / 0.81 / 1.33 | 66 / 70 / 68 % |
| 100 | 1 / 10 / 100 | 6.68 / 8.54 / 16.5 | 9.4 / 13.2 / 31.2 | 10.8 / 15.2 / 55.8 | 60 / 80 / 153 | 1 / 5 / 18 | 0.29 / 0.90 / 3.66 | 55 / 63 / 69 % |
| 1000 | 1 / 10 / 100 | 31.4 / 31.3 / 38.8 | 56.7 / 53.1 / 81.3 | 80.1 / 57.2 / 94.4 | 27 / 27 / 35 | 1 / 4 / 15 | 0.29 / 0.68 / 2.97 | 65 / 65 / 66 % |
| 10000 | 1 / 10 / 100 | 151 / 144 / 192 | 247 / 229 / 364 | 284 / 264 / 439 | 17.5 / 17.3 / 22.0 | 1 / 7.5 / 35.5 | 0.30 / 1.24 / 6.31 | 67 / 72 / 71 % |

(open time = connection open including pragmas; at 100 partitions the largest closures touch about 35 partitions, more than the 16 connections the store keeps, so some partitions are reopened.)

## Applying the registered decision rules

- Fan-out rule (per-node cost at 100 partitions at least 1.5x that at 1 partition for bins of 100 nodes or more, and at least half of the added wall time explained by added open plus first-query time): per-node ratio 2.53 (bin 100), 1.32 (bin 1000), 1.26 (bin 10000). The ratio condition holds only for bin 100. The second condition holds everywhere (added open plus first-query time is 114 to 139 percent of the added wall time). **Not met as written.**
- Corpus-size rule (per-node cost at 10M with 1 partition at least 1.5x the 1M figure, and the 100-partition store adds less than 1.2x): ratio 1.49 (bin 100), 1.66 (bin 1000), 1.29 (bin 10000), but 100 partitions add 1.26 to 2.9x. **Not met.**
- Outcome as registered: **mixed**.

What the numbers say: partition fan-out costs 1.3 to 2.9 times per node at 10M and accounts for the whole added wall time through opens and first queries, most strongly for small closures (2.5 to 2.9x for 14 to 112 nodes); corpus size alone adds 1.3 to 1.7 times per node from 1M to 10M with one partition. Neither effect alone explains a 3x penalty; each of the two is of the order of 1.3 to 2.9x, and they multiply. Tails widen with fan-out: the 95th percentile at 100 partitions is 1.5 times (bin 10000) to 3.3 times (bin 100) that at one partition, and the worst case reaches 440 ms against 284 ms.

## Limits

The 1M reference was run separately (different target set, per-node normalized) and not interleaved with the 10M stores. One machine, one workload (uniform-history dependencies). The retrieval algorithm and its 16-connection limit are held constant by design; the limit interacts with fan-out above 16 partitions and is part of what is measured. No inference to 100M beyond the direction of the effects.
