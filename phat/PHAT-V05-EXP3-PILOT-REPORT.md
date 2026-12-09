# PHAT v0.5 Experiment 3 — pilot report (30 Mathlib targets; arms A / B / C)
Status: pilot complete. Result: NO measurable PHAT advantage; the benchmark is at ceiling and cannot discriminate B from C. v0.4/v0.4b/v0.5-pass-1 results preserved unchanged. Euler CI, published Opus sources untouched. No paid compute (cloud container + this session's subagents only).

## Epistemic rule applied (manifesto v2)
Silo I split: I-a kernel-verified (all library entries here), I-b established-not-retrieved, I-c literature-only. Search failure returns UNRESOLVED_BY_SYSTEM, never UNKNOWN_TO_MATHEMATICS. Every target is an existing Mathlib theorem, so nothing here is Silo II/III.

## Method (what was actually done)
- Environment: Lean 4.32.0, Mathlib 81a5d257. Elaborated declarations extracted with Lean meta code (ex1.lean): 60,111 theorems/defs from the 1,736 modules in the import closures of 45 candidate modules; binders, hypotheses (Prop binders), conclusion, head symbol, type constants, deprecated flag, type hash, module import graph. Extraction 3 min 9 s; index build and frontier generation about 2 s per 30 targets (vocabulary construction cost, one-off; maintenance cost not measured).
- Leakage control: each target is stated as a fresh theorem in an environment that imports ONLY its module's direct imports, so the target and everything after it is absent. Statement round-trip verified by Expr-hash equality (65/90 and 67/106 candidates round-tripped). Targets dropped if: an alias with identical type hash is visible; a true-proof dependency lives in a hidden (same-module) file; fewer than 1 or more than 12 resolved library dependencies; duplicate conclusion/hash within the split. Final 30 targets span Logic, Algebra.Order, Algebra.Group, Data.Set, Algebra.Ring, Order, Data.List.
- Selection bias (by design): every target has a retrievable library-dependency path. Candidate set came from 45 small modules; not a random sample of Mathlib.
- Mathlib source trees were removed from disk during agent runs (restored afterwards, file counts verified) so agents could not read target proofs; agents were told to use only the check/retrieval scripts. Agents could still read target.json, tool scripts and sibling workdirs; arm order was counterbalanced and finished workdirs were archived between waves. Compliance is honor-system plus workdir logs; not independently audited.
- Arm A (scripted): 16-tactic ladder (exact?, simp, aesop, grind, omega, tauto, rfl, ring, linarith, simp_all, norm_num, intros;X variants), each run in the reduced environment, kernel-checked without sorryAx.
- Arms B, C: same model (the session model, via subagents), same budgets: 6 kernel checks, 8 retrieval calls, same checker. B: lexical BM25 retrieval over names and types. C: B's retrieval plus typed options (--head, --uses) and a precomputed frontier.md (binders, hypotheses, conclusion obligation, typed candidates with obligations_introduced, UNRESOLVED_BY_SYSTEM when the conclusion head is a local variable). Vocabulary and frontier were built by me; C is one possible PHAT realization, not the only one.
- B and C were run only on the 16 targets A could not solve (the 14 A-solved targets are solved by existing automation; running agents there would not test navigation). Paired per target, order counterbalanced (seeded).

## Results (kernel-check logs, not agent self-reports)
| arm | verified | mean kernel checks | retrieval-tool calls | mean tokens/run (incl. ~65k fixed context) |
|---|---|---|---|---|
| A scripted automation (all 30) | 14/30 (grind 7, exact? 5, aesop 1, simp 1 first) | n/a | n/a | 62 s wall total, 0 tokens |
| B (16 A-unsolved) | 16/16 | 1.62 | 8 | 69,075 |
| C (16 A-unsolved) | 16/16 | 2.00 | 9 | 72,183 |
- Paired success: both 16, neither 0, discordant 0/0: no information on a difference. Exact 95% lower bound for 16/16 is 0.79.
- Paired checks needed: C−B mean +0.38; C fewer in 0, B fewer in 5, ties 11 (sign test p = 0.0625, against C).
- Paired tokens: C−B mean +3,108 (SD 1,410): reading the frontier costs more; no saving observed.
- Retrieval tool use: 4 of 16 B runs and 3 of 16 C runs used it at all. Library dependencies of the original proofs that the tool returned: B 2, C 1.
- Proofs naming at least one true-proof dependency: B 7/16, C 8/16.
- Incorrect semantic matches (agent self-reported, unverified): retrieved-but-not-applicable lemmas B about 15, C about 31. C surfaced more candidates that were not applicable.
- Repeated derivations: not measured reliably (heuristic not run). Agents re-proved 3 lookmap/Set.Pairwise/NoZeroDivisors cancellation facts by hand; whether equivalent library lemmas existed in the visible environment was not checked.
- Identical final proofs for B and C on several targets (t05, t06, t08, t15, t20, t23) and agents' notes that lemma names were "recalled from memory": evidence that the model already knows Mathlib; memorization is an uncontrolled confound common to both arms.

## Classification of what happened
Retrieval of existing mathematics and routine deduction only. No conjecture generation, no new mathematics. An unresolved obligation did not arise (all 16 solved), so the UNRESOLVED_BY_SYSTEM path was exercised only in frontier text for targets whose conclusion head is a variable.

## Conclusions
1. At this difficulty the benchmark is saturated: automation alone clears 47%, a model with 6 checks clears the rest regardless of retrieval support. It cannot show whether PHAT helps navigation.
2. In this pilot C cost slightly more (tokens, checks) with no accuracy benefit. Not shown to be significant; direction is against C.
3. The measured PHAT effect is therefore: none detected, small cost detected. Not evidence that a typed vocabulary cannot help; evidence that this vocabulary on these targets does not.
4. A discriminating Experiment 3 needs harder targets (A and plain B failing sometimes), a held-out set the model cannot recall (post-cutoff Mathlib or the Euler chain obligations), and a full-Mathlib pool. Not done here; compute and corpus decision needed.

## Not done / limits
Full-Mathlib pool; vocabulary maintenance cost; per-tactic timing in arm A; automated repeated-derivation and semantic-mismatch metrics; B/C on A-solved targets; any test of Lean-checked novel composition (Experiment 4); independent audit of agent file-access. Tokens include a fixed ~65k context per subagent, so only differences are meaningful.
Files: tools/ (extractor ex1/ex2, checker, retrievers, frontier generator), selected30.json, exp3_pilot_results.json, armA_results.jsonl, agent_logs/ (kernel-check and retrieval logs for all 32 B/C runs), secret_ground_truth/ (true names and dependencies; keep out of agent reach for reruns). pool.jsonl/pool.db are regenerable with ex1.lean + builddb.py (66 MB).
