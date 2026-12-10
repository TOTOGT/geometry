# Registration: real-graph workload `mathlib-graph` (written before any build or timing)

2026-12-10. Replaces the synthetic `mathlike` generator, which failed fidelity in five versions (RESULT-MATHLIKE-GEN.md). `new10` remains the stress baseline.

## Workload
Dependency graph: the Mathlib declaration graph dumped by `DumpDeps.lean.tpl` (`/tmp/ps/mathlib_deps_all.tsv`, 567,030 declarations, all constants including internal ones, environment order). Every edge must point to a lower index (checked at build; build aborts otherwise), so the whole graph and every prefix is dependency-closed and acyclic. Objects: oid = declaration index; record (kind, k, a, v, c1, c2) = (Lean constant kind, module index, oid mod 97, 0, 0, 0): synthetic payload, so retrieval measures structure and storage layout, not Lean term size. Edge class: type dependency 1, value-only dependency 2. These records carry no Lean source; no Lean verification claim is made about this workload.

## Stores
Full graph (N = 567,030) in 1 partition (PSIZE 1,000,000) and in 100 partitions (PSIZE 5,671), same builder, SQLite schema of the frozen store. CSR indexes (per-partition and global) built from them with `build_fan_csr.py`.

## Targets and checks
Closures of a seeded random sample of 4,000 declarations are computed in memory (oracle). Per closure-size bin (decades 10, 100, 1000 with factor-2 windows as before, plus 3000 if at least 16 targets exist) 16 targets are drawn with seed 11. Every retrieval must equal the oracle closure, and every retrieved record must equal the record the builder wrote (compared field by field); any mismatch invalidates the configuration.

## Configurations and method
base, C2m, C2g at P1 and P100, interleaved per target, cold method and repeats exactly as fanout_idx_bench.py (cache eviction of store and index files, one warm-up pass, 3 timed repeats).

## Decision rules (fixed now)
1. Fan-out confirmed on real structure if baseline P100/P1 per-node ratio is at least 1.3 in the bins with closures of 100 nodes or more.
2. Index partition-independence confirmed if C2m and C2g P100/P1 wall ratio is at most 1.2 in every bin.
3. Otherwise the corresponding finding is reported as workload-dependent. The registered engineering criteria of PREREG-FANOUT.md section 2 apply to size and build-time fields as measured at this scale; absolute latency criteria are stated for 100M and are not claimed from this 567k run.

## Amendment 1 (written after the edge-order check and before any store build or timing)
The registered abort condition fired on the raw dump: 541,056 edges point to an equal or higher index, because constant order inside a Mathlib module is not a dependency order. Oids are therefore assigned by `toposort_mathlib.py` (Kahn, smallest original index first among ready nodes). 92 declarations lie on dependency cycles (mutual groups); they are appended in original order and 55 edges from them to later-placed members are dropped, so the stored graph is a 55-edge subset of the dump. Corrected locality statistics (same graph, topological order, `../results/locality-mathlib-topo.json`): closure median 101, p95 1,671, p99 2,985; relative distance median 0.227 (the earlier 0.277 in `locality-mathlib.json` omitted the edges to higher indices); same-module 13.6 percent; top-1 percent share 41.4 percent. The `mathlike` fidelity target of 0.277 was therefore slightly mis-set; the generator was abandoned for other reasons (closures). The placement experiment (RESULT-PLACEMENT.md) used the raw environment order as `decl`; its conclusion (no ordering beats it by more than about 9 percent) is not re-derived here.
