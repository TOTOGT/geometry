import Mathlib

/-!
# Residue arithmetic for the stationary-mass recursion (blind draft, never compiled)

Pure arithmetic on natural-number residues; no stationary law appears.  `δm m c = 2c mod m` is the class dynamics
(doubling).  Three finite inequalities feed `ClassUnroll.class_unroll_bound`:

* `cert_mod3` (level 0 → 1): `R(c) = [c = 2]` on classes mod 3 gives the level-1 law `(0, 1/3, 2/3)`.
* `cert_mod9_base` (level 1 → 2): `R = (c=2 ↦ 1/3, c=8 ↦ 2/3)` gives `π_2 ≤ w9 / 63`
  (`w9 = (0,8,16,0,11,4,0,2,22)`, i.e. exactly the level-2 stationary law times 63).
* `cert_mod9_step` (level n ≥ 2 → n+1): `R = H9 = (c=2 ↦ 11, c=8 ↦ 22)` gives
  `(Σ_{k<6} 2^-(k+1) H9(δ^k c)) / (1 - 2^-6) ≤ (11/21) w9 c` for every class `c < 9`.  This is the
  supersolution inequality `F_2 w ≤ (11/21) w` of `Certificate2` / `CertificateWeights`, re-derived here from the
  recursion shape instead of the table.

NOT formalized here: any link to the Collatz tower (see `ClassUnroll` for the abstract unroll, `CollatzTower` for
the tower).
-/

namespace RamanujanJordan.MassStep

def δm (m c : ℕ) : ℕ := (2 * c) % m

theorem δm_iter (m k c : ℕ) (hc : c < m) : (δm m)^[k] c = (2 ^ k * c) % m := by
  induction k generalizing c with
  | zero => simp [Nat.mod_eq_of_lt hc]
  | succ k ih =>
    have hm : 0 < m := lt_of_le_of_lt (Nat.zero_le _) hc
    have hlt : δm m c < m := by
      unfold δm
      exact Nat.mod_lt _ hm
    rw [Function.iterate_succ_apply, ih (δm m c) hlt]
    unfold δm
    first
      | (rw [pow_succ, Nat.mul_mod_mod, mul_assoc])
      | (rw [pow_succ]; simp [Nat.mul_mod, mul_assoc])

theorem δ9_six (c : ℕ) : (δm 9)^[6] (c % 9) = c % 9 := by
  rw [δm_iter 9 6 (c % 9) (Nat.mod_lt _ (by norm_num))]
  omega

theorem δ3_six (c : ℕ) : (δm 3)^[6] (c % 3) = c % 3 := by
  rw [δm_iter 3 6 (c % 3) (Nat.mod_lt _ (by norm_num))]
  omega

noncomputable def w9 (c : ℕ) : ℝ :=
  if c = 1 then 8 else if c = 2 then 16 else if c = 4 then 11 else if c = 5 then 4
  else if c = 7 then 2 else if c = 8 then 22 else 0

/-- Level-`n` bound `g` on the lower-level mass by residue mod 3 of the predecessor, turned into a bound on the
predecessor mass by the class `c` (mod 9) of `x`: `3 z + 1 ≡ 2 x (mod 9)` forces `z mod 3 = 1, 0, 2` for `c = 2, 5, 8`. -/
noncomputable def Rg (g : ℕ → ℝ) (c : ℕ) : ℝ :=
  if c = 2 then g 1 else if c = 5 then g 0 else if c = 8 then g 2 else 0

noncomputable def Gf (e : ℕ) : ℝ := if e = 1 then 11 else if e = 2 then 22 else 0

noncomputable def R0 (c : ℕ) : ℝ := if c = 2 then 1 else 0

noncomputable def u1 (c : ℕ) : ℝ := if c = 1 then 1 / 3 else if c = 2 then 2 / 3 else 0

theorem Rg_smul (t : ℝ) (g : ℕ → ℝ) (c : ℕ) : Rg (fun e => t * g e) c = t * Rg g c := by
  unfold Rg
  split_ifs <;> simp

theorem Rg_nonneg (g : ℕ → ℝ) (h0 : 0 ≤ g 0) (h1 : 0 ≤ g 1) (h2 : 0 ≤ g 2) (c : ℕ) :
    0 ≤ Rg g c := by
  unfold Rg
  split_ifs <;> first | assumption | exact le_refl _

theorem w9_le_22 (c : ℕ) : w9 c ≤ 22 := by
  unfold w9
  split_ifs <;> norm_num

theorem cert_mod3 (c : ℕ) (hc : c < 3) :
    (∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * R0 ((δm 3)^[k] c)) / (1 - (1 / 2 : ℝ) ^ 6)
      ≤ u1 c := by
  interval_cases c <;>
    norm_num [Finset.sum_range_succ, Function.iterate_succ, δm, R0, u1]

theorem cert_mod9_base (c : ℕ) (hc : c < 9) :
    (∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * Rg u1 ((δm 9)^[k] c)) / (1 - (1 / 2 : ℝ) ^ 6)
      ≤ w9 c / 63 := by
  interval_cases c <;>
    norm_num [Finset.sum_range_succ, Function.iterate_succ, δm, Rg, u1, w9]

theorem cert_mod9_step (c : ℕ) (hc : c < 9) :
    (∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * Rg Gf ((δm 9)^[k] c)) / (1 - (1 / 2 : ℝ) ^ 6)
      ≤ (11 / 21) * w9 c := by
  interval_cases c <;>
    norm_num [Finset.sum_range_succ, Function.iterate_succ, δm, Rg, Gf, w9]

theorem pred_class (c v : ℕ) (h : (2 * c) % 9 = (3 * v + 1) % 9) :
    (c % 9 = 2 ∧ v % 3 = 1) ∨ (c % 9 = 5 ∧ v % 3 = 0) ∨ (c % 9 = 8 ∧ v % 3 = 2) := by
  omega

theorem w9_le_G (v : ℕ) (hv : v < 9) : w9 v ≤ Gf (v % 3) := by
  interval_cases v <;> norm_num [w9, Gf]

end RamanujanJordan.MassStep
