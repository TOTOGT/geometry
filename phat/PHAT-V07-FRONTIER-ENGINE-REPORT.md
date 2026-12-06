# PHAT v0.7 — the mathematical frontier engine: architecture, prototype, pilot
G6 LLC · Pablo Nogueira Grossi · 2026-12-06 · sluhcdf@gmail.com + Sonnet 5.5
Status of this document: research report. Preserves v0.4b–v0.6 and the frozen manifesto v2 unchanged. No paid compute, no Euler CI, no published Opus sources touched. Nothing here is a claim of mathematical novelty: no literature check was done.

## 0. Bottom line
- Phase 1 (infrastructure) succeeded: the repaired counterexample search agrees with an independent Python oracle on 14/14 test statements (8 deliberately false, 5 true controls, 1 ill-formed).
- Phase 2 (engine) works as a prototype: conjectures carry provenance, dependencies, hypotheses, proof attempts, counterexample searches and novelty ("unverified"); UNRESOLVED_BY_SYSTEM is a separate field from Silo II membership; verified results enter Silo I only through the kernel with standard axioms.
- Phase 3 (composition): one typed schema, DivChar(q), generated and kernel-proved four new divisibility theorems (q = 7, 9, 11, 13) in the prototype run, flagged q = 4 as false with witnesses, and detected q = 3, 5, 15 as already established. It produced instances, not a new abstraction, and in the pilot it produced nothing that the ordinary-Lean arm did not also reach.
- Phase 4 (pilot): three cycles, two arms. **No advantage for PHAT was measured.** Verified theorems 13 (A) vs 13 (+1 ladder-closed) (B); tokens within 1%; context bytes read 20.0k (A) vs 15.9k (B); kernel-level reuse of theorems from earlier cycles: zero in both arms. The ordinary-Lean arm independently produced the more general reusable lemma (`s_period_dvd`). The Silo II and redundancy machinery was barely exercised in the pilot.
- Three infrastructure defects were found and are reported in section 6, one of which cost a complete rerun of cycle 1.
- Not tested: scale, asymptotics, novelty, any claim that accumulation lowers total reasoning cost.

## 1. Architecture (what v0.7 adds)
Record per conjecture (arm B, `registry.json`): `id`, `statement`, `vars`, `schema`, `provenance {cycle, origin, parents, method}`, `hypotheses`, `dependencies` (established names used by the proof), `proof_attempts[]`, `counterexample_search[] {cycle, status, witnesses, bounds}`, `novelty = "unverified"` (never anything else), `silo ∈ {II, I, refuted, redundant, rejected}`, `attempt_status ∈ {untried, proved, UNRESOLVED_BY_SYSTEM, n/a, not_well_formed}`, `lean_name`, `equivalent_to`, `probe_hash` (elaborated-type hash).
Research cycle (as specified): read vocabulary → schemas identify compatible structures → generate candidates → de-duplicate (elaborated-type hash against Silo I and II) → counterexample search → automation ladder (`omega | simp_all [established] | grind`) → kernel proof attempt (cap 6 per name) → register in Silo I → keep survivors in Silo II → next cycle reads the expanded vocabulary.
Semantics preserved from the manifesto: III→II by discovery, II→I only by kernel verification with propext/Classical.choice/Quot.sound; failure of search or budget gives `UNRESOLVED_BY_SYSTEM`, never "unknown to mathematics"; no counterexample in range is reported as "not evidence of truth".
Both arms share the same checker, caps, forbidden-token list and refuter. Arm A (ordinary persistent Lean) sees `lib`, `refute`, `prove`, `note`. Arm B sees `index`, `show`, `frontier`, `conj add`, `schema divchar`, `refute`, `prove`, `note`. The interface differences are the independent variable.

