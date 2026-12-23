import Mathlib

/-!
The multiplicative order of `3` modulo `2^L` is `2^(L-2)` for `L ≥ 3` (used for the key counts in the
universal folded cut-rank bound).  Proof: lifting the exponent for `p = 2` applied to `9^(2^n) - 1`.
-/

namespace OrderThree

/-- `v₂(9^(2^n) - 1) = n + 3`. -/
lemma emult_nine (n : ℕ) : emultiplicity (2 : ℤ) ((9 : ℤ) ^ 2 ^ n - 1 ^ 2 ^ n) = ((n + 3 : ℕ) : ℕ∞) := by
  have h8 : emultiplicity (2 : ℤ) ((9 : ℤ) - 1) = 3 := by
    have h : emultiplicity (2 : ℤ) 8 = ((3 : ℕ) : ℕ∞) := emultiplicity_eq_coe.2 ⟨by norm_num, by norm_num⟩
    rw [show (9 : ℤ) - 1 = 8 by norm_num]; exact_mod_cast h
  rw [Int.two_pow_two_pow_sub_pow_two_pow n (by norm_num) (by norm_num), h8]
  push_cast; ring

/-- `2^j ∣ 9^(2^n) - 1` iff `j ≤ n + 3`. -/
lemma dvd_nine_iff (n j : ℕ) : (2 : ℤ) ^ j ∣ (9 : ℤ) ^ 2 ^ n - 1 ↔ j ≤ n + 3 := by
  have := emult_nine n
  rw [one_pow] at this
  rw [pow_dvd_iff_le_emultiplicity, this]
  exact_mod_cast Iff.rfl

lemma three_pow_eq_one_iff (L k : ℕ) (hk : 1 ≤ k) :
    ((3 : ZMod (2 ^ L)) ^ 2 ^ k = 1) ↔ L ≤ k + 2 := by
  have h9 : (3 : ℤ) ^ 2 ^ k = 9 ^ 2 ^ (k - 1) := by
    obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
    simp only [Nat.add_sub_cancel]
    rw [pow_succ, pow_mul, show (9 : ℤ) = 3 ^ 2 by norm_num, ← pow_mul, ← pow_mul, mul_comm]
  have key : ((3 : ZMod (2 ^ L)) ^ 2 ^ k = 1) ↔ ((2 ^ L : ℕ) : ℤ) ∣ (3 : ℤ) ^ 2 ^ k - 1 := by
    rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
    push_cast
    exact sub_eq_zero.symm
  rw [key, h9]
  have := dvd_nine_iff (k - 1) L
  push_cast at this ⊢
  rw [this]; omega

/-- For `L ≥ 3`, the order of `3` in `ZMod (2^L)` is `2^(L-2)`. -/
theorem orderOf_three (L : ℕ) (hL : 3 ≤ L) : orderOf (3 : ZMod (2 ^ L)) = 2 ^ (L - 2) := by
  obtain ⟨n, rfl⟩ : ∃ n, L = n + 3 := ⟨L - 3, by omega⟩
  have e : n + 3 - 2 = n + 1 := by omega
  rw [e]
  have h1 : ¬ ((3 : ZMod (2 ^ (n + 3))) ^ 2 ^ n = 1) := by
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · intro h
      have : ((3 : ZMod (2 ^ 3)) = 1) := by simpa using h
      revert this; decide
    · rw [three_pow_eq_one_iff _ _ hn] <;> omega
  have h2 : (3 : ZMod (2 ^ (n + 3))) ^ 2 ^ (n + 1) = 1 := by
    rw [three_pow_eq_one_iff _ _ (by omega)] <;> omega
  exact orderOf_eq_prime_pow h1 h2

end OrderThree

#print axioms OrderThree.orderOf_three
