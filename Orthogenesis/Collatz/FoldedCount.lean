import Mathlib

/-!
Counting identity behind the universal folded-rank bound (arithmetic step only).

The bound `rank <= (4^m + 20)/6` counts keys `(L, sigma, tau)`: one at `L = 0`, one at `L = 1`,
`2 * 2` at `L = 2`, and `2^(L-2) * 2^(L-1)` at each level `L >= 3`.  This file proves that these
add up to `(4^m + 20)/6`.  It does NOT prove the orders `|<3> mod 2^L|` used for those key counts,
nor the rank criterion itself.
-/

namespace FoldedCount

/-- number of keys at level `L >= 3`: `|<3> mod 2^L| * 2^(L-1)` with `|<3> mod 2^L| = 2^(L-2)`. -/
def levelKeys (L : ℕ) : ℕ := 2 ^ (L - 2) * 2 ^ (L - 1)

/-- total key count up to level `m` (levels 0, 1, 2 contribute 1, 1, 4). -/
def totalKeys (m : ℕ) : ℕ := 6 + ∑ L ∈ Finset.Icc 3 m, levelKeys L

theorem totalKeys_two : totalKeys 2 = 6 := by simp [totalKeys]

theorem six_mul_totalKeys (m : ℕ) (hm : 2 ≤ m) : 6 * totalKeys m = 4 ^ m + 20 := by
  induction m, hm using Nat.le_induction with
  | base => simp [totalKeys]
  | succ n hn ih =>
    have hs : totalKeys (n + 1) = totalKeys n + levelKeys (n + 1) := by
      unfold totalKeys
      rw [show n + 1 = n + 1 from rfl, Finset.sum_Icc_succ_top (by omega)]
      ring
    have hl : levelKeys (n + 1) = 2 ^ (2 * n - 1) := by
      unfold levelKeys
      rw [← pow_add]; congr 1; omega
    rw [hs, hl, mul_add, ih]
    obtain ⟨j, rfl⟩ : ∃ j, n = j + 2 := ⟨n - 2, by omega⟩
    have e1 : 2 * (j + 2) - 1 = 2 * j + 3 := by omega
    rw [e1]
    have : (4 : ℕ) ^ (j + 2 + 1) = 4 * 4 ^ (j + 2) := by ring
    have h4 : (4 : ℕ) ^ (j + 2) = 2 ^ (2 * j + 4) := by
      rw [show 2 * j + 4 = 2 * (j + 2) by ring, pow_mul]; norm_num
    rw [this, h4]
    have h8 : (2:ℕ) ^ (2 * j + 4) = 2 * 2 ^ (2 * j + 3) := by ring
    rw [h8]; ring

theorem totalKeys_eq (m : ℕ) (hm : 2 ≤ m) : totalKeys m = (4 ^ m + 20) / 6 := by
  have := six_mul_totalKeys m hm
  omega

end FoldedCount

#print axioms FoldedCount.six_mul_totalKeys
#print axioms FoldedCount.totalKeys_eq
