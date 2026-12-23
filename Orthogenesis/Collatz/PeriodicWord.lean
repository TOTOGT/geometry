import Orthogenesis.Collatz.ShortcutSelection

/-!
# Exact arithmetic criterion for periodic integer words
For a word w, the fixed-point equation is
(2^length(w) - 3^odd(w)) * x = off(w).
Conversely an integer solution automatically has itinerary w, by prefix
selection and coprimality, so it is a genuine periodic point. This does
not exclude any unknown longer cycles or decide nonperiodic realizability.
-/

namespace ShortcutSelection

theorem word_fixed_iff (w : List Bool) (x : ℤ) :
    (itin w.length x = w ∧ Tn w.length x = x) ↔
      ((2 : ℤ) ^ w.length - 3 ^ odd w) * x = off w := by
  constructor
  · rintro ⟨hw, ht⟩
    have h := affine_composition w x (by rw [← hw]; exact follows_itin _ _)
    rw [ht] at h
    nlinarith only [h]
  · intro hx
    obtain ⟨r, _, _, hr⟩ := itin_surj w.length w rfl
    have h1 := affine_composition w r (by rw [← hr]; exact follows_itin _ _)
    have h2 : (2 : ℤ) ^ w.length * x = 3 ^ odd w * x + off w := by
      nlinarith only [hx]
    have hd : (2 : ℤ) ^ w.length ∣ (3 : ℤ) ^ odd w * (x - r) := by
      refine ⟨x - Tn w.length r, ?_⟩
      calc
        (3 : ℤ) ^ odd w * (x - r) =
            (3 ^ odd w * x + off w) - (3 ^ odd w * r + off w) := by ring
        _ = 2 ^ w.length * x - 2 ^ w.length * Tn w.length r := by rw [← h2, ← h1]
        _ = 2 ^ w.length * (x - Tn w.length r) := by ring
    have hc : IsCoprime ((2 : ℤ) ^ w.length) ((3 : ℤ) ^ odd w) := by
      apply IsCoprime.pow_right
      apply IsCoprime.pow_left
      exact ⟨-1, 1, by norm_num⟩
    have hpre : itin w.length x = w :=
      ((itin_eq_iff_dvd w.length x r).2 (hc.dvd_of_dvd_mul_left hd)).trans hr
    have h3 := affine_composition w x (by rw [← hpre]; exact follows_itin _ _)
    refine ⟨hpre, ?_⟩
    apply mul_left_cancel₀ (by positivity : (2 : ℤ) ^ w.length ≠ 0)
    exact h3.trans h2.symm

/-- For arbitrary signed integer starts, the sole arithmetic test for
a word to give a fixed point of its length iterate is divisibility. -/
theorem integer_cycle_word_iff (w : List Bool) :
    (∃ x : ℤ, itin w.length x = w ∧ Tn w.length x = x) ↔
      ((2 : ℤ) ^ w.length - 3 ^ odd w) ∣ off w := by
  constructor
  · rintro ⟨x, hx⟩
    exact ⟨x, ((word_fixed_iff w x).1 hx).symm⟩
  · rintro ⟨x, hx⟩
    exact ⟨x, (word_fixed_iff w x).2 hx.symm⟩

/-- For a word with strictly positive offset, a positive integer cycle
exists exactly when the denominator is positive and divides the offset. -/
theorem positive_cycle_word_iff (w : List Bool) (hD : 0 < off w) :
    (∃ x : ℤ, 0 < x ∧ itin w.length x = w ∧ Tn w.length x = x) ↔
      0 < (2 : ℤ) ^ w.length - 3 ^ odd w ∧
        ((2 : ℤ) ^ w.length - 3 ^ odd w) ∣ off w := by
  constructor
  · rintro ⟨x, hx, hw, ht⟩
    have he := (word_fixed_iff w x).1 ⟨hw, ht⟩
    refine ⟨?_, ⟨x, he.symm⟩⟩
    by_contra hn
    have h := mul_nonpos_of_nonpos_of_nonneg (le_of_not_gt hn) hx.le
    linarith
  · rintro ⟨hc, x, he⟩
    have hx : 0 < x := by
      by_contra hn
      have h := mul_nonpos_of_nonneg_of_nonpos hc.le (le_of_not_gt hn)
      linarith
    exact ⟨x, hx, (word_fixed_iff w x).2 he.symm⟩

end ShortcutSelection
