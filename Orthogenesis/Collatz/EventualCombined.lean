import Orthogenesis.Collatz.EventualPeriodic

/-! A single integer divisibility condition for an eventually periodic
prefix and nonempty cycle word. No claim of global periodicity. -/
namespace ShortcutSelection

theorem period_denominator_coprime (u w : List Bool) (hw : 0 < w.length) :
    IsCoprime ((2 : ℤ) ^ w.length - 3 ^ odd w) ((2 : ℤ) ^ u.length) ∧
      (2 : ℤ) ^ w.length - 3 ^ odd w ≠ 0 := by
  obtain ⟨e, he⟩ := dvd_pow_self (2 : ℤ) (Nat.ne_of_gt hw)
  obtain ⟨o, ho⟩ : Odd ((3 : ℤ) ^ odd w) := Odd.pow (by decide)
  have hc : IsCoprime (2 : ℤ) (2 ^ w.length - 3 ^ odd w) :=
    ⟨o + 1 - e, 1, by rw [he, ho]; ring⟩
  refine ⟨(IsCoprime.pow_left hc).symm, ?_⟩
  intro h
  rw [he, ho] at h
  omega

theorem eventual_combined_iff (u w : List Bool) (hw : 0 < w.length) :
    (∃ x y : ℤ, (itin u.length x = u ∧ Tn u.length x = y) ∧
      (itin w.length y = w ∧ Tn w.length y = y)) ↔
      ((3 : ℤ) ^ odd u * (2 ^ w.length - 3 ^ odd w)) ∣
      (2 ^ u.length * off w - off u * (2 ^ w.length - 3 ^ odd w)) := by
  rw [eventually_periodic_word_iff]
  let U : ℤ := 2 ^ u.length
  let A : ℤ := 3 ^ odd u
  let D : ℤ := off u
  let E : ℤ := off w
  let q : ℤ := 2 ^ w.length - 3 ^ odd w
  change (∃ y : ℤ, q * y = E ∧ A ∣ U * y - D) ↔ A * q ∣ U * E - D * q
  obtain ⟨hc, hq⟩ := period_denominator_coprime u w hw
  change IsCoprime q U at hc
  change q ≠ 0 at hq
  constructor
  · rintro ⟨y, hy, x, hx⟩
    refine ⟨x, ?_⟩
    calc
      U * E - D * q = U * (q * y) - D * q := by rw [hy]
      _ = q * (U * y - D) := by ring
      _ = q * (A * x) := by rw [hx]
      _ = (A * q) * x := by ring
  · rintro ⟨x, hx⟩
    have hd : q ∣ U * E := by
      refine ⟨A * x + D, ?_⟩
      calc
        U * E = (U * E - D * q) + D * q := by ring
        _ = (A * q) * x + D * q := by rw [hx]
        _ = q * (A * x + D) := by ring
    obtain ⟨y, hy⟩ := hc.dvd_of_dvd_mul_left hd
    refine ⟨y, hy.symm, ⟨x, ?_⟩⟩
    apply mul_left_cancel₀ hq
    calc
      q * (U * y - D) = U * (q * y) - D * q := by ring
      _ = U * E - D * q := by rw [← hy]
      _ = (A * q) * x := hx
      _ = q * (A * x) := by ring

end ShortcutSelection
