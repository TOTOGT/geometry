import Mathlib
import Orthogenesis.Collatz.SpectralMirror.Pushforward
import Orthogenesis.Collatz.SpectralMirror.StationaryTower

/-!
# Existence of stationary weights along a tower (blind draft, never compiled)

Abstract and finite.  Given a stationary weight `π` on level `Z`, with `ρ : Y → Z`, `β : Z → Y`, `ρ ∘ β = B`,
build a stationary weight `p` on level `Y` for `(A', β ∘ ρ)` with `ρ_* p = π`.

Construction (GPT's finite geometric sum, audited by hand): `ν = β_* π`; `p = (Σ_{k<N} 2^{-(k+1)} ν ∘ σ^k) / (1 - 2^{-N})`
with `σ = A'⁻¹` and `σ^N = 1`.  Then `2 p = p ∘ σ + ν`; pushing down along `ρ` and subtracting the equation for `π`
gives `d = ρ_* p - π` with `2 d = d ∘ σ_Z`, hence `d = 0` (maximum principle), hence `B'_* p = β_* π = ν`.
Everything here is a finite sum; no series, compactness or Markov-chain existence theorem is used.
-/

namespace RamanujanJordan.StationaryExistence

open RamanujanJordan.Pushforward

theorem halving_zero {Y : Type*} [Fintype Y] (A : Y ≃ Y) (d : Y → ℝ)
    (hd : ∀ y, 2 * d y = d (A.symm y)) : d = 0 := by
  funext y0
  haveI : Nonempty Y := ⟨y0⟩
  obtain ⟨m, _, hm⟩ := Finset.exists_max_image Finset.univ (fun y => |d y|) Finset.univ_nonempty
  have h1 := hm (A.symm m) (Finset.mem_univ _)
  have h2 : |d (A.symm m)| = 2 * |d m| := by
    rw [← hd m, abs_mul]; norm_num
  have h3 : |d m| = 0 := by
    have := abs_nonneg (d m)
    linarith
  have h4 := hm y0 (Finset.mem_univ _)
  have h5 : |d y0| = 0 := by
    have := abs_nonneg (d y0)
    linarith
  simpa using abs_eq_zero.mp h5

theorem d_pointwise {Y : Type*} [Fintype Y] [DecidableEq Y] (A : Y ≃ Y) (d : Y → ℝ)
    (hd : ∀ h : Y → ℝ, 2 * ∑ x, d x * h x = ∑ x, d x * h (A x)) :
    ∀ y, 2 * d y = d (A.symm y) := by
  intro z
  have key := hd (fun w => if w = z then 1 else 0)
  have e1 : ∑ x, d x * (if x = z then (1:ℝ) else 0) = d z := by simp
  have e2 : ∑ x, d x * (if A x = z then (1:ℝ) else 0) = d (A.symm z) := by
    have hiff : ∀ x, (A x = z) ↔ (x = A.symm z) := fun x => A.apply_eq_iff_eq_symm_apply
    simp only [hiff]
    simp
  simpa only [e1, e2] using key

theorem tele (f : ℕ → ℝ) (n : ℕ) :
    ∑ k ∈ Finset.range n, (1/2:ℝ)^k * f k - ∑ k ∈ Finset.range n, (1/2:ℝ)^(k+1) * f (k+1)
      = f 0 - (1/2:ℝ)^n * f n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, Finset.sum_range_succ]
    have : (1/2:ℝ)^(n+1) * f (n+1) = (1/2:ℝ)^(n+1) * f (n+1) := rfl
    linarith

theorem geo (n : ℕ) : ∑ k ∈ Finset.range n, (1/2:ℝ)^(k+1) = 1 - (1/2:ℝ)^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, pow_succ]
    ring

