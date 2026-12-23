import Mathlib
import Orthogenesis.Collatz.SpectralMirror.CollatzTower
import Orthogenesis.Collatz.SpectralMirror.MassStep
import Orthogenesis.Collatz.SpectralMirror.PredecessorMass
import Orthogenesis.Collatz.SpectralMirror.ClassUnroll
import Orthogenesis.Collatz.SpectralMirror.UnrollRecursion

/-!
# The stationary-mass bound `M_a ≤ (22/63) (11/21)^(a-2)` on the Collatz tower (blind draft, never compiled)

End-to-end, in the averaging form of stationarity used by `CollatzTower`.

* `mass_step`: the class-level unrolled bound for a stationary weight `p` at level `m+1` from a bound on the
  predecessor fibre sum (`ClassUnroll.class_unroll_bound`, `UnrollRecursion.pred_form_of_stat`).
* Stage A (level 0 → 1, classes mod 3): `π_1 ≤ u1 (x mod 3) = (0, 1/3, 2/3)`.
* Stage B (level 1 → 2, classes mod 9): `π_2 ≤ w9 (x mod 9) / 63`.
* Stage C (induction, levels `n + 2 → n + 3`): `π_{n+2} ≤ (1/63) (11/21)^n w9 (x mod 9)`.
* `collatz_mass_bound`: the explicit bound with the maximum `22` of `w9`.

NOT proved here: support on units (the bound already gives it as `w9 = 0` off units), any lower bound, the rate
`1/2`, and the independent mathematical review.  The certificate inequality `cert_mod9_step` is the weak form of
`F_2 w ≤ (11/21) w`; the equality `F_2 w = (11/21) w` is a separate target.
-/

namespace RamanujanJordan.StationaryMassBound

open RamanujanJordan.CollatzTower RamanujanJordan.MassStep RamanujanJordan.PredecessorMass

theorem mass_step (m M : ℕ) (hM : M ∣ 3 ^ (m + 1))
    (p : X (m + 1) → ℝ) (q : X m → ℝ)
    (hp : ∀ h : X (m + 1) → ℝ,
      ∑ x, p x * ((h (A (m + 1) x) + h (B (m + 1) x)) / 2) = ∑ x, p x * h x)
    (hq : ∀ h : X m → ℝ, ∑ x, q x * ((h (A m x) + h (B m x)) / 2) = ∑ x, q x * h x)
    (mp : ∑ x, p x = 1) (mq : ∑ x, q x = 1) (R : ℕ → ℝ)
    (hR : ∀ x : X (m + 1), ∑ z ∈ Finset.univ.filter (fun z => β m z = x), q z ≤ R (x.val % M))
    (hper : ∀ x : X (m + 1), (δm M)^[6] (x.val % M) = x.val % M) (x : X (m + 1)) :
    p x ≤ (∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * R ((δm M)^[k] (x.val % M)))
            / (1 - (1 / 2 : ℝ) ^ 6) := by
  refine RamanujanJordan.ClassUnroll.class_unroll_bound p
    (fun y => ∑ w ∈ Finset.univ.filter (fun w => B (m + 1) w = y), p w)
    (fun y => 2 * y) (fun y => y.val % M) (δm M) R ?_ ?_ hper ?_ x
  · intro y
    have := RamanujanJordan.UnrollRecursion.pred_form_of_stat p (A (m + 1)) (B (m + 1)) hp y
    rw [A_symm] at this
    show p y = p (2 * y) / 2 + (∑ w ∈ Finset.univ.filter (fun w => B (m + 1) w = y), p w) / 2
    linarith
  · intro y
    show (2 * y).val % M = (2 * (y.val % M)) % M
    have e1 : (2 * y : X (m + 1)) = ((2 * y.val : ℕ) : X (m + 1)) := by
      push_cast
      rw [ZMod.natCast_zmod_val]
    rw [e1]
    first
      | rw [ZMod.val_natCast]
      | rw [ZMod.val_nat_cast]
    rw [Nat.mod_mod_of_dvd _ hM]
    first
      | rw [Nat.mul_mod_mod]
      | simp [Nat.mul_mod]
  · intro y
    show (∑ w ∈ Finset.univ.filter (fun w => B (m + 1) w = y), p w) ≤ R (y.val % M)
    rw [pred_mass m p q hp hq mp mq y]
    exact hR y

