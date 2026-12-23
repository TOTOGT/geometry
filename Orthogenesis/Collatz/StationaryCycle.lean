import Mathlib

/-!
# Stationary cycle unrolling
The affine-chain stationary equation has the form
  2 p(j) = p(j+1) + q(j).
This module proves the finite unrolling identity and its periodic closure.
The identification of p and q with the named piLaw and the integer
denominator divisibility theorem are separate obligations.
-/

namespace ShortcutSelection

def cycleWeighted (q : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | n + 1 => 2 * cycleWeighted q n + q n

theorem stationary_cycle_unroll (p q : ℕ → ℝ)
    (h : ∀ n, 2 * p n = p (n + 1) + q n) (n : ℕ) :
    (2 : ℝ) ^ n * p 0 = p n + cycleWeighted q n := by
  induction n with
  | zero => simp [cycleWeighted]
  | succ n ih =>
    rw [pow_succ, cycleWeighted]
    calc
      (2 : ℝ) ^ n * 2 * p 0 = 2 * ((2 : ℝ) ^ n * p 0) := by ring
      _ = 2 * (p n + cycleWeighted q n) := by rw [ih]
      _ = p (n + 1) + (2 * cycleWeighted q n + q n) := by
        linarith [h n]

theorem stationary_cycle_closed (p q : ℕ → ℝ)
    (h : ∀ n, 2 * p n = p (n + 1) + q n) (d : ℕ)
    (hperiod : p d = p 0) :
    ((2 : ℝ) ^ d - 1) * p 0 = cycleWeighted q d := by
  have hu := stationary_cycle_unroll p q h d
  rw [hperiod] at hu
  rw [sub_mul, one_mul]
  linarith

end ShortcutSelection

#print axioms ShortcutSelection.stationary_cycle_unroll
#print axioms ShortcutSelection.stationary_cycle_closed
