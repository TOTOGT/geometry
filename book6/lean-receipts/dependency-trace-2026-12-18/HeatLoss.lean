import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.BigOperators.Group.Finset

namespace HeatLoss

theorem completion (A B s x n : ℝ) :
    (A+B*s^2)*(A*x^2+B*n^2) - (A*x-B*s*n)^2 = A*B*(s*x+n)^2 := by ring

theorem coordinate (A B s x n : ℝ) (ha : 0 ≤ A) (hb : 0 ≤ B)
    (hd : 1 ≤ A+B*s^2) :
    (x - B*s*(s*x+n)/(A+B*s^2))^2 ≤ A*x^2+B*n^2 := by
  have hp : 0 < A+B*s^2 := by linarith
  have hq := add_nonneg (mul_nonneg ha (sq_nonneg x)) (mul_nonneg hb (sq_nonneg n))
  have h := mul_nonneg (mul_nonneg ha hb) (sq_nonneg (s*x+n))
  rw [← completion] at h
  have hh := mul_nonneg (sub_nonneg.mpr hd) (mul_nonneg hp.le hq)
  field_simp
  nlinarith only [h, hh]

theorem pair (x y : ℝ) :
    (x-y)^2 + (-x-y)^2 = 2*x^2 + 2*y^2 := by ring

theorem obstruction {m : ℕ} (x y : Fin m → ℝ) :
    (∑ i, x i ^ 2) ≤ max (∑ i, (x i-y i)^2) (∑ i, (-x i-y i)^2) := by
  have h : 2 * (∑ i, x i ^ 2) ≤ (∑ i, (x i-y i)^2) + (∑ i, (-x i-y i)^2) := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro i _
    rw [pair]
    linarith [sq_nonneg (y i)]
  exact le_max_iff.mpr (by by_contra! hn; linarith)

theorem aggregate {m : ℕ} (A s x n : Fin m → ℝ) (B α β : ℝ)
    (ha : ∀ i, 0 ≤ A i) (hb : 0 ≤ B) (hd : ∀ i, 1 ≤ A i+B*(s i)^2)
    (hx : (∑ i, A i*(x i)^2) ≤ α) (hn : (∑ i, B*(n i)^2) ≤ β) :
    (∑ i, (x i - B*s i*(s i*x i+n i)/(A i+B*(s i)^2))^2) ≤ α+β := by
  refine le_trans ?_ (add_le_add hx hn)
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun i _ => coordinate _ _ _ _ _ (ha i) hb (hd i)

end HeatLoss
#print axioms HeatLoss.completion
#print axioms HeatLoss.coordinate
#print axioms HeatLoss.pair
#print axioms HeatLoss.obstruction
#print axioms HeatLoss.aggregate
