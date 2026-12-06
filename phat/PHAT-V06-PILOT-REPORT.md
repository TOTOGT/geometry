# PHAT v0.6 — cumulative mathematical knowledge pilot
Status: pilot complete (12 of 20 designed tasks + discovery phase). Result: no measurable cumulative economy for PHAT versus ordinary persistent Lean at this scale; the main measurable difference is context bytes loaded (3.4x less for PHAT), which is too small to move total tokens. All earlier negative results and the adopted manifesto preserved; manifesto v2 frozen separately. Euler CI and published Opus sources untouched; no paid compute.
Question: does mathematical intelligence become more economical as verified knowledge accumulates?

## Design (frozen before the pilot; no architectural changes during it)
- Domain: new recurrence s0=0, s1=1, s(n+2)=s(n+1)+2s(n)+1 (values 0,1,2,5,10,21,42,85...). Statements and proofs were authored by me, not taken from Mathlib; reference proofs for all 20 tasks kernel-checked on Lean 4.32 + Mathlib 81a5d257 with standard axioms only (the infrastructure and reference proofs have not been audited by anyone else). The values coincide with a known integer sequence (not checked in any database), so prior literature on its properties may exist.
- 20 connected tasks, dependency depth 0-5 (ground-truth dependencies recorded from Lean used-constants of the reference proofs). Pilot ran 12: task03, 04, 06, 07, 09, 10, 11, 12, 15, 18, 19, 20 (max depth 5: task20 uses task11 and task19, which use task10 and task18, which use task09). Reserved unrun: task01, 02, 05, 08, 13, 14, 16, 17.
- Arm A (ordinary Lean): persistent Lib.lean (every verified result with proof), persistent notes, may add and reuse auxiliary lemmas/definitions, `lib` prints the whole library or grep lines.
- Arm B (PHAT): same persistent knowledge and same Lean library on disk, interface differs: typed vocabulary index (id, name, kind, status, dependencies, statement; proofs omitted), `show` to expand a proof, `frontier` epistemic map (Silo I count, Silo II unresolved queue, Silo III discovery log). Compression is at context level only; Lean names are used directly.
- Equal conditions: same model (this session's), same checker, same 6-check cap per task, same note tool, no memory reset in either arm. One fresh agent per (arm, task) with the persistent workspace as memory; tasks sequential; arms ran concurrently on the same 2 cores.
- Silos operationalised: Silo I = registry entries kernel-verified (I-a); Silo II = unresolved queue with `UNRESOLVED_BY_SYSTEM` (set only after a failed budget, never "open in mathematics"); Silo III = discovery log (conjectures with status proved / refuted / no counterexample found). Not exercised for Silo II (see below).

## Results (from tool logs; token counts are subagent totals including fixed context)
| metric (12 tasks) | A ordinary Lean | B PHAT |
|---|---|---|
| tasks verified (kernel, standard axioms) | 12/12 | 12/12 |
| total tokens | 821,171 | 819,208 (-0.24%) |
| tokens incl. discovery run | 895,783 | 897,240 |
| kernel checks (attempts) | 13 | 16 |
| kernel verification time | 257 s | 313 s |
| agent wall time | 349 s | 423 s |
| bytes of context loaded via lib/index/frontier | 26,661 | 7,819 |
| ground-truth dependencies actually used | 10/12 | 9/12 |
| tasks reusing at least one earlier result | 11/12 | 11/12 |
| repeated derivations (duplicate statements) | 0 | 0 |
| new auxiliary lemmas/definitions | 0 | 0 |
| vocabulary at end (12 tasks + 4 discoveries) | 16 | 16 |
- Cumulative context loaded grows about quadratically for A (library re-read every task: 226 B at task03 to 22.7 KB at task20 cumulative) and about linearly for B (index 0.9 KB). Library size at end: 5.9 KB (A, with proofs) vs 0.9 KB index (B).
- Paired per-task tokens: B cheaper in 9 of 12 tasks (mean 164 tokens per task, 0.24%; sign test p about 0.15). The ~65k fixed context per agent dominates, so the loaded-bytes difference (~19 KB, about 5k tokens over 12 tasks) is barely visible. B needed more attempts (task09: 2 vs 1; task18: 3 vs 1) and more wall time; not shown to be significant and confounded by concurrent CPU use.
- Marginal cost: tokens per task rose slightly with depth in A (67.5k to 69.3k) and were flat in B (68.2k to 68.0k), confounded by task difficulty. No cumulative reduction in reasoning cost is demonstrated for either arm. Marginal-cost metric stays conceptual.
- Both arms solved everything within budget; Silo II isolation (unresolved obligations) was never exercised because no task failed. UNRESOLVED_BY_SYSTEM was not triggered.
- Infrastructure cost (mine, not charged to either arm): 189 lines of tooling, 20 reference proofs (elapsed time not measured). PHAT-specific maintenance (registry, index, frontier) was automatic and small; its value here is context size, not tokens.

## Discovery phase (one agent per arm, 4 proposals each; all kernel-verified, none refuted)
Independently generated, preserved in the logs:
- A: (1) odd-index companion of task12: n odd => s n * s(n+2) = s(n+1)^2 + s n; (2) 7 | s n <-> n%6 in {0,5}; (3) 105 | s n <-> n%12 in {0,11}; (4) 9 | s n <-> n%18 in {0,17}.
- B: (1) same odd-index companion; (2) 105 | s n <-> n%12 in {0,11}; (3) s m | s(m*j) for even m; (4) 7 | s n <-> n%6 in {0,5}.
- Overlap is high: both arms proposed the odd-index companion, which is exactly my reserved task16 statement, and the 7- and 105-divisibility results. Independent confirmation of numerical truth (n < 400, Python) for the divisibility and companion statements.
- Classification (my judgement): all are routine deductions from the closed form (task03) and periodicity (task09); the 9-divisibility (A) and the chain divisibility s m | s(m*j) (B) are the most structurally new, new to this system only. No new mathematics is claimed; novelty against the literature was not checked.
- Silo III question (do arms expose questions they were not told to investigate?): both produced questions from the vocabulary (new moduli, a divisibility chain) beyond the 12 tasks. Not a differentiator between arms.
- Tool flaw (affects both arms equally): my `refute` helper used naive exponential recursion and timed out for B (reported) and was effectively unusable, so no counterexample search ran and no refuted conjectures exist. Failed conjectures/counterexamples therefore were not tested.

## Limits and honest reading
12 tasks, one run per cell, one model: no power to detect small effects. The tasks are individually easy (most solved in 1 check). The advantage that matters for the hypothesis (growing libraries where re-reading proofs costs real context) needs a much longer sequence or much larger libraries. A's agents could have grepped instead of printing the library; the measured byte difference partly reflects how the agents used the tool. Self-reported "reused" lists were replaced by logged used-constants. Memory controls: statements are new, but the model may know similar elementary facts. Reference proofs and tooling are unaudited by third parties. Agent compliance with workspace rules is honor-system plus logs.
Not done: the 8 reserved tasks (including the depth tests task16/17), a larger library, forced failure cases to exercise Silo II, a working counterexample search, repeated runs for variance.

## Answer to the central question (pilot)
Not demonstrated. Context loaded per task is lower under PHAT and grows more slowly, a real but small effect at 12 tasks; total tokens, kernel cost and wall time show no PHAT advantage; the cumulative-economy hypothesis remains open and testable at larger scale.
Files: tools/, ws_A and ws_B (events.jsonl, registry.json, Lib.lean, attempts), reference proofs ref.lean (keep away from agents on reruns), tasks.
