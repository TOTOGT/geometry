import Orthogenesis.Collatz.SharpenedCoupling

/-!
# Marginal consistency for the C2 bound

The pushforward of a normalized stationary law along reduceOdd is itself
normalized and stationary. Thus identification with a particular public
stationary law needs only uniqueness at the smaller modulus.
-/

open scoped BigOperators
namespace ShortcutSelection

/-- Testing the pushforward equals testing at the reduced input. -/
theorem marginalWeight_expectation {a : ℕ} (π : ZMod (3 ^ a) → ℝ)
    (b : ℕ) (g : ZMod (3 ^ (a - b)) → ℝ) :
    ∑ z, marginalWeight π b z * g z = ∑ y, π y * g (reduceOdd a b y) := by
  classical
  simp only [marginalWeight, Finset.sum_mul, ite_mul, zero_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro y _
  simp [eq_comm]

theorem marginalWeight_nonneg {a : ℕ} (π : ZMod (3 ^ a) → ℝ)
    (hπ0 : ∀ y, 0 ≤ π y) (b : ℕ) (z : ZMod (3 ^ (a - b))) :
    0 ≤ marginalWeight π b z := by
  unfold marginalWeight
  apply Finset.sum_nonneg
  intro y _
  split
  · exact hπ0 y
  · exact le_refl 0

theorem marginalWeight_sum {a : ℕ} (π : ZMod (3 ^ a) → ℝ)
    (hπ1 : ∑ y, π y = 1) (b : ℕ) :
    ∑ z, marginalWeight π b z = 1 := by
  simpa only [mul_one, hπ1] using marginalWeight_expectation π b (fun _ => (1 : ℝ))

/-- The inverse of two and both branch maps commute with reduction. -/
theorem reduceOdd_stp {a : ℕ} (b : ℕ) (h : ZMod (3 ^ a)) (c : Bool) (y : ZMod (3 ^ a)) :
    reduceOdd a b (stp h c y) =
      stp (reduceOdd a b h) c (reduceOdd a b y) := by
  have h3 : reduceOdd a b (3 : ZMod (3 ^ a)) = (3 : ZMod (3 ^ (a - b))) := by
    change reduceOdd a b (↑(3 : ℕ)) = ↑(3 : ℕ)
    exact map_natCast (reduceOdd a b) 3
  cases c <;> simp [stp, map_mul, map_add, h3]

/-- The actual marginal in C2 is stationary for the reduced fair chain. -/
theorem marginalWeight_stationary {a : ℕ} (h : ZMod (3 ^ a))
    (π : ZMod (3 ^ a) → ℝ)
    (hπ : ∀ g : ZMod (3 ^ a) → ℝ,
      ∑ y, π y * ((g (stp h false y) + g (stp h true y)) / 2) = ∑ y, π y * g y)
    (b : ℕ) (g : ZMod (3 ^ (a - b)) → ℝ) :
    ∑ z, marginalWeight π b z *
      ((g (stp (reduceOdd a b h) false z) + g (stp (reduceOdd a b h) true z)) / 2)
      = ∑ z, marginalWeight π b z * g z := by
  rw [marginalWeight_expectation, marginalWeight_expectation]
  simpa only [reduceOdd_stp] using hπ (fun y => g (reduceOdd a b y))

/-- A designated family of stationary laws can be substituted in the sharper
bound whenever its lower-level marginals have been identified. This is the
explicit interface to the spectral tower's marginal-consistency theorem. -/
theorem block_tv_sharp_of_consistent {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1)
    (laws : (d : ℕ) → ZMod (3 ^ d) → ℝ)
    (hπ0 : ∀ y, 0 ≤ laws a y) (hπ1 : ∑ y, laws a y = 1)
    (hπ : ∀ g : ZMod (3 ^ a) → ℝ,
      ∑ y, laws a y * ((g (stp h false y) + g (stp h true y)) / 2) =
        ∑ y, laws a y * g y)
    (hcons : ∀ b < a, ∀ z, marginalWeight (laws a) b z = laws (a - b) z)
    (g : ZMod (3 ^ a) → ℝ) (hg0 : ∀ y, 0 ≤ g y) (hg1 : ∀ y, g y ≤ 1)
    (N : ℤ) (n : ℕ) :
    |(1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), g (((Tn n x : ℤ)) : ZMod (3 ^ a))
      - ∑ y, laws a y * g y|
    ≤ (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
      (if odd (itin n x) < a then
        1 - laws (a - odd (itin n x)) (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
       else 0) := by
  refine (block_tv_sharp h hh (laws a) hπ0 hπ1 hπ g hg0 hg1 N n).trans_eq ?_
  apply congrArg (fun s : ℝ => (1 / 2 ^ n) * s)
  apply Finset.sum_congr rfl
  intro x _
  by_cases hb : odd (itin n x) < a
  · rw [if_pos hb, if_pos hb, hcons _ hb]
  · simp [hb]

/-- The new upper bound never exceeds the original binomial-tail bound. -/
theorem sharp_bound_le_binomial {a : ℕ} (π : ZMod (3 ^ a) → ℝ)
    (hπ0 : ∀ y, 0 ≤ π y) (N : ℤ) (n : ℕ) :
    (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
      (if odd (itin n x) < a then
        1 - marginalWeight π (odd (itin n x))
          (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
       else 0)
    ≤ (1 / 2 ^ n) * ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ) := by
  classical
  have hcnt : ∑ x ∈ Finset.Ico N (N + 2 ^ n),
      (if odd (itin n x) < a then (1 : ℝ) else 0) =
      ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ) := by
    rw [window_sum N n (fun w => if odd w < a then (1 : ℝ) else 0), ← wsum_eq_sum]
    exact lowcount_eq n a
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  rw [← hcnt]
  apply Finset.sum_le_sum
  intro x _
  by_cases hb : odd (itin n x) < a
  · simp only [if_pos hb]
    linarith [marginalWeight_nonneg π hπ0 (odd (itin n x))
      (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))]
  · simp [hb]

end ShortcutSelection
