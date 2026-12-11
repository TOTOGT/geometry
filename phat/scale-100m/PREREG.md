# PHAT scale series: preregistration

Branch `phat-scale-100m`. Written 9 December 2026, before any run other than the S0 baseline of the unchanged v0.2 implementation. Hypotheses, gates and definitions below are fixed here; results that disagree with them are reported as they are.

## 1. Question and premise

Can PHAT organize, preserve, reconstruct, retrieve, verify and reuse mathematical knowledge at 100 million objects, and does the cost of the next result fall because earlier results are already known?

The Alpoge scenario is a workload premise only: a sustained, scalable acceleration of mathematical output. No mathematical claim of that work is assumed. Everything generated here is synthetic. No object in this series is a genuine mathematical corpus, and none is counted as a discovery.

## 2. Frozen, not touched

PHAT v0.1, v0.2, all earlier benchmarks and negative results, the Phase D audit materials, the website, Euler, Schubert. This series imports the v0.2 interpreter read-only and lives in `phat/scale-100m/`.

## 3. Architectural limitations found in v0.2, now research objectives

- **O1. No object-level dependencies.** An object depends on symbols only. Families C, D and G (deep chains, wide shared prerequisites, incremental discovery) cannot be expressed. Objective: an experimental dependency model (section 4).
- **O2. In-memory, single-pass loader.** Whole corpus parsed and held in memory; one process; no incremental reload. Measured at S0 (about 2 KB per object for load; more for Lean emission). Objective: out-of-core operation inside 7 GB (target peak RSS at most 3.5 GB).
- **O3. Quadratic symbol registration.** `Registry.add_symbol` scans all symbols for SLU-phrase uniqueness. Measured: 4 times cost per doubling. Objective: indexed registration.

The unchanged loader is not optimized to hide these. The baseline stays as measured; the new architecture is separate code.

## 4. Dependency model (experimental)

Node kinds: `def`, `lemma`, `theorem`. Edge classes, kept apart:

- **logical**: the statement of X mentions Y.
- **proof**: the proof of X uses Y.
- **representational**: X is produced by a template or shared dictionary entry that Y also uses (PHAT families); not a mathematical dependency.

Each edge carries `origin`: `declared` (author or generator states it) or `extracted` (read from a Lean-verified proof term). A declared edge is never treated as verified. Extraction (Lean `Expr.getUsedConstants` over elaborated proofs) is done only on stated samples, and declared against extracted edges are compared and the disagreements reported.

Operations: transitive resolution (ancestors, descendants), cycle detection on insert, invalidation (changing X marks descendants stale), minimal reverification set, and verified-cache lookup.

## 5. Out-of-core design

SQLite (stdlib, WAL mode) for identity index, statement-hash index, node table and edge tables; corpus in shards of 10,000 objects (the size at which Lean timings exist from v0.2); streaming generation; bounded in-memory cache; checkpoint file per stage so an interrupted run resumes. Mathematical identity (stable id) is distinct from the textual hash of an artifact and from unproved semantic equivalence; the index keeps them in separate columns.

## 6. Fairness

Every architecture uses the same SQLite graph and index code. Compared architectures differ only in how the per-object payload is stored and rebuilt:

- **A** explicit Lean (one theorem per object).
- **B** optimized Lean (one `elab` metaprogram per repeated shape).
- **L** optimized Lean-native: B plus one module per shard, shared definition modules, and `lake` incremental builds, which is how large Lean developments are actually organized.
- **C, D** manual and automatic PHAT families.

Advantages are attributed to PHAT only for what remains after the shared infrastructure is equal. Totals count decoder, prelude, dictionaries, indexes, metadata and manifests.

## 7. Workload families

| | family | status |
|---|---|---|
| A | repetitive parameterized objects (squares, as v0.2) | run |
| B | heterogeneous definitions, lemmas, theorems | run (synthetic generator, small Lean-verified sample) |
| C | deep dependency chains | run |
| D | wide graphs, shared prerequisites | run |
| E | independent developments, overlapping names | run |
| F | equivalent statements, different representations | run (syntactic-canonical only; no semantic equivalence claimed) |
| G | incremental discovery across generations | run (simulation, section 9) |
| H | cross-domain structure from AXLE, Euler, Mathlib | **not run**: needs extraction from those corpora, a separate effort |

