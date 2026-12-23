import Mathlib
import Orthogenesis.Collatz.SpectralMirror.CollatzTower
import Orthogenesis.Collatz.SpectralMirror.MassStep

/-!
# Predecessor fibre of the odd branch on the Collatz tower (blind draft, never compiled)

On `X m = ZMod (3^m)`: `β m` is injective (`3x = 3y` mod `3^(m+1)` forces `x = y` mod `3^m`); a predecessor `z` of `x`
satisfies `2x ≡ 3z + 1` modulo every divisor of `3^(m+1)` (`pred_rel`); the predecessor mass of a stationary weight at
level `m+1` is the fibre sum of the stationary weight at level `m` over `β⁻¹ x` (`pred_mass`, from marginal
consistency and `fibre_sum_factor`); and since the fibre has at most one point, a pointwise bound on the lower level
bounds the fibre sum (`fibre_sum_le`).  Then the two class lemmas `hR3`, `hR9`.
-/

namespace RamanujanJordan.PredecessorMass

open RamanujanJordan.CollatzTower RamanujanJordan.MassStep RamanujanJordan.HalvingTower

theorem A_symm (m : ℕ) (x : X m) : (A m).symm x = 2 * x := rfl

theorem β_injective (m : ℕ) : Function.Injective (β m) := by
  intro z z' h
  unfold β bMap at h
  have h1 := congrArg (HMul.hMul (2 : X (m + 1))) h
  simp only [← mul_assoc, half_spec, one_mul] at h1
  have h3 : ((3 * z.val : ℕ) : X (m + 1)) = ((3 * z'.val : ℕ) : X (m + 1)) := by
    push_cast
    linear_combination h1
  have h4 : 3 * z.val ≡ 3 * z'.val [MOD 3 ^ (m + 1)] := (ZMod.natCast_eq_natCast_iff _ _ _).mp h3
  rw [pow_succ'] at h4
  have h5 : z.val ≡ z'.val [MOD 3 ^ m] := Nat.ModEq.mul_left_cancel' (by norm_num) h4
  have ha := Nat.mod_eq_of_lt (ZMod.val_lt z)
  have hb := Nat.mod_eq_of_lt (ZMod.val_lt z')
  unfold Nat.ModEq at h5
  rw [ha, hb] at h5
  exact ZMod.val_injective _ h5

theorem pred_rel (m M : ℕ) (hM : M ∣ 3 ^ (m + 1)) (z : X m) (x : X (m + 1)) (h : β m z = x) :
    (2 * x.val) % M = (3 * z.val + 1) % M := by
  have h1 : 2 * x = 3 * ((z.val : ℕ) : X (m + 1)) + 1 := by
    rw [← h]
    unfold β bMap
    rw [← mul_assoc, half_spec, one_mul]
  have h2 : ((2 * x.val : ℕ) : X (m + 1)) = ((3 * z.val + 1 : ℕ) : X (m + 1)) := by
    push_cast
    rw [ZMod.natCast_zmod_val]
    exact h1
  have h3 : 2 * x.val ≡ 3 * z.val + 1 [MOD 3 ^ (m + 1)] :=
    (ZMod.natCast_eq_natCast_iff _ _ _).mp h2
  exact Nat.ModEq.of_dvd hM h3

theorem pred_mass (m : ℕ) (p : X (m + 1) → ℝ) (q : X m → ℝ)
    (hp : ∀ h : X (m + 1) → ℝ,
      ∑ x, p x * ((h (A (m + 1) x) + h (B (m + 1) x)) / 2) = ∑ x, p x * h x)
    (hq : ∀ h : X m → ℝ, ∑ x, q x * ((h (A m x) + h (B m x)) / 2) = ∑ x, q x * h x)
    (mp : ∑ x, p x = 1) (mq : ∑ x, q x = 1) (x : X (m + 1)) :
    ∑ y ∈ Finset.univ.filter (fun y => B (m + 1) y = x), p y
      = ∑ z ∈ Finset.univ.filter (fun z => β m z = x), q z := by
  have h1 : Finset.univ.filter (fun y => B (m + 1) y = x)
      = Finset.univ.filter (fun y => β m (ρ m y) = x) := by
    ext y
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    rw [B_factors m y]
  rw [h1, RamanujanJordan.StationaryTower.fibre_sum_factor (ρ m) (β m) p x]
  exact Finset.sum_congr rfl (fun z _ => collatz_marginal_consistency m p q hp hq mp mq z)

theorem fibre_sum_le {m : ℕ} (q : X m → ℝ) (x : X (m + 1)) (b : ℝ) (hb0 : 0 ≤ b)
    (h : ∀ z, β m z = x → q z ≤ b) :
    ∑ z ∈ Finset.univ.filter (fun z => β m z = x), q z ≤ b := by
  by_cases hne : (Finset.univ.filter (fun z => β m z = x)).Nonempty
  · obtain ⟨z0, hz0⟩ := hne
    have hS : Finset.univ.filter (fun z => β m z = x) = {z0} := by
      rw [Finset.eq_singleton_iff_unique_mem]
      refine ⟨hz0, fun z hz => ?_⟩
      exact β_injective m (by rw [(Finset.mem_filter.mp hz).2, (Finset.mem_filter.mp hz0).2])
    rw [hS, Finset.sum_singleton]
    exact h z0 (Finset.mem_filter.mp hz0).2
  · rw [Finset.not_nonempty_iff_eq_empty.mp hne, Finset.sum_empty]
    exact hb0

/-- Level 0 → 1 (classes mod 3): the single predecessor has mass `≤ 1`, and exists only for `x ≡ 2 (mod 3)`. -/
theorem hR3 (q : X 0 → ℝ) (hq1 : ∀ z, q z ≤ 1) (x : X (0 + 1)) :
    ∑ z ∈ Finset.univ.filter (fun z => β 0 z = x), q z ≤ R0 (x.val % 3) := by
  refine fibre_sum_le q x _ (by unfold R0; split_ifs <;> norm_num) (fun z hz => ?_)
  have rel := pred_rel 0 3 (by norm_num) z x hz
  have hx : x.val % 3 = 2 := by omega
  unfold R0
  rw [if_pos hx]
  exact hq1 z

/-- Levels `m + 1 ≥ 2` (classes mod 9): the predecessor class mod 3 is read off `x mod 9`. -/
theorem hR9 (m : ℕ) (hm : 1 ≤ m) (q : X m → ℝ) (g : ℕ → ℝ)
    (hg0 : 0 ≤ g 0) (hg1 : 0 ≤ g 1) (hg2 : 0 ≤ g 2)
    (hq : ∀ z, q z ≤ g (z.val % 3)) (x : X (m + 1)) :
    ∑ z ∈ Finset.univ.filter (fun z => β m z = x), q z ≤ Rg g (x.val % 9) := by
  have h9 : 9 ∣ 3 ^ (m + 1) := by
    have := pow_dvd_pow 3 (show 2 ≤ m + 1 by omega)
    simpa using this
  refine fibre_sum_le q x _ (Rg_nonneg g hg0 hg1 hg2 _) (fun z hz => ?_)
  have rel := pred_rel m 9 h9 z x hz
  have hz3 := hq z
  rcases pred_class x.val z.val rel with ⟨hc, hv⟩ | ⟨hc, hv⟩ | ⟨hc, hv⟩
  · rw [hv] at hz3
    unfold Rg
    rw [hc]
    simpa using hz3
  · rw [hv] at hz3
    unfold Rg
    rw [hc]
    simpa using hz3
  · rw [hv] at hz3
    unfold Rg
    rw [hc]
    simpa using hz3

end RamanujanJordan.PredecessorMass
