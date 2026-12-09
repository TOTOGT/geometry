# PHAT v0.4 — generative compression study (n-bonacci family)

v0.3 is preserved unchanged as a **negative result**: PHAT+xz 164,624–168,868 B vs Lean+xz 162,624 B on the archival Euler package. v0.4 does not optimize that representation. It asks whether a family of Lean declarations can be generated from a smaller seed.

Scope: ONE family (AXLE `NbonacciLadder.lean`), Lean 4.32.0, core only (no Mathlib), xz -9e. Euler CI not touched. Second family (Dm3 NS/RH/Goldbach toys) was surveyed, **not** measured here.

## Result in one paragraph
Ordinary parameterized Lean already wins, and so does a 450-byte Lean metaprogram. PHAT generation matches them only if its interpreter is not counted; counted, it is larger. A single PHAT symbol can denote the family, but only by being the parameterized Lean theorem `nacci_lt_two_pow (k)`, which Lean already provides. Every number below is from `gen_results.json`.

## 1–3. Family and construction (status: LOCAL-compiled, standard axioms)
AXLE hand-writes one instance (`trib3`: doubling seeds 1,2,4, 3-term recurrence, `_seed`, `_rec := rfl`, `_lt_two_pow` via the general `nbonacci_lt_two_pow`). The repeated construction is: seeds 2^i for i<K, K-term recurrence, three proof obligations. General form, proved in plain Lean: `nacci k`, `nacci_seed`, `nacci_rec`, and `nacci_lt_two_pow (k) : ∀ m, nacci k (m+k) < 2^(m+k)` — one theorem for all k. `#print axioms`: [propext, Quot.sound].

## 4–5. Deterministic generation and verification
PHAT rule (770 B) + interpreter (1,000 B Python) expands K=2..49 and equals an independently written reference generator **byte-for-byte for all 48 values of K**. Expanded packages compile with standard axioms for N=1,2,4,8,12,18 (K≤19). Verified by compile + `#print axioms nacciK_lt_two_pow`, not by eye.

Scaling limit found (a result, not a bug to hide): concrete instances stop compiling at K=16 (match cases; fixed by one extra impossible arm, included in all generators) and again at K=20 (`simp` fails in `_recS`; `simp only` + `omega` also fails). So **every expanded/generated strategy is capped at N=18**; the parameterized theorem has no cap (checked to N=48 and holds for every k by proof).

## 6–7. Comparison and complete costs (xz -9e bytes, all include the shared 2,184 B AXLE base theory)
| N | S0 expanded Lean | S1 param. Lean | S2 Lean macro | S3 Lean metaprogram | S4 PHAT rule only | S4 rule + interpreter |
|---|---|---|---|---|---|---|
| 1 | 2,348 | 2,640 | 2,720 | 2,628 | 2,416 | 2,864 |
| 8 | 2,776 | 2,708 | 2,736 | 2,640 | 2,416 | 2,864 |
| 18 | 3,452 | 2,784 | 2,756 | 2,680 | 2,420 | 2,864 |
| 48 | (does not compile) 5,704 | 2,916 | 2,796 | 2,720 | (does not compile) | (does not compile) |

Component costs: rule 432 B xz, interpreter 572 B xz, general-family theory +1,490 B raw. S3's template is ~450 B and uses Lean itself as the interpreter. S4 "rule only" is smallest only by excluding its interpreter, which is not a fair accounting; Lean-side strategies lean on a Lean installation that any verification needs anyway. Under either accounting PHAT does not beat S3: rule-only ties it (a few hundred bytes), with-interpreter loses by ~230 B.

Crossover: expanded Lean is smallest below N≈5–8; generative/parameterized wins above it. Marginal cost per added instance (plot `gen_size_vs_N.png`): S0 ≈ 64 B; S1 ≈ 4–8 B; S2/S3 ≈ 1–2 B; S4 ≈ 0 B (parameter text only).

## 8. Byte-exact vs mathematically equivalent
- Generated K=3 vs AXLE's hand-written `trib3`: **not byte-exact** (generated adds `_seed_eq` and `_recS`, proves `<` through the same general theorem).
- **Mathematically equivalent, proved in Lean**: `trib3_eq_nacci3 : ∀ n, trib3 n = nacci 3 n`, axioms [propext, Quot.sound]. Also `nacciK_eq_general` for generated instances (compiled for K=2,3; not swept across all K).
- PHAT expansion vs reference generator: byte-exact. Generated-from-seed vs original AXLE file: equivalent, not exact. Reconstruction of the original file from the seed was NOT achieved.

## 10. Can one PHAT symbol be a whole family?
Yes, typed `nacci@k` with hypotheses (seed ≤ 2^i, recurrence) and law `nacci_lt_two_pow`. But checking it means proving the statement for all k — exactly the S1 Lean theorem. The symbol adds no content beyond Lean's binder `(k : Nat)`; PHAT's value would be provenance/status tracking, not size.

## Honest conclusion
Hypothesis "PHAT outperforms existing Lean abstractions": **not supported** on this family. The real gain is mathematical abstraction (replace K instances by one general theorem), available in plain Lean. Generative PHAT is worth continuing only if families exist where Lean cannot express the abstraction (needs the Dm3 toy-pillar family: shared structure across NS/RH/Goldbach), which is untested.

## Not verified
Second family; Mathlib-based variants; non-xz compressors; Lean 4.35 behavior; whether parameterized Lean scales for k beyond 48 in compile time (theorem is proved for all k, so size cost is zero); rule robustness to other templates; the AXLE wrapper `tribonacci_lt_two_pow` was omitted from my base, so AXLE's own `trib3_lt_two_pow` was not re-compiled in the equivalence file.
