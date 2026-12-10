# Result: `mathlike` generator fidelity attempts (no timing run; follows PREREG-REALISTIC.md)

2026-12-10. 1M-object graphs checked with `depstats.py` against the Mathlib targets before any retrieval test. v1 (`gen_mathlike_v1.py`, uniform plus preferential attachment) gave closure median 102,929 (target 94) and mean out-degree 7.5: failed, abandoned. v2 and v3 (`gen_mathlike.py`, foundational pool plus same-module plus preferential attachment) below. Parameters were adjusted only against these statistics, never against timings.

| version | mean out-degree (14.1) | closure p50 (94) | closure p95 (1,830) | rel. distance median (0.277) | same-module (0.136) | top-1% share (0.409) |
|---|---|---|---|---|---|---|
| v2 | 12.384 | 302 | 9398 | 0.303468 | 0.1367 | 0.2199 |
| v3 | 14.36 | 421 | 9347 | 0.258955 | 0.1333 | 0.2977 |

**Status: fidelity NOT passed.** Out-degree, relative distance and same-module share are close; closure size is 3 to 5 times too large at the median and 5 times at p95, and the top-1% concentration is too low (0.22 and 0.30 against 0.41). The generator therefore may not be used for timing yet, and no `mathlike` result exists. Cause identified: shared dependencies in Mathlib point at hubs whose own closures are small, whereas preferential attachment through a pool makes pool closures grow. Next change (to be recorded as v4 before use): hubs drawn from a shallow foundation layer with bounded closure, deeper layers drawing from the layers beneath. Mathlib remains available as a real graph for index and placement tests that need no generated records.

## Addendum: v4a and v4b (same day, same rule: tuned against statistics only)
| version | change | mean out-degree | closure p50 | closure p95 | rel. distance median | same-module | top-1% share |
|---|---|---|---|---|---|---|---|
| v4a | pool depends on uniformly drawn earlier pool members, pool degree 0.6 | 14.68 | 636 | 27,727 | 0.210 | 0.131 | 0.150 |
| v4b | preferential pool, pool fraction 0.4%, pool degree 0.6 | 14.36 | 2,110 | 22,699 | 0.230 | 0.134 | 0.117 |

Both are worse than v2 and v3 on closure size and concentration. Five generator versions have failed the fidelity check; the mixture-of-mechanisms family does not reproduce Mathlib's shallow, hub-dominated closures, and no further tuning of this family is planned. Consequence: the realistic workload will instead be the **real Mathlib dependency graph** (a declaration-order prefix is dependency-closed, so any prefix is a valid corpus), with synthetic object records attached. This needs a new registration (graph source, prefix sizes up to 567,030, record format, same cold method and exactness checks) before any timing; it reaches 567k objects, not 1M or 10M, so it tests fan-out and index behaviour at real structure and smaller scale. Not yet registered or built.