### 1.1 Proposed extension (not implemented, manifesto untouched): pre-formal stages
Prompted by the discussion of intuition → recognition → formalization → verification. Add a `formalization_stage` field to Silo II/III records with values `intuition`, `recognized` (an informal argument or structural picture is recorded as text), `formalized` (stated in Lean, not yet proved), `verified` (Silo I). Rules: only `verified` ever confers Silo I; an `intuition` or `recognized` record carries the same `novelty: unverified` and may never be cited as an established dependency; moving `recognized`→`formalized` requires a Lean statement that elaborates, and the interesting research object is the attempt log of that step. This gives conceptual structures awaiting formalization a defined place without confusing them with established knowledge. It is a design proposal for v0.8, untested. It makes no claim about any open problem, including P versus NP: a recorded recognition of an argument is not evidence that the argument is valid.

## 2. Phase 1 — repaired counterexample search
Defect: the v0.6 `refute` evaluated the naive exponential `s` and timed out, so no counterexample search ran in v0.6. v0.7 evaluates linear-time shadow definitions (`sfAux`/`sf`, `JfAux`/`Jf`) by substituting identifiers, over n < 120 (and < 40 for additional variables). The shadow definitions are used only to search; truth is never decided by them.
Test (`refute_tests.json`, `test_refute.py`), compared with a Python oracle over the same ranges, including the exact counterexample lists and counts: 14/14 agree.
| kind | statements |
|---|---|
| false, known witnesses | `s n % 2 = 1` (0,2,4…); `gcd(s n, s(n+1)) = 1` (3); `5∣s n ↔ n%4=0` (3); `s(n+1)=2·s n+1` (1); shift law without evenness (1,1); `4∣s n ↔ n%2=0` (2); `J n = s n` (2); a false Cassini variant (1) |
| true controls | task11, task19, task09, odd-n companion identity, J closed form |
| ill-formed | `s n ∣∣ n` → NOT_WELL_FORMED |
Limits: a clean search over a finite range is reported as `NO_COUNTEREXAMPLE_IN_RANGE` and nothing more; a Finset-sum statement timed out for an agent (the shadow evaluator only covers `s` and `J`).

## 3. Phase 3 — structural composition (prototype)
Typed schema DivChar(q): the oracle proposes the minimal-period residue characterization; the Lean refuter checks it; a template proof composes the shift law (task09), the closed form (task03) and strong induction. Prototype results (`proto_B/`):
| q | outcome |
|---|---|
| 3, 5, 15 | REDUNDANT: elaborate to the same type as task11, task19, task20 |
| 4 | REFUTED (2, 4, 6, 8, 10): controlled negative (non-zero preperiod makes pure periodicity false) |
| 7, 9, 11, 13 | kernel-proved by the template, standard axioms |
Honest reading: this is parameter instantiation of a proof template, i.e. closer to a lemma schema than to "symbols for whole structures". A second domain was supplied in cycle 3 (the Jacobsthal-type J), with only the definition provided; equivalences count only if kernel-proved. No equivalence was asserted from numerical similarity.

