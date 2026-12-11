# Preregistration: bounded generative trunks (engineering hypothesis)

Registered by local commit on branch phat-g96-trunk-experiment. SHA-256 of this file: PREREG-04.sha256. No benchmark has been run. Any later change is an amendment appended below with date and reason; this text is not edited.

## 1. Three separate statements
- H-engineering (tested here): a corpus grown by multiplying bounded trunks of capacity B, with a shared seed table for heavily referenced objects, retrieves dependency closures at 100M faster than, or as fast as with less memory pressure than, the best conventional structure built on identical partition boundaries.
- G-series mapping (not tested, unresolved): no map from G-order to B exists. Capacities here are not called G-orders. G96 is the founder's proposed ceiling; this experiment cannot confirm or refute it until a mapping is defined (Stage B).
- Founder's proposed ceiling G96: recorded as a hypothesis only.
Frozen and untouched: phat/scale-100m (REPORT.md at 9d7ae37, ERRATA.md), the 3x criterion and its recorded failure (PHAT 11.02 GB vs Lean-side 7.85 GB), the phat-reverify results, the C2m/C2g results.

## 2. Parameters, fixed now
- Reference capacity B0 = 1,000,000 objects (the existing partition size of the 100M store). Sweep: B0/2, 2B0/3, B0, 4B0/3, 2B0, applied at N = 10M (trunks: 20, 15, 10, 8 (last short), 5).
- Multiplication series at fixed B0: N = 1M, 2M, 4M, 8M, 16M, then 100M (trunks 1, 2, 4, 8, 16, 100).
- Seed table rule: seeds are the top q percent most-referenced objects, q in {0.1, 1}, fixed before measurement; rule applied identically to every arm that uses a hub structure.
- Corpus: existing deterministic generators (new10, reuse) with the frozen seeds; plus the real Mathlib graph (567,030 declarations) for edge statistics only. Synthetic dependencies are uniform over history, so synthetic latency results do not transfer to real libraries.

## 3. Arms (identical partition boundaries and identical objects)
- F: forest = trunks of capacity B + shared seed table + per-trunk index (this proposal).
- P-ctl: conventional partitioned store, same boundaries, baseline retrieval.
- C2m: per-partition memory-mapped CSR index, same boundaries.
- C2g: one global compact index (partition-independent), same store.
- MEMO: conventional memoized closures for the same top-q objects as the seed table, equal memory budget.
- BMP: compressed-bitmap closures for the same objects, equal memory budget.
- LEAN: Lean-side shards plus index, wherever the operation is comparable (storage and reconstruction; retrieval is not compared unless a comparable operation is defined).
The generative contribution is the difference between F and the best of {C2g, MEMO, BMP} at equal memory.

## 4. Measurements
Closure bins 10, 100, 1,000, 10,000 as in the frozen harness, 16 targets per bin, identical targets across arms. Per cell: median, p95, max wall time over at least 3 interleaved repeats after one warm-up. Separately reported: first touch after idle, same-state cold (guest cache evicted), warm, index load, output materialization. Also: local versus cross-trunk retrieval (by number of trunks touched), peak RSS, minor and major page faults per query (getrusage), cross-trunk edge fraction, seed access frequency and cache residency, seed duplication bytes (replicated per trunk minus shared), coordination overhead (extra lookups per closure), worst-case retrieval, storage and index bytes, reconstruction integrity, invalidation correctness and propagation. Record hardware, memory limit, concurrent load, page-cache state.

## 5. Cost function for the capacity sweep, fixed now
J(B) = 0.5 * R + 0.3 * X + 0.2 * Z, where R is the geometric mean over the four bins of (F median same-state cold latency at B) / (C2g median at the same N), X is the cross-trunk edge fraction, Z is (index plus seed bytes) / store bytes. Sensitivity: the same with equal weights. A capacity is called distinguished only if it is within 10 percent of the minimum J under both weightings and the minimum is interior to the sweep. Otherwise the result is "not distinguished" or "optimum elsewhere". No capacity is called optimal on the basis of one run.

## 6. Criteria
Necessary (any failure invalidates the architecture claim at that scale):
- E1 integrity: closure equals the oracle and reconstruction is byte-identical for every target in every arm; 0 dangling edges; trunk sizes at most B; unique homes.
- E2 invalidation soundness: at least 50 mutations with a new seed (not 20261210), at least 15 crossing trunk boundaries, at least 10 mutating a seed in the shared table, at least 5 deleting or redefining a seed; independent oracle (reverse closure from the raw edge list, separate code path). Zero misses is necessary evidence, not a proof; one miss fails. Over-invalidation is reported, not scored.
Comparative:
- E3 generative contribution: F is faster than the best of {C2g, MEMO, BMP} at equal memory in at least 3 of 4 bins, by at least 10 percent of the median, with the 95 percent bootstrap interval over targets excluding zero. If a conventional alternative performs as well or better, that is the reported result.
- E4 scaling: the frozen 3x ratio (cold latency at N over latency at B0 for the same bin) is reported for every arm as a descriptive metric. It is not a gate, because it penalized C2m for an absolute improvement. Registered absolute bounds from RESULT-FANOUT-INDEX.md are re-evaluated at 100M: at most 100 ms for closures up to 1,000 and 500 ms for up to 10,000 (same-state).
- E5 storage: total bytes against LEAN at 100M, reported. Index bytes against the registered 10 percent of store. No storage advantage is claimed unless the total is below LEAN.
- E6 cross-trunk: median latency of closures touching 2 or more trunks relative to intra-trunk closures of the same size, reported by trunks touched, with worst case.
The architecture is considered supported only if E1, E2 and E3 all hold at 10M and again at 100M.

## 7. Gates and stopping
Stage 1 (10M, bounded-trunk feasibility), Stage 2 (equal-condition comparison with the conventional arms), Stage 3 (100M) only if Stage 2 meets E1, E2 and E3. If Stage 2 fails E3, the result is published as negative and Stage 3 is not run. Inconclusive rule: a cell with relative spread above 30 percent between interleaved repeats is inconclusive and not counted; if more than half the cells of a stage are inconclusive, the stage is inconclusive and nothing is claimed.

## 8. Known limits, stated in advance
- Environment: shared 2-CPU, 7 GB cloud sandbox, no confirmed quiet machine, no new spending. Cold results sit at uncontrolled points of a range that spans 1,000-fold on first touch; same-state protocol and interleaving are mandatory.
- Disk: the sandbox had about 2.9 GB free at registration; each 10M store is about 1 GB, so Stage 1 needs space cleared or a different location before it can run. The stores used by earlier runs were not present in this session.
- Synthetic corpus; no Lean verification content; retrieval and integrity only; generated objects are not verified theorems.
- Not claimed: speed or storage advantage over Lean, incremental re-verification soundness (still depends on a complete dependency record), institutional economics, anything about space deployment or CADASTRO.

## 9. Amendments
None.