section Tower

variable (π : ∀ m, X m → ℝ)
  (hπ0 : ∀ m x, 0 ≤ π m x) (hπ1 : ∀ m, ∑ x, π m x = 1)
  (hπs : ∀ m (h : X m → ℝ), ∑ x, π m x * ((h (A m x) + h (B m x)) / 2) = ∑ x, π m x * h x)

include hπ0 hπ1 hπs

theorem stageA (x : X (0 + 1)) : π (0 + 1) x ≤ u1 (x.val % 3) := by
  have hq1 : ∀ z : X 0, π 0 z ≤ 1 := by
    intro z
    have := Finset.single_le_sum (fun a _ => hπ0 0 a) (Finset.mem_univ z)
    linarith [hπ1 0]
  have h := mass_step 0 3 (by norm_num) (π (0 + 1)) (π 0) (hπs (0 + 1)) (hπs 0)
    (hπ1 (0 + 1)) (hπ1 0) R0 (hR3 (π 0) hq1) (fun x => δ3_six x.val) x
  exact h.trans (cert_mod3 (x.val % 3) (Nat.mod_lt _ (by norm_num)))

theorem stageB (x : X (1 + 1)) : π (1 + 1) x ≤ w9 (x.val % 9) / 63 := by
  have h9 : 9 ∣ 3 ^ (1 + 1) := by norm_num
  have h := mass_step 1 9 h9 (π (1 + 1)) (π 1) (hπs (1 + 1)) (hπs 1)
    (hπ1 (1 + 1)) (hπ1 1) (Rg u1)
    (fun x => hR9 1 le_rfl (π 1) u1 (by norm_num [u1]) (by norm_num [u1]) (by norm_num [u1])
      (fun z => stageA π hπ0 hπ1 hπs z) x)
    (fun x => δ9_six x.val) x
  exact h.trans (cert_mod9_base (x.val % 9) (Nat.mod_lt _ (by norm_num)))

theorem stageC : ∀ (n : ℕ) (x : X (n + 2)),
    π (n + 2) x ≤ (1 / 63) * (11 / 21) ^ n * w9 (x.val % 9) := by
  intro n
  induction n with
  | zero =>
    intro x
    have h := stageB π hπ0 hπ1 hπs x
    have e : (1 / 63 : ℝ) * (11 / 21) ^ 0 * w9 (x.val % 9) = w9 (x.val % 9) / 63 := by ring
    rw [e]
    exact h
  | succ n ih =>
    intro x
    have ht : 0 ≤ (1 / 63 : ℝ) * (11 / 21) ^ n := by positivity
    set t : ℝ := (1 / 63 : ℝ) * (11 / 21) ^ n with htdef
    have h9 : 9 ∣ 3 ^ (n + 2 + 1) := by
      have := pow_dvd_pow 3 (show 2 ≤ n + 2 + 1 by omega)
      simpa using this
    have hq : ∀ z : X (n + 2), π (n + 2) z ≤ (fun e => t * Gf e) (z.val % 3) := by
      intro z
      have h1 := ih z
      have h2 : w9 (z.val % 9) ≤ Gf (z.val % 3) := by
        have := w9_le_G (z.val % 9) (Nat.mod_lt _ (by norm_num))
        have e : (z.val % 9) % 3 = z.val % 3 := by omega
        rwa [e] at this
      exact h1.trans (mul_le_mul_of_nonneg_left h2 ht)
    have hGf0 : 0 ≤ (fun e => t * Gf e) 0 := mul_nonneg ht (by norm_num [Gf])
    have hGf1 : 0 ≤ (fun e => t * Gf e) 1 := mul_nonneg ht (by norm_num [Gf])
    have hGf2 : 0 ≤ (fun e => t * Gf e) 2 := mul_nonneg ht (by norm_num [Gf])
    have h := mass_step (n + 2) 9 h9 (π (n + 2 + 1)) (π (n + 2)) (hπs (n + 2 + 1)) (hπs (n + 2))
      (hπ1 (n + 2 + 1)) (hπ1 (n + 2)) (Rg (fun e => t * Gf e))
      (fun x => hR9 (n + 2) (by omega) (π (n + 2)) (fun e => t * Gf e) hGf0 hGf1 hGf2 hq x)
      (fun x => δ9_six x.val) x
    have e1 : ∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * Rg (fun e => t * Gf e) ((δm 9)^[k] (x.val % 9))
        = t * ∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * Rg Gf ((δm 9)^[k] (x.val % 9)) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      rw [Rg_smul]
      ring
    rw [e1, mul_div_assoc] at h
    have hc := cert_mod9_step (x.val % 9) (Nat.mod_lt _ (by norm_num))
    have h3 : t * ((∑ k ∈ Finset.range 6, (1 / 2 : ℝ) ^ (k + 1) * Rg Gf ((δm 9)^[k] (x.val % 9)))
        / (1 - (1 / 2 : ℝ) ^ 6)) ≤ t * ((11 / 21) * w9 (x.val % 9)) :=
      mul_le_mul_of_nonneg_left hc ht
    have e2 : (1 / 63 : ℝ) * (11 / 21) ^ (n + 1) * w9 (x.val % 9)
        = t * ((11 / 21) * w9 (x.val % 9)) := by
      rw [htdef]; ring
    rw [e2]
    exact h.trans h3

