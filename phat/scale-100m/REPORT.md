# PHAT scale series to 100,000,000 objects: report

Branch `phat-scale-100m`. Preregistration: `PREREG.md` (with Amendment 1). Frozen items untouched: `phat/manifesto.html`, the v0.1 and v0.2 baselines, the website. Large corpora stay outside Git; this directory holds generators, seeds, manifests and compact results (`results/`). Final run of the series: 2026-12-10, ending 05:15 UTC.

## 1. What was run

| stage | objects | workloads | status |
|---|---|---|---|
| S0 | 100k to 400k, unchanged v0.2 | squares family | done |
| S1 | 1,000,000 | new10 (plus ablation: reuse, sqrt, new10, new1) | done |
| S2 | 10,000,000 | new10, reuse | done |
| S3 | 100,000,000 | new10 and reuse, tower mode (programme nodes) | done |

Both S3 stores were built, integrity-checked, fully verified and queried. Workloads: `new10` (N/10 distinct symbols, a Lean-side build exists for it) and `reuse` (256 symbols; no Lean-side build by design).

## 2. Interruptions, and how time is counted

The task brief mentioned two sandbox interruptions. The record shows **five** (approximate times, UTC, 2026-12-09 and 2026-12-10). The cause was the same each time: the sandbox VM restarts between turns and kills background processes; disk persisted. Evidence is the `uptime` resets in `results/s3-chain-log.txt` and my in-session observations; the first four times are not machine-logged to the second.

1. Earlier in the session: new10 ingest interrupted; resumed. Partitions 0 to 9 were written before the interruption (mtimes 23:22 to about 23:24), partitions 10 to 99 by the resumed run (start 23:25:26, last partition 23:55:58).
2. About 02:05 (reuse verification, single stream).
3. About 03:12 to 03:17 (relaunch, uptime 50 s at 03:17:09).
4. About 03:28 (uptime 138 s at 03:29:10; 03:30:46 uptime 234 s).
5. About 03:56 (uptime 14 s at 03:56:40).

Uninterrupted execution time versus cumulative runtime:

