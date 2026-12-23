import Mathlib
import Orthogenesis.Collatz.SpectralMirror.PredecessorMass
import Orthogenesis.Collatz.SpectralMirror.StationaryMassBound
import Orthogenesis.Collatz.SpectralMirror.UnrollRecursion

/-!
# Exponential rate sandwich for the stationary maximum (blind draft, never compiled)

`piLaw m` is the stationary weight of mass 1 on `ZMod (3^m)` (chosen from the compiled existence theorem; it is the
unique one by `collatz_stationary_unique`), `Mmax m` its maximum.

* `lower_step`: `π_m z ≤ 2 π_{m+1}(β z)`.  Proof (hand-derived, checked): the predecessor identity at `x = β z`
  gives `2 π_{m+1}(x) = π_{m+1}(2x) + Σ_{β z' = x} π_m z' ≥ π_m z`, since weights are nonnegative.
* `Mmax_step`: `Mmax m / 2 ≤ Mmax (m+1)`, hence `(1/2)^m ≤ Mmax m` from `Mmax 0 = 1`.
* `upper_bound`: `Mmax (n+2) ≤ (22/63)(11/21)^n` from `stationary_mass_bound`.

So `(1/2)^a ≤ M_a ≤ (22/63)(11/21)^(a-2)`, an exponential rate window `[1/2, 11/21]`.  NOT in Lean here:
submultiplicativity `M_{a+b} ≤ M_a M_b`, hence the existence of the limit `λ = lim M_a^{1/a}` (Fekete); `λ = 1/2` stays open.
-/

namespace RamanujanJordan.RateSandwich

open RamanujanJordan.CollatzTower RamanujanJordan.PredecessorMass RamanujanJordan.StationaryMassBound

theorem lower_step (m : ℕ) (p : X (m + 1) → ℝ) (q : X m → ℝ)
    (hp : ∀ h : X (m + 1) → ℝ,
      ∑ x, p x * ((h (A (m + 1) x) + h (B (m + 1) x)) / 2) = ∑ x, p x * h x)
    (hq : ∀ h : X m → ℝ, ∑ x, q x * ((h (A m x) + h (B m x)) / 2) = ∑ x, q x * h x)
    (mp : ∑ x, p x = 1) (mq : ∑ x, q x = 1)
    (hp0 : ∀ x, 0 ≤ p x) (hq0 : ∀ x, 0 ≤ q x) (z : X m) :
    q z ≤ 2 * p (β m z) := by
  have h1 := RamanujanJordan.UnrollRecursion.pred_form_of_stat p (A (m + 1)) (B (m + 1)) hp (β m z)
  rw [pred_mass m p q hp hq mp mq (β m z)] at h1
  have h2 : q z ≤ ∑ z' ∈ Finset.univ.filter (fun z' => β m z' = β m z), q z' :=
    Finset.single_le_sum (f := q) (fun a _ => hq0 a) (by simp)
  have h3 := hp0 ((A (m + 1)).symm (β m z))
  linarith

noncomputable def piLaw (m : ℕ) : X m → ℝ := (collatz_stationary_exists m).choose

theorem piLaw_nonneg (m : ℕ) (x : X m) : 0 ≤ piLaw m x :=
  (collatz_stationary_exists m).choose_spec.1 x

theorem piLaw_mass (m : ℕ) : ∑ x, piLaw m x = 1 :=
  (collatz_stationary_exists m).choose_spec.2.1

theorem piLaw_stat (m : ℕ) (h : X m → ℝ) :
    ∑ x, piLaw m x * ((h (A m x) + h (B m x)) / 2) = ∑ x, piLaw m x * h x :=
  (collatz_stationary_exists m).choose_spec.2.2 h

noncomputable def Mmax (m : ℕ) : ℝ :=
  Finset.univ.sup' ⟨(0 : X m), Finset.mem_univ _⟩ (piLaw m)

theorem le_Mmax (m : ℕ) (x : X m) : piLaw m x ≤ Mmax m :=
  Finset.le_sup' (piLaw m) (Finset.mem_univ x)

theorem exists_Mmax (m : ℕ) : ∃ x, piLaw m x = Mmax m := by
  obtain ⟨x, _, hx⟩ := Finset.exists_mem_eq_sup' ⟨(0 : X m), Finset.mem_univ _⟩ (piLaw m)
  exact ⟨x, hx.symm⟩

theorem Mmax_le (m : ℕ) (b : ℝ) (h : ∀ x, piLaw m x ≤ b) : Mmax m ≤ b :=
  Finset.sup'_le _ _ (fun x _ => h x)

theorem Mmax_zero : 1 ≤ Mmax 0 := by
  haveI : Subsingleton (X 0) := by
    show Subsingleton (ZMod 1)
    infer_instance
  have e := Fintype.sum_subsingleton (piLaw 0) (0 : X 0)
  have hm := piLaw_mass 0
  have := le_Mmax 0 (0 : X 0)
  linarith

theorem Mmax_step (m : ℕ) : Mmax m / 2 ≤ Mmax (m + 1) := by
  obtain ⟨x, hx⟩ := exists_Mmax m
  have h1 := lower_step m (piLaw (m + 1)) (piLaw m) (piLaw_stat (m + 1)) (piLaw_stat m)
    (piLaw_mass (m + 1)) (piLaw_mass m) (piLaw_nonneg (m + 1)) (piLaw_nonneg m) x
  have h2 := le_Mmax (m + 1) (β m x)
  linarith

theorem lower_bound (a : ℕ) : (1 / 2 : ℝ) ^ a ≤ Mmax a := by
  induction a with
  | zero => simpa using Mmax_zero
  | succ a ih =>
    rw [pow_succ]
    have := Mmax_step a
    linarith

theorem upper_bound (n : ℕ) : Mmax (n + 2) ≤ (22 / 63) * (11 / 21) ^ n :=
  Mmax_le (n + 2) _ (fun x =>
    stationary_mass_bound n (piLaw (n + 2)) (piLaw_stat (n + 2)) (piLaw_mass (n + 2)) x)

/-- The exponential window: `(1/2)^(n+2) ≤ M_{n+2} ≤ (22/63) (11/21)^n`. -/
theorem rate_window (n : ℕ) :
    (1 / 2 : ℝ) ^ (n + 2) ≤ Mmax (n + 2) ∧ Mmax (n + 2) ≤ (22 / 63) * (11 / 21) ^ n :=
  ⟨lower_bound (n + 2), upper_bound n⟩

end RamanujanJordan.RateSandwich