Counts reported separately: distinct statements, proof objects, definitions, edges by class and origin, generated instances. A repeated reference is not a new object.

## 8. Hypotheses (all may fail)

- **H1** Identity and reconstruction fidelity hold as size grows. Fails if any whole-corpus reconstruction at a stage is not byte-identical, or any injected fault is undetected.
- **H2** Infrastructure-inclusive storage of PHAT scales favorably against optimized Lean (B and L), same shared index. Fails if PHAT total is larger than the best Lean total at the stage.
- **H3** PHAT lowers the cost of retrieving relevant knowledge. Measured as random object retrieval latency and dependency resolution at equal index. Fails if not lower than L.
- **H4** PHAT improves reuse across independent developments. Measured as fraction of cross-corpus duplicate objects detected by canonical statement versus by name. Fails if it detects no more than L's name-and-text index.
- **H5** PHAT raises verified discovery per unit of computation. **Not testable here**: it needs a solver (a model or search agent) attempting held-out problems under equal budgets. The section 9 simulation only accounts costs under stated assumptions and is not evidence for H5. H5 is reported as untested.

## 9. Cumulative (Alpoge) simulation

Generations g = 0..G. Generation 0 is a base library. Each later generation adds one major result that spawns a fixed number of supporting lemmas, a larger number of consequences, and research programmes reusing earlier objects. Parameters (fanouts, reuse probability, foundational-change probability) are fixed here and seeds are recorded:

lemmas per major theorem 300; consequences per major theorem 3,000; programmes per generation 5; each programme object depends on 3 to 8 earlier objects drawn with preferential attachment from all earlier generations (reuse); one foundational definition change every 3 generations.

Cost accounting per new object: dependency-search work (index rows touched), kernel verification time (measured per object on Lean samples, applied to counts), and rebuild work after a change (number invalidated, compared with a no-incremental baseline). This measures how reuse and incremental infrastructure reduce rebuild work in a graph the parameters create. It does not measure discovery.

## 10. Stage gates

| stage | objects | to proceed |
|---|---|---|
| S0 | 100k to 400k, unchanged v0.2 | measured, reproduces committed 100k sizes |
| S1 | 1,000,000 | S0 done; peak RSS at most 3.5 GB; disk at most 20 GB |
| S2 | 10,000,000 | S1 passes all correctness gates; projected wall time at most 4 h; disk at most 40 GB |
| S3 | 100,000,000 | S2 passes; projected wall time at most 8 h and disk at most 40 GB for the index; otherwise not run |

Correctness gates at every stage: whole-corpus reconstruction byte-identical for the layers claimed whole-corpus; all injected faults detected (section 11); sample-based results labelled sample-based with sample sizes; Lean kernel verification stated only for the shards actually elaborated. Not-run stages are reported as not run, with an estimate marked as an estimate.

## 11. Adversarial tests, every stage

Identity collision (same id, different statement); incorrect symbol resolution; corrupted encoded object; missing dependency; circular dependency; altered statement; invalid proof; incorrect reconstruction; inconsistent shared dictionary; stale cache; interrupted write; misleading SLU. Seeds and manifests are recorded; injection counts and detections are reported per stage.

## 12. Budget

Compute is the cloud sandbox (2 CPU, 7 GB RAM, about 60 GB free disk); no paid services; no GitHub Actions use; large generated artifacts stay outside Git. The repository gets generators, seeds, manifests and compact results.

## 13. Amendment 1 (2026-12-09, written after S0 and before any S1 to S3 result)

Everything above stands. This amendment records what changed, in order, so the sequence is auditable.

**Corrected S0 measurement.** The loader cost is about 2 KB per object (206 MB at 100,000; 400 MB at 200,000; 789 MB at 400,000; all decode-only, v0.2 unchanged), not the 9.5 KB first stated. The 946 MB figure in the v0.2 record included Lean emission. Encoding from the explicit form peaks higher (465 MB, 924 MB, 1,774 MB) because it loads the full explicit text first. Reconstruction was byte-identical at 100k, 200k and 400k. Symbol registration (unchanged `Registry.add_symbol`) grows about 4x per doubling: 2,000 symbols 0.12 s, 16,000 symbols 6.9 s.

