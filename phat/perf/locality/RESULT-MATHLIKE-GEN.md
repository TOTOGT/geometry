# Result: `mathlike` generator fidelity attempts (no timing run; follows PREREG-REALISTIC.md)

2026-12-10. 1M-object graphs checked with `depstats.py` against the Mathlib targets before any retrieval test. v1 (`gen_mathlike_v1.py`, uniform plus preferential attachment) gave closure median 102,929 (target 94) and mean out-degree 7.5: failed, abandoned. v2 and v3 (`gen_mathlike.py`, foundational pool plus same-module plus preferential attachment) below. Parameters were adjusted only against these statistics, never against timings.

| version | mean out-degree (14.1) | closure p50 (94) | closure p95 (1,830) | rel. distance median (0.277) | same-module (0.136) | top-1% share (0.409) |
|---|---|---|---|---|---|---|
| v2 | 12.384 | 302 | 9398 | 0.303468 | 0.1367 | 0.2199 |
| v3 | 14.36 | 421 | 9347 | 0.258955 | 0.1333 | 0.2977 |

**Status: fidelity NOT passed.** Out-degree, relative distance and same-module share are close; closure size is 3 to 5 times too large at the median and 5 times at p95, and the top-1% concentration is too low (0.22 and 0.30 against 0.41). The generator therefore may not be used for timing yet, and no `mathlike` result exists. Cause identified: shared dependencies in Mathlib point at hubs whose own closures are small, whereas preferential attachment through a pool makes pool closures grow. Next change (to be recorded as v4 before use): hubs drawn from a shallow foundation layer with bounded closure, deeper layers drawing from the layers beneath. Mathlib remains available as a real graph for index and placement tests that need no generated records.
