import Mathlib
import Orthogenesis.Collatz.SpectralMirror.UnrollRecursion

/-!
# Class-level unrolled bound with period 6 (blind draft, never compiled)

Abstract.  `p` is a weight obeying `p x = p (d x) / 2 + r x / 2`.  A class map `κ : X → K`
intertwines `d` with a class dynamics `δ`, `δ^6 = id`, and `r x ≤ R (κ x)`.  Then

  `p x ≤ (Σ_{k<6} (1/2)^(k+1) R (δ^k (κ x))) / (1 - (1/2)^6)`.

No period of `d` itself is needed: unroll `6 m` steps, collapse the periodic block sum, and use `p ≤ 1` to kill the
tail `(1/2)^(6m) p(...)` as `m → ∞`.  This is the abstract skeleton of the paper's class-level operator `F_2`
(weights `(1/2)^k / (1 - 2^-6)`); the concrete instantiation to `Z/3^a`, with `R` built from the level `a`
bound, is NOT formalized here.
-/

namespace RamanujanJordan.ClassUnroll

theorem block_sum (g : ℕ → ℝ) (hg : ∀ k, g (k + 6) = (1 / 2 : ℝ) ^ 6 * g k) (m : ℕ) :
    ∑ k ∈ Finset.range (6 * m), g k
      = (∑ k ∈ Finset.range 6, g k) * (1 - ((1 / 2 : ℝ) ^ 6) ^ m) / (1 - (1 / 2 : ℝ) ^ 6) := by
  have hq : (1 - (1 / 2 : ℝ) ^ 6) ≠ 0 := by norm_num
  induction m with
  | zero => simp
  | succ m ih =>
    have e : 6 * (m + 1) = 6 + 6 * m := by ring
    rw [e, Finset.sum_range_add]
    have e2 : ∑ x ∈ Finset.range (6 * m), g (6 + x)
        = (1 / 2 : ℝ) ^ 6 * ∑ x ∈ Finset.range (6 * m), g x := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun x _ => ?_)
      rw [add_comm 6 x, hg x]
    rw [e2, ih]
    field_simp
    ring

theorem iter_class {X K : Type*} (d : X → X) (κ : X → K) (δ : K → K)
    (hκ : ∀ x, κ (d x) = δ (κ x)) : ∀ (k : ℕ) (x : X), κ (d^[k] x) = δ^[k] (κ x) := by
  intro k
  induction k with
  | zero => intro x; rfl
  | succ k ih =>
    intro x
    rw [Function.iterate_succ_apply, Function.iterate_succ_apply, ih (d x), hκ]

/-- GPT's shorter proof: unroll six steps once and maximize `p` over the class of `x`; doubling six times returns to
the same class, so the tail is at most `(1/2)^6` times the same maximum.  No limit argument and no bound `p ≤ 1`. -/
theorem class_unroll_bound {X K : Type*} [Fintype X] [DecidableEq X]
    (p r : X → ℝ) (d : X → X) (κ : X → K) (δ : K → K) (R : K → ℝ)
    (hrec : ∀ x, p x = p (d x) / 2 + r x / 2)
    (hκ : ∀ x, κ (d x) = δ (κ x))
    (hper : ∀ x, δ^[6] (κ x) = κ x)
    (hr : ∀ x, r x ≤ R (κ x)) (x : X) :
    p x ≤ (∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * R (δ^[k] (κ x)))
            / (1 - (1 / 2 : ℝ) ^ 6) := by
  classical
  have hq : (0 : ℝ) < 1 - (1 / 2 : ℝ) ^ 6 := by norm_num
  obtain ⟨y, hy, hmax⟩ := Finset.exists_max_image (Finset.univ.filter (fun z => κ z = κ x)) p
    ⟨x, by simp⟩
  have hyc : κ y = κ x := (Finset.mem_filter.mp hy).2
  have h1 := RamanujanJordan.UnrollRecursion.unroll_iter p r d hrec 6 y
  have hle : ∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * r (d^[k] y)
      ≤ ∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * R (δ^[k] (κ x)) := by
    refine Finset.sum_le_sum (fun k _ => ?_)
    refine mul_le_mul_of_nonneg_left ?_ (by positivity)
    have := hr (d^[k] y)
    rwa [iter_class d κ δ hκ k y, hyc] at this
  have hcls : κ (d^[6] y) = κ x := by
    rw [iter_class d κ δ hκ 6 y, hyc]
    exact hper x
  have htail : p (d^[6] y) ≤ p y :=
    hmax _ (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hcls⟩)
  have hpx : p x ≤ p y := hmax x (Finset.mem_filter.mpr ⟨Finset.mem_univ _, rfl⟩)
  rw [le_div_iff₀ hq]
  have h2 : (1 / 2 : ℝ) ^ 6 * p (d^[6] y) ≤ (1 / 2 : ℝ) ^ 6 * p y :=
    mul_le_mul_of_nonneg_left htail (by positivity)
  have h3 : p y * (1 - (1 / 2 : ℝ) ^ 6) ≤ ∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * R (δ^[k] (κ x)) := by
    nlinarith [h1, hle, h2]
  nlinarith [h3, hpx, hq]

end RamanujanJordan.ClassUnroll
