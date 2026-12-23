import Mathlib

/-!
# Finite-sum stationary mass obstruction
Generic ring algebra for the first-moment stationary equation.
The application to rational piLaw and the denominator theorem is separate.
-/
open scoped BigOperators

namespace ShortcutSelection

theorem stationary_mass_obstruction {R X : Type*} [CommRing R] [Fintype X]
    (w x : X → R) (h : R) (hh : 2 * h = 1)
    (hs : ∑ i, w i * (h * x i + h * (3 * x i + 1)) =
      2 * ∑ i, w i * x i) :
    ∑ i, w i = 0 := by
  classical
  have hrow (i : X) :
      w i * (h * x i + h * (3 * x i + 1)) =
        2 * (w i * x i) + h * w i := by
    calc
      _ = (2 * h) * (2 * (w i * x i)) + h * w i := by ring
      _ = _ := by rw [hh, one_mul]
  have hsum :
      ∑ i, w i * (h * x i + h * (3 * x i + 1)) =
        2 * (∑ i, w i * x i) + h * (∑ i, w i) := by
    calc
      _ = ∑ i, (2 * (w i * x i) + h * w i) :=
        Finset.sum_congr rfl (fun i _ => hrow i)
      _ = _ := by simp only [Finset.sum_add_distrib, Finset.mul_sum]
  have hz : h * (∑ i, w i) = 0 := by
    rw [hsum] at hs
    linear_combination hs
  calc
    (∑ i, w i) = (2 * h) * (∑ i, w i) := by rw [hh, one_mul]
    _ = 2 * (h * (∑ i, w i)) := by ring
    _ = 0 := by rw [hz, mul_zero]

end ShortcutSelection

#print axioms ShortcutSelection.stationary_mass_obstruction
