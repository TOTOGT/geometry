# Partition fan-out experiment and complementary engineering criteria (registered before execution)

Written 2026-12-10, before any fan-out measurement. The original criterion is retained unchanged and its recorded failure stands: median cold latency at 100M within 3x of the 1M figure for the same closure-size bin (`phat/scale-100m/PREREG.md`). Frozen artifacts are not modified.

## 1. Experiment: is the scaling penalty fan-out or corpus size?

Hold constant: the 10,000,000-object new10 tower corpus (generator seed 1), its dependency graph, object representation, the baseline retrieval algorithm (`Store.closure`, one SQL query per node, `MAX_OPEN` = 16 connections), the target sample (same pool and seed rule as the frozen benchmark, 16 targets per closure-size bin, pool 800), and the cold procedure (page cache of every store file evicted, new connection, empty SQLite cache, per target).

Vary only partition size: stores with 1 partition (10,000,000 objects each), 10 partitions (1,000,000; the existing S2 store) and 100 partitions (100,000). The code path is identical; only `PSIZE` differs, set at build and at query time. A fourth store of 1,000 partitions is built only if the three above leave the picture unclear.

Reference points for corpus size at the same partition size: the 1M store (1 partition of 1,000,000) against the 10M store with 10 partitions of 1,000,000.

Measured per target: distinct partitions touched; connection opens and total open time; time of first query per partition; later queries; wall and CPU time (cold, host layers as they are; each measurement is repeated three times after one untimed warm-up pass, with the three stores interleaved per target so that environmental state is shared); bytes read and read syscalls; closure equal to the generator oracle; reconstruction hash of the closure equal to the oracle's. Reported: median, 95th percentile and maximum per configuration and bin, and the per-node cost (wall per closure node) because closure size varies across stores.

Decision rules, fixed now:
- **Fan-out is the primary driver** if, at 10M, per-node wall cost at 100 partitions is at least 1.5 times that at 1 partition for the bins of 100 or more nodes, and at least half of the added wall time is accounted for by added open time plus first-query time per partition.
- **Corpus size is the primary driver** if per-node cost at 10M with 1 partition exceeds the 1M, 1-partition figure by at least 1.5 times, and the 100-partition store adds less than 1.2 times to that.
- Anything else is reported as mixed, with the numbers.
No claim is made about 100M from 10M data.

## 2. Complementary engineering criteria for candidates (registered now)

These supplement, and never replace, the 3x relative criterion. They are set from external or stated reference points, not from the candidates' measured results. They were set after the diagnosis run had shown baseline and C2m numbers; that dependence is disclosed, and each threshold below is justified independently of those numbers.

| metric | criterion at 100M generated objects | justification |
|---|---|---|
| absolute cold latency, host layers warm | median at most 100 ms for closures of up to 1,000 objects and at most 500 ms for up to 10,000 | 100 ms is the usual bound for a response perceived as immediate in an interactive tool; the second is five times that for large closures |
| absolute latency, first touch (host layers cold) | reported only; no threshold | depends on infrastructure below the guest; not controllable here |
| index storage overhead | additional index at most 10 percent of the PHAT store size | a candidate index should not meaningfully change the storage result already reported against the Lean side |
| index construction | at most 1 hour for 100M objects on the same 2-CPU sandbox, no manual steps | a rebuild after corpus growth must be routine |
| memory during retrieval | peak resident memory at most 512 MB for any single closure | the machine has 7 GB shared with other work |
| build throughput | at least 50,000 objects/s on a single uninterrupted run | the frozen reuse build ran at 93,897 objects/s; new10 at 10M at 40,617 |

Throughput is judged only on uninterrupted runs; the frozen new10 100M build time covers a resumed run only and is not used.