**Principle recorded.** Mathematical knowledge need not exist in every representation at once. The canonical object is stored once; SLU, notation and Lean text are materialised on demand; only the dependency closure needed is fetched; emission streams; caches are keyed by version and dependency fingerprint; symbol registration is indexed.

**Ablation (added).** Five variants on the same deterministic corpus, each with byte-identical Lean output required (sha256 equal): v1 v0.2 as shipped; v2 indexed symbol registration alone; v3 streaming emission alone; v4 SQLite persistence alone (all three renderings stored); v5 combined (indexed registry, canonical-only SQLite rows, lazy materialisation, streaming emission). Plus `l`, an optimised Lean-native pipeline given the equivalent engineering (shard modules written by streaming, SQLite index, byte-offset retrieval, same dependency tables). Purpose: separate gains from ordinary software engineering from gains attributable to PHAT's representation. v0.2-registry variants are gated off when the symbol count exceeds 100,000 (projected, not measured, and labelled as such).

**Workloads added.** Symbol cardinality is a free parameter independent of object count: `reuse` (256 symbols whatever N), `sqrt` (about sqrt(N)), `new10` (N/10), `new1` (N/3). A `tower` mode adds programme nodes whose three proof dependencies are drawn uniformly from all earlier history, so closure size is controlled (about 3^level) and independent of N, and targets lie in every partition. Post-hoc adjustment, disclosed: at S1 the first tower (levels 1..9) produced no closures near 10,000 objects, so levels were extended to 1..12 before any S2 or S3 run and S1 was rebuilt. The generator seed is 1 throughout; the oracle is a pure function of (workload, seed, oid).

**Identity.** Three distinct notions are kept apart: the store-assigned object identifier (an address), the name (a corpus identifier whose uniqueness is enforced), and the content hash (an index key and integrity check, never identity). Mathematical equivalence is a fourth, separate thing: a declared, proof-carrying relation, never inferred here. A 12-bit hash truncation test is used to show equal hash does not imply equal object.

**Dependency retrieval question (added by Pablo).** Does the cost of fetching the closure needed for one theorem remain largely independent of the total corpus size? Measured at 1M, 10M and 100M for closures of about 10, 100, 1,000 and 10,000 objects, cold (page cache evicted, empty SQLite cache) and warm separately, with the closure set compared against the generator oracle and the reconstructed Lean text compared byte for byte. Success criterion fixed now: median cold latency at 100M within 3x of the median at 1M for the same closure-size bin. Failure is reported as measured.

**Reference graph.** Three independent references: (a) a pure generator oracle for the closure set; (b) a graph parsed back from rendered Lean text with regular expressions (it cannot see the proof dependency of a `by decide` proof, which is reported as a class difference, not hidden); (c) edges extracted by Lean itself from elaborated terms on a sample, plus mutation experiments in which Lean decides what actually breaks.

**Resume.** SIGKILL during ingest at random moments, then resume; final row counts, edge counts and per-shard digests must equal a clean build.

**Gate rule restated.** Proceed automatically when the previous stage passes correctness (fidelity, byte-identical reconstruction, reference graph agreement, adversarial detection except the preregistered known negative) and the resource limits hold. Stop only for a material failure, a specification change, or authorization.

**Known negative stated in advance.** A symbol dictionary that attaches a wrong SLU phrase to a symbol is internally consistent and will not be detected. The SLU dimension is audited for consistency, not truth.

## 14. Outcomes (appended 2026-12-10; sections 1 to 13 are not edited)

S3 was run and completed for new10 and reuse. The section 8 hypotheses, the cold-retrieval criterion (within 3x of 1M) and the sandbox interruptions are reported in `REPORT.md`. Changes of implementation during the series: the resumable per-partition verifier (`harness/verify_resumable.py`) replaced the single-stream verifier for the reuse store at S3 after repeated sandbox restarts; checks are identical, reconstruction digests are per partition.
