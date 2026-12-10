# Result: cold-retrieval diagnosis and candidates (follows PREREG-PERF.md)

2026-12-10, one shared 2-CPU sandbox, existing new10 stores read-only (1M, 10M, 100M), same targets as the frozen benchmark. Raw data: `results/`. The preregistered scale-series criterion (cold median at 100M within 3x of the 1M figure) was failed in the frozen runs and is not re-scored by anything here.

## D3. Why the quiet rerun was slower: the environment, not the store

The identical cold measurement on the same 100M store, repeated three times back to back (`results/profile-100m-new10.json`):

| repeat | bin 10 | bin 100 | bin 1000 | bin 10000 (median ms) |
|---|---|---|---|---|
| 0 (first touch after idle) | 2,465 | 4,998 | 1,262 | 2,803 |
| 1 | 2.6 | 12.8 | 42.3 | 160.1 |
| 2 | 2.2 | 10.7 | 50.5 | 192.2 |
| frozen first run (contended) | 6.97 | 13.16 | 54.62 | 218.3 |
| frozen quiet rerun | 15.0 | 25.5 | 80.7 | 287.3 |

Repeat 0 spent about 7 ms of CPU in 2.5 s of wall time: the wait is in the storage layer below the guest page cache, which the benchmark's eviction does not reach. Repeats 1 and 2 (guest cache evicted, lower layers warm) are 5 to 1,000 times faster. The frozen runs sit at different points between these states; the quiet rerun, taken right after a sandbox restart, is 1.7 to 6 times slower than the same measurement now. Conclusion: the cold figures are dominated by an uncontrolled environmental variable, which is why the two frozen 100M runs differ by 1.3 to 2.2 times in the direction opposite to contention. The frozen result stands as recorded.

The same-state comparison (repeats 1 and 2, same session): 100M over 1M is 2.2 to 3.1 (bin 10), 3.0 to 4.0 (bin 100), 2.4 to 2.9 (bin 1000), 2.8 to 3.4 (bin 10000). Nominal bins do not hold the closure size fixed across scales (for the largest bin the profiled targets average about 5,100 nodes at 1M and 8,300 at 100M), so this is a diagnostic, not a re-run of the criterion.

## D1 and D2. Where the time goes (repeats 1 and 2, medians; `results/profile-*.json`)

- About 55 to 70 percent of wall time is CPU in the Python and SQLite per-query path, roughly 10 to 12 microseconds per node at every scale. Python graph traversal itself is about 3 percent.
- Partition opens cost 0.2 to 0.3 ms each and equal the number of partitions a closure touches (1 at 1M, up to 17 at 100M for the largest bin): 63 percent of the 14-object closure's 2.2 ms at 100M, 3 percent of the 7,570-object closure's.
- Page reads per query rise with scale (about 0.15 pages at 1M, 0.33 at 100M for the largest bin): a closure's nodes share pages when they sit in one 1M-object partition and mostly do not when spread over many. A 1M partition also caps the distinct pages any closure can touch, which flatters the 1M baseline.
- The generator draws dependencies uniformly from all earlier history, so locality is absent by construction; real libraries are likely more local. That caveat applies to every conclusion here.

## Candidates (all isolated; closure equals the oracle and reconstruction is byte-identical for every target, every variant, every scale)

Cold median ms, same-session interleaved runs (`results/cand-*.json`):

| variant | scale | bin 10 | bin 100 | bin 1000 | bin 10000 |
|---|---|---|---|---|---|
| baseline | 1M | 1.14 | 3.62 | 17.10 | 55.78 |
| baseline | 100M | 3.55 | 13.03 | 39.20 | 162.40 |
| C3 batched sorted frontier | 1M | 1.15 | 3.35 | 13.87 | 42.45 |
| C3 | 100M | 3.32 | 13.49 | 34.67 | 137.01 |
| C2m compact CSR index, mmap | 1M | 0.07 | 0.18 | 1.02 | 5.84 |
| C2m | 10M | 0.08 | 0.26 | 0.80 | 7.44 |
| C2m | 100M | 2.30 | 12.20 | 27.62 | 59.31 |

C1 (lighter open) changed nothing measurable and is dropped. C2 (numpy memmap) was slower than baseline for small closures and is superseded by C2m.

Against the registered acceptance rule (exact, and no worse than baseline in every bin): C2m passes at 1M, 10M and 100M; C3 is within noise of baseline for the small bins. C2m is 1.5, 1.1, 1.4 and 2.7 times faster than baseline at 100M. Its index is 1.0 GB for 100M objects and was built in 9 minutes from the store.

**Scaling of each variant against its own 1M figure** (the original 3x criterion applied as registered): baseline 3.1, 3.6, 2.3 and 2.9; C3 2.9, 4.0, 2.5 and 3.2; **C2m 31, 67, 27 and 10**. C2m is faster at every scale, but because it removed most CPU cost it exposed a floor that does not scale: at 100M the 14-object closure takes 2.3 ms for 7 partitions, about 0.3 ms per partition (open, map, two page touches), where the 1M closure takes 0.07 ms in one. The ratio criterion therefore penalizes the optimization, and C2m fails it by a wide margin. This is reported as it is. A second criterion, for example an absolute cold-latency bound at 100M, would have to be registered separately before any test; none is introduced here.

## Diagnosis

| cost | class | evidence |
|---|---|---|
| per-node SQL and Python overhead (55 to 70 percent of baseline wall time) | implementation | removed by C2m: largest bin at 1M, 55.8 to 5.8 ms |
| partition open and per-partition first touch (about 0.3 ms each) | architecture (partitioned layout with uniform-history dependencies) | C2m at 100M versus 1M; opens equal partitions touched |
| page-touch growth with scale (about 2x pages per query) | architecture and workload locality | read bytes per query rise from 620 B (1M) to 1,330 B (100M); small partitions saturate |
| 1.3 to 6x swings between runs; seconds on first touch | environment | repeat 0 versus repeats 1 and 2; frozen quiet rerun slower than now |

## Not done

- D4 (a 10M store split into 100 partitions of 100,000 objects) was not built; it would separate fan-out from total size directly. It is the next measurement that would discriminate.
- No locality-preserving id assignment was tried, and the workload gives none to exploit.
- No candidate was measured on a real or more local corpus.