theorem lift_exists {Y : Type*} [Fintype Y] (A : Y ≃ Y) (ν : Y → ℝ) (hν0 : ∀ y, 0 ≤ ν y)
    (hν1 : ∑ y, ν y = 1) :
    ∃ p : Y → ℝ, (∀ y, 0 ≤ p y) ∧ ∑ y, p y = 1 ∧ ∀ y, 2 * p y = p (A.symm y) + ν y := by
  classical
  obtain ⟨σ, hσ⟩ : ∃ σ : Equiv.Perm Y, σ = A.symm := ⟨_, rfl⟩
  obtain ⟨N, hNpos, hN⟩ : ∃ N : ℕ, 0 < N ∧ σ ^ N = 1 :=
    ⟨orderOf σ, orderOf_pos σ, pow_orderOf_eq_one σ⟩
  obtain ⟨c, hc⟩ : ∃ c : ℝ, c = 1 - (1/2:ℝ)^N := ⟨_, rfl⟩
  have hlt : (1/2:ℝ)^N < 1 := by
    first
      | exact pow_lt_one₀ (by norm_num) (by norm_num) hNpos.ne'
      | exact pow_lt_one (by norm_num) (by norm_num) hNpos.ne'
  have hcpos : 0 < c := by rw [hc]; linarith
  obtain ⟨S, hSdef⟩ : ∃ S : Y → ℝ, ∀ y, S y = ∑ k ∈ Finset.range N, (1/2:ℝ)^(k+1) * ν ((σ^k) y) :=
    ⟨_, fun _ => rfl⟩
  have hS : ∀ y, 2 * S y = S (σ y) + c * ν y := by
    intro y
    have e1 : 2 * S y = ∑ k ∈ Finset.range N, (1/2:ℝ)^k * ν ((σ^k) y) := by
      rw [hSdef, Finset.mul_sum]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      rw [pow_succ]; ring
    have e2 : S (σ y) = ∑ k ∈ Finset.range N, (1/2:ℝ)^(k+1) * ν ((σ^(k+1)) y) := by
      rw [hSdef]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      rw [pow_succ σ k, Equiv.Perm.mul_apply]
    have t : ∑ k ∈ Finset.range N, (1/2:ℝ)^k * ν ((σ^k) y)
        - ∑ k ∈ Finset.range N, (1/2:ℝ)^(k+1) * ν ((σ^(k+1)) y)
        = ν ((σ^0) y) - (1/2:ℝ)^N * ν ((σ^N) y) :=
      tele (fun k => ν ((σ^k) y)) N
    rw [hN, pow_zero] at t
    simp only [Equiv.Perm.coe_one, id_eq] at t
    have e3 : c * ν y = ν y - (1/2:ℝ)^N * ν y := by rw [hc]; ring
    rw [e1, e2]
    linarith
  have hnn : ∀ y, 0 ≤ S y := by
    intro y
    rw [hSdef]
    exact Finset.sum_nonneg (fun k _ => mul_nonneg (by positivity) (hν0 _))
  have hsumS : ∑ y, S y = c := by
    have : ∑ y, S y = ∑ k ∈ Finset.range N, (1/2:ℝ)^(k+1) := by
      simp only [hSdef]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl (fun k _ => ?_)
      rw [← Finset.mul_sum, Equiv.sum_comp (σ^k) ν, hν1, mul_one]
    rw [this, geo, hc]
  refine ⟨fun y => S y / c, fun y => div_nonneg (hnn y) hcpos.le, ?_, ?_⟩
  · simp only
    rw [← Finset.sum_div, hsumS, div_self hcpos.ne']
  · intro y
    simp only
    rw [← hσ]
    have := hS y
    field_simp
    first | linarith | nlinarith

theorem step_exists {Y Z : Type*} [Fintype Y] [Fintype Z] [DecidableEq Y] [DecidableEq Z]
    (ρ : Y → Z) (β : Z → Y) (A' : Y ≃ Y) (A : Z ≃ Z) (B : Z → Z)
    (hA : ∀ y, ρ (A' y) = A (ρ y)) (hρβ : ∀ z, ρ (β z) = B z)
    (π : Z → ℝ) (hπ0 : ∀ z, 0 ≤ π z) (hπ1 : ∑ z, π z = 1)
    (hπ : ∀ h : Z → ℝ, ∑ x, π x * ((h (A x) + h (B x)) / 2) = ∑ x, π x * h x) :
    ∃ p : Y → ℝ, (∀ y, 0 ≤ p y) ∧ ∑ y, p y = 1 ∧
      ∀ h : Y → ℝ, ∑ x, p x * ((h (A' x) + h (β (ρ x))) / 2) = ∑ x, p x * h x := by
  obtain ⟨ν, hν⟩ : ∃ ν : Y → ℝ, ∀ y, ν y = ∑ z ∈ Finset.univ.filter (fun z => β z = y), π z :=
    ⟨_, fun _ => rfl⟩
  have hν0 : ∀ y, 0 ≤ ν y := fun y => by
    rw [hν]; exact Finset.sum_nonneg (fun z _ => hπ0 z)
  have hν1 : ∑ y, ν y = 1 := by
    rw [← hπ1]
    simp only [hν]
    exact Finset.sum_fiberwise Finset.univ β π
  obtain ⟨p, hp0, hp1, hp⟩ := lift_exists A' ν hν0 hν1
  obtain ⟨q, hqdef⟩ : ∃ q : Z → ℝ, ∀ z, q z = ∑ y ∈ Finset.univ.filter (fun y => ρ y = z), p y :=
    ⟨_, fun _ => rfl⟩
  have hw : ∀ h : Y → ℝ, 2 * ∑ y, p y * h y = ∑ y, p y * h (A' y) + ∑ y, ν y * h y := by
    intro h
    have e : ∑ y, p (A'.symm y) * h y = ∑ y, p y * h (A' y) := by
      have := Equiv.sum_comp A' (fun y => p (A'.symm y) * h y)
      simpa using this.symm
    calc 2 * ∑ y, p y * h y = ∑ y, (2 * p y) * h y := by
          rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun y _ => by ring)
      _ = ∑ y, (p (A'.symm y) + ν y) * h y :=
          Finset.sum_congr rfl (fun y _ => by rw [hp y])
      _ = ∑ y, p (A'.symm y) * h y + ∑ y, ν y * h y := by
          rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl (fun y _ => by ring)
      _ = _ := by rw [e]
  have hd : ∀ h : Z → ℝ, 2 * ∑ z, (q z - π z) * h z = ∑ z, (q z - π z) * h (A z) := by
    intro h
    have Q1 : ∑ z, q z * h z = ∑ y, p y * h (ρ y) := by
      simp only [hqdef]; exact pushforward_sum ρ p h
    have Q2 : ∑ z, q z * h (A z) = ∑ y, p y * h (A (ρ y)) := by
      simp only [hqdef]; exact pushforward_sum ρ p (fun z => h (A z))
    have N1 : ∑ y, ν y * h (ρ y) = ∑ z, π z * h (B z) :=
      calc ∑ y, ν y * h (ρ y)
          = ∑ y, (∑ z ∈ Finset.univ.filter (fun z => β z = y), π z) * h (ρ y) :=
            Finset.sum_congr rfl (fun y _ => by rw [hν y])
        _ = ∑ z, π z * h (ρ (β z)) := pushforward_sum β π (fun y => h (ρ y))
        _ = ∑ z, π z * h (B z) := Finset.sum_congr rfl (fun z _ => by rw [hρβ z])
    have W : 2 * ∑ y, p y * h (ρ y) = ∑ y, p y * h (ρ (A' y)) + ∑ y, ν y * h (ρ y) :=
      hw (fun y => h (ρ y))
    have R : ∑ y, p y * h (ρ (A' y)) = ∑ y, p y * h (A (ρ y)) :=
      Finset.sum_congr rfl (fun y _ => by rw [hA y])
    have S2 : 2 * ∑ z, π z * h z = ∑ z, π z * h (A z) + ∑ z, π z * h (B z) := by
      rw [← hπ h, Finset.mul_sum, ← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl (fun z _ => by ring)
    have D1 : ∑ z, (q z - π z) * h z = ∑ z, q z * h z - ∑ z, π z * h z := by
      simp only [sub_mul, Finset.sum_sub_distrib]
    have D2 : ∑ z, (q z - π z) * h (A z) = ∑ z, q z * h (A z) - ∑ z, π z * h (A z) := by
      simp only [sub_mul, Finset.sum_sub_distrib]
    rw [D1, D2]
    linarith
  have h0 : (fun z => q z - π z) = 0 :=
    halving_zero A (fun z => q z - π z) (d_pointwise A (fun z => q z - π z) hd)
  have hq : ∀ z, q z = π z := fun z => sub_eq_zero.mp (by simpa using congrFun h0 z)
  refine ⟨p, hp0, hp1, fun h => ?_⟩
  have P1 : ∑ z, q z * h (β z) = ∑ x, p x * h (β (ρ x)) := by
    simp only [hqdef]; exact pushforward_sum ρ p (fun z => h (β z))
  have P2 : ∑ y, ν y * h y = ∑ z, π z * h (β z) :=
    calc ∑ y, ν y * h y
        = ∑ y, (∑ z ∈ Finset.univ.filter (fun z => β z = y), π z) * h y :=
          Finset.sum_congr rfl (fun y _ => by rw [hν y])
      _ = ∑ z, π z * h (β z) := pushforward_sum β π h
  have P3 : ∑ z, q z * h (β z) = ∑ z, π z * h (β z) :=
    Finset.sum_congr rfl (fun z _ => by rw [hq z])
  have s2 := hw h
  have sp : ∑ x, p x * ((h (A' x) + h (β (ρ x))) / 2)
      = (∑ x, p x * h (A' x) + ∑ x, p x * h (β (ρ x))) / 2 := by
    rw [← Finset.sum_add_distrib, Finset.sum_div]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  rw [sp]
  linarith

theorem tower_exists {X : ℕ → Type*} [∀ m, Fintype (X m)] [∀ m, DecidableEq (X m)]
    (ρ : ∀ m, X (m + 1) → X m) (A : ∀ m, X m ≃ X m) (B : ∀ m, X m → X m)
    (β : ∀ m, X m → X (m + 1))
    (hA : ∀ m y, ρ m (A (m + 1) y) = A m (ρ m y))
    (hρβ : ∀ m z, ρ m (β m z) = B m z)
    (hfac : ∀ m y, B (m + 1) y = β m (ρ m y))
    (h0 : Subsingleton (X 0)) (hne : Nonempty (X 0)) :
    ∀ m : ℕ, ∃ π : X m → ℝ, (∀ x, 0 ≤ π x) ∧ ∑ x, π x = 1 ∧
      ∀ h : X m → ℝ, ∑ x, π x * ((h (A m x) + h (B m x)) / 2) = ∑ x, π x * h x := by
  intro m
  induction m with
  | zero =>
    obtain ⟨x0⟩ := hne
    refine ⟨fun _ => 1, fun _ => zero_le_one, ?_, ?_⟩
    · exact Fintype.sum_subsingleton (fun _ => (1:ℝ)) x0
    · intro h
      refine Finset.sum_congr rfl (fun x _ => ?_)
      rw [Subsingleton.elim (A 0 x) x, Subsingleton.elim (B 0 x) x]
      ring
  | succ m ih =>
    obtain ⟨π, hπ0, hπ1, hπ⟩ := ih
    obtain ⟨p, hp0, hp1, hp⟩ :=
      step_exists (ρ m) (β m) (A (m + 1)) (A m) (B m) (hA m) (hρβ m) π hπ0 hπ1 hπ
    refine ⟨p, hp0, hp1, fun h => ?_⟩
    have e : ∀ x, B (m + 1) x = β m (ρ m x) := hfac m
    simpa only [e] using hp h

end RamanujanJordan.StationaryExistence