## 4. Phase 4 — pilot
Design: 3 cycles × 2 arms, one fresh agent per (arm, cycle), same model, same budget statement (≤ 40 tool calls, ≤ 6 proof attempts per name), persistent workspace across cycles, cycle 3 adds J. Cycle 1 was run twice because of defect 1; the first run is preserved (`run0/`) and excluded from the numbers below.
Metrics are recomputed from the event logs plus a compile-and-audit of each final library (`analyze.py`, `audit.py`; all theorems standard-axiom only in both arms, rc 0, no duplicate elaborated types). Agent self-reports are not used for counts.
| metric | A (ordinary Lean) | B (PHAT) |
|---|---|---|
| distinct well-formed statements checked or proved (logged) | 21 (6/11/4) | 24 (10/6/8) |
| distinct statements refuted with witness (logged) | 7 | 10 |
| kernel-verified new theorems | 13 (3/7/3) | 13 (4/2/7) + 1 closed by the automation ladder |
| failed proof attempts | 4 | 6 |
| new definitions | 0 | 0 |
| theorem proofs that call a prior cycle's theorem (kernel level) | 0 | 0 |
| proofs reusing the 12 base results | 11 | 7 |
| duplicates of an existing result registered | 0 | 0 (the duplicate detector fired 3 times on one statement the agent resubmitted) |
| open conjectures retained at end of cycle 3 | notebook items only (J divisibility, periodicity, addition law) | 0 |
| UNRESOLVED_BY_SYSTEM | 0 | 0 |
| subagent tokens (3 cycles) | 234,672 | 237,146 (+1.1%) |
| harness-counted tool calls | 29 | 43 |
| context bytes read via the tools | 20,006 | 15,940 |
| kernel seconds | 390 | 348 |
Fixed ≈ 65k tokens of subagent context per cycle dominate the token totals, so only differences are meaningful, and they are within noise. Context reduction (B −20% bytes read) must not be confused with total reasoning cost (no reduction; B used more tool calls). The 12-task v0.6 context measurement is not extrapolated; no asymptotic claim is made.
Cross-cycle enablement: at the level of the agents' notebooks and next-step lists, yes in both arms (A's cycle-2 targets 11 and 13 came from its cycle-1 notebook; the cycle-2 `s_dvd_even_mul` restriction came from the refuted all-m version in cycle 1). At the level of kernel dependencies, no theorem used another cycle's theorem; in cycle 3 the new results depend on each other and on task03 only. So the evidence for "discoveries enable questions" is textual, not structural.
Cross-domain: both arms independently found and kernel-proved a bridge `s n + (n+1)%2 = J(n+1)` and the J closed form `3·J n + 1 = 2^n + 2·(n%2)`. These are routine consequences of the closed form; likely classical, **not checked against the literature**.
What each arm did differently: A generalized the per-modulus pattern to a single lemma `s_period_dvd` and proved `s m ∣ s(m·n)` for even m after refuting the all-m version; B used the provided schema for q=7, 9 and spent a cycle on a refuted odd-Cassini variant and a form of the odd companion identity that A proved directly in cycle 1. B's automation ladder closed one routine statement; its refuted-conjecture ledger recorded 10 refutations with witnesses.
Controlled negative cases used the infrastructure tests (section 2) and the q=4 schema case, not weakened arms.

## 5. What the pilot does and does not show
Supported: the engine records the research cycle faithfully; the repaired refuter is correct on tested cases; the recurrence domain is saturated for a capable agent in a few tool calls (both arms reach about 13 verified theorems), so the benchmark cannot discriminate the arms. Not supported: any PHAT performance advantage; benefit of Silo II isolation (it was empty at the end for B, and A's open items lived in notes); benefit of the redundancy detector in the pilot (it fired on resubmissions only); that composition through schemas yields new questions.
Likely explanations, unverified: the base library is small enough to read in full (6–10 kB), so retrieval and vocabulary have little to do; two cycles of three were within one domain.

## 6. Infrastructure defects found (all preserved in the package)
1. `refute` crashed with `KeyError: 'raw'` for every call in the first cycle-1 run (my bug in message construction), disabling arm A's counterexample search. Fixed; both arms' cycle 1 rerun from clean state; first run kept in `run0/` and not used in the metrics.
2. Parallel `conj add` calls raced on the registry file (load-modify-save), so some arm-B cycle-2 conjecture records were lost or overwritten (C012/C013 are ambiguous). Fixed with a per-workspace file lock before cycle 3. Verified theorems were unaffected (they are in `Lib.lean`); counts above come from the append-only event logs.
3. Arm A's registry was never seeded, so base lemmas were logged as new on its first success and its recorded `used_prior_established` for the first proof was incomplete. The audit recomputes reuse and dependencies by compiling each final library.
4. Agent Bash timeouts on batched refute calls lost some results in both arms (A cycle 3 notes five statements left unchecked); a Finset-sum conjecture could not be searched. Agent self-reported call counts differ from the harness counts.
These defects mean the pilot is small and noisy; they are reasons for caution, and none was concealed or "fixed" retroactively in the numbers.

## 7. Next steps (not started)
Add a prior-literature check to the novelty field; extend the shadow evaluator (sums, products); run schemas on a domain whose base library is too large to read in full; keep the larger recurrence benchmark deferred as instructed.

PHAT's purpose is not merely to answer mathematical questions. It is to organize the continuous transition from undiscovered questions to established mathematical knowledge.
