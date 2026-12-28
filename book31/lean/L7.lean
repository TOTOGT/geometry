/-
Book XXXI, Chapter IV: share conservation (Phase I statement L7).
STATUS: NEVER COMPILED. Written 2026-12-26 in a session with no Lean toolchain (toolchain host blocked,
none installed on the author's Mac). Nothing in this file is kernel-checked. Tactic names and lemma names
are from memory of current Mathlib and may need repair. Statements are the point; proofs are drafts.
These are models of allocation rules. They say nothing about what any statute provides.
Chapter: ../ch04-algebra-of-inheritance.html. Python replay: ../ch04-verify.py.
-/
import Mathlib

namespace Book31.L7

/-- L7a. Shares summing to 1 conserve the estate. -/
theorem l7a {ι : Type*} [Fintype ι] (E : ℚ) (f : ι → ℚ) (h : ∑ i, f i = 1) :
    ∑ i, E * f i = E := by
  rw [← Finset.mul_sum, h, mul_one]

/-- L7b, conservation. Proportional abatement `E * f i / T` conserves the estate whenever `T ≠ 0`. -/
theorem l7b_sum {ι : Type*} [Fintype ι] (E : ℚ) (f : ι → ℚ) (hT : ∑ i, f i ≠ 0) :
    ∑ i, E * f i / (∑ j, f j) = E := by
  rw [← Finset.sum_div, ← Finset.mul_sum]
  field_simp

/-- L7b, no recipient gains: if `T ≥ 1` then `E * f i / T ≤ E * f i`. -/
theorem l7b_le (E fi T : ℚ) (hE : 0 ≤ E) (hf : 0 ≤ fi) (hT : 1 ≤ T) :
    E * fi / T ≤ E * fi := by
  have h0 : 0 ≤ E * fi := mul_nonneg hE hf
  have hTp : 0 < T := by linarith
  rw [div_le_iff₀ hTp]
  nlinarith [mul_nonneg h0 (sub_nonneg.2 hT)]

/-- L7d, the strict quota-error lemma. A whole-cent allocation `a` that is either the floor of the exact
quota `q`, or the floor plus one with a strictly positive fractional part, is within strictly less than
one cent of `q`. This is the lemma behind the "strictly less than one cent" bound; it does not mention
how the allocator chooses which recipients get the extra cent. -/
theorem l7d_strict (q : ℚ) (a : ℤ)
    (h : a = ⌊q⌋ ∨ (a = ⌊q⌋ + 1 ∧ 0 < Int.fract q)) : |(a : ℚ) - q| < 1 := by
  have hf : q - (⌊q⌋ : ℚ) = Int.fract q := Int.self_sub_floor q
  have h0 : 0 ≤ Int.fract q := Int.fract_nonneg q
  have h1 : Int.fract q < 1 := Int.fract_lt_one q
  rcases h with h | ⟨h, hp⟩
  · subst h
    rw [abs_lt]; constructor <;> linarith
  · subst h
    push_cast
    rw [abs_lt]; constructor <;> linarith

/-- L7d, the conservation component. If the set `A` of recipients given an extra cent has exactly the
number of cents left over after flooring, the whole-cent allocation sums to `E`. -/
theorem l7d_sum {ι : Type*} [Fintype ι] [DecidableEq ι] (E : ℤ) (q : ι → ℚ)
    (A : Finset ι) (hA : (A.card : ℤ) = E - ∑ i, ⌊q i⌋) :
    ∑ i, (⌊q i⌋ + if i ∈ A then (1 : ℤ) else 0) = E := by
  have h1 : ∑ i, (if i ∈ A then (1 : ℤ) else 0) = (A.card : ℤ) := by
    simp
  rw [Finset.sum_add_distrib, h1]
  linarith

/- Specification only, not yet written:
   L7c: for T < 1, `E * T ≤ E`, strict iff `0 < E`, and the shortfall is `E * (1 - T)`.
   L7d, counting lemma: with `q i ≥ 0`, `∑ q i = E`, `k := E - ∑ ⌊q i⌋ = ∑ Int.fract (q i)`; `k` is a
        natural number, and if `m` is the number of `i` with `0 < Int.fract (q i)`, then `m = 0 → k = 0`
        and `0 < m → k < m`. Then the existence of `A` with `A.card = k` inside the positive-remainder
        set, which feeds `l7d_sum` and `l7d_strict`.
   L7d, the allocator itself (largest remainder with an index tie-break) and its determinism.
   L7d, negative result: E = 4, weights (3,5) gives (2,2); weights (5,3) gives (3,1). By `decide` once
        the allocator is defined.
   L7e: the tree split and its conservation by induction on tree height. -/

end Book31.L7