end Tower

/-- The explicit mass bound on the actual Collatz tower: for every `n` there is a stationary weight of mass 1 on
`ZMod (3^(n+2))` all of whose values are at most `(22/63) (11/21)^n`. -/
theorem collatz_mass_bound (n : ℕ) :
    ∃ π : X (n + 2) → ℝ, (∀ x, 0 ≤ π x) ∧ ∑ x, π x = 1 ∧
      (∀ h : X (n + 2) → ℝ,
        ∑ x, π x * ((h (A (n + 2) x) + h (B (n + 2) x)) / 2) = ∑ x, π x * h x) ∧
      ∀ x, π x ≤ (22 / 63) * (11 / 21) ^ n := by
  choose π hπ0 hπ1 hπs using collatz_stationary_exists
  refine ⟨π (n + 2), hπ0 _, hπ1 _, hπs _, fun x => ?_⟩
  have h := stageC π hπ0 hπ1 hπs n x
  have hw := w9_le_22 (x.val % 9)
  have hpos : 0 ≤ (1 / 63 : ℝ) * (11 / 21) ^ n := by positivity
  calc π (n + 2) x ≤ (1 / 63) * (11 / 21) ^ n * w9 (x.val % 9) := h
    _ ≤ (1 / 63) * (11 / 21) ^ n * 22 := mul_le_mul_of_nonneg_left hw hpos
    _ = (22 / 63) * (11 / 21) ^ n := by ring

/-- Universal form: EVERY stationary mass-1 weight on `ZMod (3^(n+2))` (in the averaging form) obeys the bound,
because the stationary weight is unique (`collatz_stationary_unique`) and `collatz_mass_bound` bounds the one that
exists.  No nonnegativity hypothesis is needed on `π`: it equals the nonnegative one. -/
theorem stationary_mass_bound (n : ℕ) (π : X (n + 2) → ℝ)
    (hs : ∀ h : X (n + 2) → ℝ,
      ∑ x, π x * ((h (A (n + 2) x) + h (B (n + 2) x)) / 2) = ∑ x, π x * h x)
    (hm : ∑ x, π x = 1) (x : X (n + 2)) :
    π x ≤ (22 / 63) * (11 / 21) ^ n := by
  obtain ⟨p, _, hp1, hps, hpb⟩ := collatz_mass_bound n
  have : π = p := collatz_stationary_unique (n + 2) π p hs hps hm hp1
  rw [this]
  exact hpb x

end RamanujanJordan.StationaryMassBound
