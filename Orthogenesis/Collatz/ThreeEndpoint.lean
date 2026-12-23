import Orthogenesis.Collatz.ShortcutSelection

/-!
# Multiples of three: exact finite-trajectory obstruction

An integer reaches a multiple of three after n shortcut steps precisely
when its starting value is divisible by 3 * 2^n. This is deterministic
and does not use population stationarity or a convergence assumption.
-/

namespace ShortcutSelection

theorem three_dvd_Tn_iff (n : ℕ) (x : ℤ) :
    (3 : ℤ) ∣ Tn n x ↔ (3 * (2 : ℤ) ^ n) ∣ x := by
  induction n generalizing x with
  | zero => simp [Tn]
  | succ n ih =>
    rw [Tn, ih]
    constructor
    · rintro ⟨z, hz⟩
      have hd : (3 : ℤ) ∣ T x := ⟨2 ^ n * z, by rw [hz]; ring⟩
      rcases Int.emod_two_eq_zero_or_one x with hx | hx
      · refine ⟨z, ?_⟩
        calc
          x = 2 * T x := (T_even hx).symm
          _ = (3 * (2 : ℤ) ^ (n + 1)) * z := by rw [hz, pow_succ]; ring
      · obtain ⟨r, hr⟩ := hd
        have ho := T_odd hx
        omega
    · rintro ⟨z, hz⟩
      have hx : x = 2 * (3 * (2 : ℤ) ^ n * z) := by rw [hz, pow_succ]; ring
      have he : x % 2 = 0 := by omega
      refine ⟨z, ?_⟩
      apply mul_left_cancel₀ (by norm_num : (2 : ℤ) ≠ 0)
      rw [T_even he, hx]

/-- In any consecutive 2^n-start window, at most one endpoint is a
multiple of three. The result includes negative starts and n=0. -/
theorem three_endpoint_unique (N : ℤ) (n : ℕ) (x y : ℤ)
    (hx : x ∈ Finset.Ico N (N + 2 ^ n))
    (hy : y ∈ Finset.Ico N (N + 2 ^ n))
    (h3x : (3 : ℤ) ∣ Tn n x) (h3y : (3 : ℤ) ∣ Tn n y) : x = y := by
  have hd := dvd_sub ((three_dvd_Tn_iff n x).1 h3x) ((three_dvd_Tn_iff n y).1 h3y)
  have hx' := Finset.mem_Ico.1 hx
  have hy' := Finset.mem_Ico.1 hy
  have hp : (0 : ℤ) < 2 ^ n := by positivity
  have hz : x - y = 0 := Int.eq_zero_of_abs_lt_dvd hd (by
    rw [abs_lt]; constructor <;> linarith [hx'.1, hx'.2, hy'.1, hy'.2])
  omega

end ShortcutSelection
