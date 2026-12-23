import Orthogenesis.Collatz.PeriodicWord

/-!
Finite prefixes and eventually periodic integer itineraries.
The sequential criterion uses the exact prefix equation and periodic
fixed-point equation. No assertion of global eventual periodicity.
-/

namespace ShortcutSelection

theorem prefix_endpoint_iff (u : List Bool) (x y : ℤ) :
    (itin u.length x = u ∧ Tn u.length x = y) ↔
      (3 : ℤ) ^ odd u * x = 2 ^ u.length * y - off u := by
  constructor
  · rintro ⟨hu, hy⟩
    have h := affine_composition u x (by rw [← hu]; exact follows_itin _ _)
    rw [hy] at h
    linarith only [h]
  · intro h
    obtain ⟨r, _, _, hr⟩ := itin_surj u.length u rfl
    have h1 := affine_composition u r (by rw [← hr]; exact follows_itin _ _)
    have hd : (2 : ℤ) ^ u.length ∣ (3 : ℤ) ^ odd u * (x - r) := by
      refine ⟨y - Tn u.length r, ?_⟩
      calc
        (3 : ℤ) ^ odd u * (x - r) =
          (3 ^ odd u * x + off u) - (3 ^ odd u * r + off u) := by ring
        _ = 2 ^ u.length * y - 2 ^ u.length * Tn u.length r := by
          rw [← h1, h]; ring
        _ = 2 ^ u.length * (y - Tn u.length r) := by ring
    have hc : IsCoprime ((2 : ℤ) ^ u.length) ((3 : ℤ) ^ odd u) := by
      apply IsCoprime.pow_right
      apply IsCoprime.pow_left
      exact ⟨-1, 1, by norm_num⟩
    have hu : itin u.length x = u :=
      ((itin_eq_iff_dvd u.length x r).2 (hc.dvd_of_dvd_mul_left hd)).trans hr
    have h2 := affine_composition u x (by rw [← hu]; exact follows_itin _ _)
    refine ⟨hu, ?_⟩
    apply mul_left_cancel₀ (by positivity : (2 : ℤ) ^ u.length ≠ 0)
    rw [h2, h]; ring

theorem prefix_endpoint_exists_iff (u : List Bool) (y : ℤ) :
    (∃ x : ℤ, itin u.length x = u ∧ Tn u.length x = y) ↔
      (3 : ℤ) ^ odd u ∣ 2 ^ u.length * y - off u := by
  constructor
  · rintro ⟨x, hx⟩
    exact ⟨x, ((prefix_endpoint_iff u x y).1 hx).symm⟩
  · rintro ⟨x, hx⟩
    exact ⟨x, (prefix_endpoint_iff u x y).2 hx.symm⟩

/-- Sequential arithmetic criterion for a prefix followed by a true
integer cycle. This is a two-equation form of the exact combined test. -/
theorem eventually_periodic_word_iff (u w : List Bool) :
    (∃ x y : ℤ, (itin u.length x = u ∧ Tn u.length x = y) ∧
      (itin w.length y = w ∧ Tn w.length y = y)) ↔
      ∃ y : ℤ, ((2 : ℤ) ^ w.length - 3 ^ odd w) * y = off w ∧
        (3 : ℤ) ^ odd u ∣ 2 ^ u.length * y - off u := by
  constructor
  · rintro ⟨x, y, hu, hw⟩
    exact ⟨y, (word_fixed_iff w y).1 hw,
      (prefix_endpoint_exists_iff u y).1 ⟨x, hu⟩⟩
  · rintro ⟨y, hw, hu⟩
    obtain ⟨x, hx⟩ := (prefix_endpoint_exists_iff u y).2 hu
    exact ⟨x, y, hx, (word_fixed_iff w y).2 hw⟩

end ShortcutSelection
