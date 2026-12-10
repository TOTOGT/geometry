# Result: compact dependency index versus partition count (10M new10, 1 and 100 partitions)

2026-12-10. Follow-up to RESULT-FANOUT.md. Same targets as the fan-out experiment (16 per closure-size bin), same cold method, 3 timed repeats after one warm-up, configurations interleaved per target. Variants: `base` (frozen retrieval), `C2m` (per-partition memory-mapped CSR), `C2g` (one global CSR: single offsets file, uint64, and single data file). All six configurations: closure equals oracle and reconstruction is byte-identical for every target. Raw: `results/fanout-idx-10m.json`; code: `fanout_idx_bench.py`, `../candidates.py` (`build_global`, `StoreC2g`), `../build_fan_csr.py`.

Wall time, median ms (p95 / max):

| bin | P1 base | P100 base | P1 C2m | P100 C2m | P1 C2g | P100 C2g |
|---|---|---|---|---|---|---|
| 10 | 1.49 (1.9/5.0) | 3.72 (4.9/6.1) | 2.22 (2.8/3.2) | 2.51 (3.3/4.4) | 2.25 (4.0/4.6) | 2.38 (3.2/22.8) |
| 100 | 5.99 (8.2/10.0) | 16.08 (24.8/32.3) | 9.68 (16.2/23.0) | 10.27 (16.8/31.0) | 10.31 (15.7/18.3) | 10.65 (15.6/17.5) |
| 1000 | 29.11 (50/53) | 39.31 (70/81) | 13.21 (25/35) | 12.81 (26/33) | 15.02 (28/33) | 13.87 (29/36) |
| 10000 | 126.3 (203/249) | 170.3 (299/393) | 37.0 (62/67) | 35.7 (57/75) | 44.3 (63/98) | 41.8 (69/86) |

## Findings
- The index removes the partition-count dependence in this experiment: P100/P1 wall ratio is 1.13 / 1.06 / 0.97 / 0.96 (C2m, bins 10 to 10000) against 2.5 / 2.7 / 1.35 / 1.35 for the baseline. For closures of 1,000 nodes or more it is 2.3 to 3.5 times faster than the baseline at either partition count, and at P100 it gives lower tails (bin 10000 max 75 vs 393 ms).
- For small closures (10 and 100 nodes) at one partition the index is slower than the baseline (2.2 vs 1.5 ms; 9.7 vs 6.0 ms), because cold page faults on two mapped files cost more than one SQLite B-tree descent. The index helps small closures only when the baseline is fanned out (P100: 2.5 vs 3.7 ms; 10.3 vs 16.1 ms).
- A single global index is no better than per-partition indexes here (it is 5 to 20 percent slower in the larger bins, from the wider uint64 offset array). Its advantage is structural: no per-partition handle management and no dependence on the partition layout.
- Index size: global offsets 80 MB plus data 66.6 MB (146.6 MB) for 10M objects and 16.6M edges, against a 1.02 GB store: 14.3 percent. The registered criterion is at most 10 percent. **Not met as built.** A uint32 offset array would give 106.6 MB (10.4 percent, still above); fewer offset entries (index only objects with outgoing edges, or sampled offsets) is the next candidate. Build time: 65 s per-partition CSR plus 0.3 s concatenation at 10M, so about 650 s per 100M by extrapolation (criterion 1 h).
- Registered absolute criteria at 10M: all of cold latency 100 ms / 500 ms for closures up to 1,000 / 10,000 are met by C2m and C2g (median 13 to 15 ms and 36 to 44 ms), and by the baseline too at 10M. They are the criteria to re-evaluate at 100M, where the baseline median at 10,000 is 162 ms.

## Limits
10M only, one workload, one machine. C2m and C2g read the dependency graph from the index but reconstruction still reads object records from SQLite (not timed here; exactness check only). The index must be rebuilt or extended on append; incremental maintenance is not tested.