| item | uninterrupted segment(s) | cumulative |
|---|---|---|
| new10 ingest | the recorded `wall_s` = 1,832.1 s covers **only the resumed run** (partitions 10 to 99). Partitions 0 to 9 were built before interruption 1 and their time is not in that number | not recorded for the first segment; do not read 1,832.1 s as the full build time. Throughput 54,582 objects/s is therefore inflated by the omitted segment (it counts all 100M objects over the resumed segment's time) and is **not a valid whole-build rate** |
| reuse ingest | one uninterrupted run, 1,065.0 s (01:22:11 to 01:39:56) | 1,065.0 s; 93,897 objects/s is valid |
| new10 verification (fidelity plus reconstruction) | single stream, no interruption: 1,430.3 s plus 569.3 s | same |
| reuse verification | final uninterrupted stretch 04:25:15 to 05:15:45 (3,030 s wall, one segment from partition 16 on) | per-partition compute summed over all 100 partitions: fidelity 1,888.9 s plus reconstruction 1,588.7 s; segments that were killed mid-partition are not in the sums |
| closures (S3) | each closure bench ran in one segment (reuse 04:02:36 to 04:04:20; clean new10 04:21:43 to 04:23:11) | same |

Consequence for the build-rate comparison: the new10 versus reuse build speeds at S3 (54.6k versus 93.9k objects/s) are **not comparable**. S2 builds were single runs and are comparable to each other.

## 3. Verification of reused artifacts

Verification of the reuse store changed form because of the interruptions, which is disclosed here as a protocol-implementation change, not a hypothesis change:

- `harness/verify.py` (single stream) could not complete in one segment. `harness/verify_resumable.py` performs the same checks per partition with checkpoints; the checks are identical (acyclic order certificate, dangling destinations, full fidelity against the oracle, whole-corpus reconstruction). One defect was found and fixed in it (a connection closed by the store's LRU eviction at partition 16); partitions 0 to 15 had been verified before the fix and were not redone.
- Reconstruction digests for the reuse store are **per partition**; the digest-of-digests is not comparable with the single-stream sha256 of the new10 store.
- `harness/integrity.py` (read-only): SQLite `quick_check` on all 100 partitions of both stores: ok. new10: 100,000,000 objects, 166,425,373 edges, no leftover `-wal`/`-shm`, `build.json` sha256 `5ec6d3d4...4111`. reuse: 100,000,000 objects, 176,193,425 edges, 14 leftover `-shm` files (reader artefacts, no `-wal`), `build.json` sha256 `1d0d76a5...e9d5`.
- Ordering caveat: the chain script continued past the failed verify stage, so the reuse closure benchmark, the integrity check and the clean new10 closure rerun ran **before** the reuse verification had finished. The closure results on the reuse store (04:02:36 to 04:04:20) therefore preceded its completed verification; the verification then passed with no mismatches, so no result is affected, but the order is recorded.

Results:

| store | objects | acyclic violations | dangling | fidelity mismatches | reconstruction |
|---|---|---|---|---|---|
| s3 new10 | 100,000,000 | 0 | 0 | 0 | 6,275,446,039 bytes, byte-identical (sha256 `264a86d6...`) |
| s3 reuse | 100,000,000 | 0 | 0 | 0 | 6,089,450,121 bytes, 100 of 100 partitions byte-identical |

## 4. Dependency-closure retrieval (the question added in Amendment 1)

Cold median latency in ms (page cache evicted, empty SQLite cache), by closure-size bin (median closure sizes 14, 91.5, 1,138, 7,570 for new10):

| corpus | bin 10 | bin 100 | bin 1000 | bin 10000 |
|---|---|---|---|---|
| 1M (S1) | 0.865 | 3.277 | 11.10 | 44.96 |
| 10M (S2) | 1.28 | 4.29 | 20.7 | 85.6 |
| 100M, first run (contended, with `--lean`) | 6.97 | 13.16 | 54.62 | 218.3 |
| 100M, clean rerun (no `--lean`, quiet machine) | 15.0 | 25.5 | 80.7 | 287.3 |
| 100M reuse (different closure sizes: 13.5, 93, 1,287, 12,513) | 3.69 | 15.99 | 106.4 | 314.9 |

Warm medians at 100M new10 (clean): 0.041, 0.304, 5.30, 36.3 ms.

**Preregistered criterion** (median cold latency at 100M within 3x of 1M for the same bin): **not met** in either 100M run. Ratios to 1M: first run about 8x, 4x, 4.9x, 4.9x; clean rerun about 17x, 7.8x, 7.3x, 6.4x. The clean rerun was slower, not faster, so the contention explanation is **not supported**; cold values differ between the two 100M runs by 1.3 to 2.2x, so the cold figures are sensitive to the environment (VM page-cache state after a restart is one candidate; not tested). Warm ratios were about 1.4x, 1.5x, 2.7x, 2.9x. In every run the retrieved set equals the oracle and reconstructions are byte-identical. Pooled fit over 188 cold measurements: latency grows roughly as closure size to the 0.62 and corpus size to the 0.44; between 1M and 100M that predicts about 7.6x for the same closure. Access cost is therefore **not** independent of corpus size on this setup.

## 5. Hypotheses

- **H1 (identity, reconstruction, fault detection):** holds at S1, S2, S3 for byte-identity, fidelity and injected-fault detection. The known preregistered negative stands: programme-node proofs use `have _ := n`, which Lean erases, so their declared dependencies are not enforced by Lean. On the non-programme rows of the 6,000-object Lean comparison (`s1-deps-lean-new10.json`), the declared reverse closure for one mutated definition missed 2 objects and over-invalidated 9 (not sound as a prediction of what Lean rechecks). Incremental re-verification from declared edges alone is therefore not established.
- **H2 (storage versus optimised Lean):** **not supported at S3 new10** as measured. PHAT store 11,017,760,768 bytes (objects, edges and indexes, enough to reconstruct) against the Lean-side shards 6,342,047,689 bytes plus index 1,503,494,144 bytes (7.85 GB), about 1.4x larger. Only the L variant was built at S3; the B variant and the reuse workload were not built Lean-side, so "best Lean total" at S3 is not established beyond L. Earlier-stage ablations are in `results/RESULTS-TABLES.md`.
- **H3 (cheaper retrieval than Lean side):** not supported after equal engineering at S1 and S2 (PHAT and the L-side index are within noise). At S3 the like-for-like table shows lower PHAT figures than L, but the L figures come from the contended first run (`--lean` ran alongside) and no clean L rerun exists. No H3 conclusion is drawn at 100M.
- **H4 (cross-corpus reuse):** partial. By name or raw text, 0 of 1,000 cross-dimension duplicates are found; by canonical statement 982 of 1,000. A statement-text index finds same-dimension renamed copies equally well, so an optimised Lean-side index matches PHAT there; cross-dimension detection needs the canonical parser.
- **H5:** untested, as preregistered. The Alpoge accounting simulation is cost accounting under stated assumptions, not evidence for H5.

Symbol registry at 1M and 10M symbols: insert about 3 s per million, collisions on identical `cid` or on identical `slu` in the same context and kind are rejected, same `slu` in another context accepted (`s3-symreg-scale.json`).

## 6. Limits

- One 2-CPU, 7 GB, shared sandbox; the machine was also running other jobs during several stages. Single runs per cell except the two 100M new10 closure runs, which disagree by up to 2.2x on cold latency.
- Synthetic, deterministic generator; not a real mathematical corpus. Programme nodes are declared, not Lean-enforced.
- Lean was elaborated only on the shards actually built (new10 L-side); no kernel verification is claimed for the other objects.
- Cold-cache figures were taken after VM restarts in some cases, which may inflate them.
- Nothing here says PHAT outperforms optimised Lean. The measured advantages are identity and reconstruction fidelity, cross-dimension duplicate detection, and sub-linear but non-flat retrieval growth.

## 7. Note for NASA-style use (prospective)

This is a prospective mapping, not a NASA result and not an evaluation on NASA data. Dependency retrieval corresponds to tracing a requirement's prerequisites; byte-identical reconstruction corresponds to reproducing the exact Lean input under review; incremental re-verification corresponds to identifying which declarations need rechecking after a change. Each was measured here only on synthetic corpora at the scale and workload stated above: dependency retrieval to 100M objects (cold latency grew about 6 to 17x for the same closure from 1M, preregistered criterion not met); reconstruction byte-identical to 100M; incremental re-verification from declared edges tested only on a 6,000-object sample, where the declared prediction was not sound (section 5, H1). The experiment and its baselines are kept as preregistered.
