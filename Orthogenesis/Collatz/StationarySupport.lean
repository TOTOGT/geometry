import Orthogenesis.Collatz.NamedPiLawBridge

/-! Support obstruction and sharpened frequency consequences.
No assumption about the private enclosure proofs is used in the support
theorem or the unconditional frequency inequality. -/
open scoped BigOperators
namespace ShortcutSelection
open RamanujanJordan.CollatzTower RamanujanJordan.RateSandwich

/-- Nonnegative observable whose expectation is halved at each step
vanishes on the support of a stationary nonnegative weight. -/
theorem stationary_halved_zero {X : Type*} [Fintype X]
    (p g : X → ℝ) (A B : X → X)
    (hp0 : ∀ x, 0 ≤ p x) (hg0 : ∀ x, 0 ≤ g x)
    (hA : ∀ x, g (A x) = g x) (hB : ∀ x, g (B x) = 0)
    (hstat : ∑ x, p x * ((g (A x) + g (B x)) / 2) = ∑ x, p x * g x)
    (x : X) : p x * g x = 0 := by
  classical
  have he : (∑ y, p y * ((g (A y) + g (B y)) / 2)) =
      (∑ y, p y * g y) / 2 := by
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl
    intro y _
    rw [hA, hB, add_zero]
    ring
  rw [he] at hstat
  have hz : (∑ y, p y * g y) = 0 := by linarith
  have hx : p x * g x ≤ ∑ y, p y * g y :=
    Finset.single_le_sum (f := fun y => p y * g y)
      (fun y _ => mul_nonneg (hp0 y) (hg0 y)) (Finset.mem_univ x)
  exact le_antisymm (hz ▸ hx) (mul_nonneg (hp0 x) (hg0 x))

/-- Reduction modulo 3 at any positive tower level. -/
def modThree (a : ℕ) (ha : 1 ≤ a) : ZMod (3 ^ a) →+* ZMod 3 :=
  ZMod.castHom (show (3 : ℕ) ∣ 3 ^ a from by
    have h : (3 : ℕ) ^ 1 ∣ 3 ^ a := pow_dvd_pow 3 ha
    rw [pow_one] at h
    exact h) (ZMod 3)

/-- In the named stationary law, multiples of three have zero mass. -/
theorem piLaw_zero_mod_three (a : ℕ) (ha : 1 ≤ a) (x : ZMod (3 ^ a))
    (hx : modThree a ha x = 0) : piLaw a x = 0 := by
  classical
  let f := modThree a ha
  let g : ZMod (3 ^ a) → ℝ := fun y => if f y = 0 then 1 else 0
  have hf2 : f (2 : ZMod (3 ^ a)) = (2 : ZMod 3) := by
    change f (↑(2 : ℕ)) = ↑(2 : ℕ)
    exact map_natCast f 2
  have hf3 : f (3 : ZMod (3 ^ a)) = (0 : ZMod 3) := by
    change f (↑(3 : ℕ)) = 0
    rw [map_natCast]
    decide
  have hh : (2 : ZMod 3) * f (half a) = 1 := by
    rw [← hf2, ← map_mul, half_spec, map_one]
  have hn : f (half a) ≠ 0 := by
    intro h
    rw [h, mul_zero] at hh
    exact (by decide : (0 : ZMod 3) ≠ 1) hh
  have hA (y : ZMod (3 ^ a)) : f (stp (half a) false y) = 0 ↔ f y = 0 := by
    simp only [stp, Bool.false_eq_true, if_false, map_mul]
    constructor
    · intro h
      calc f y = ((2 : ZMod 3) * f (half a)) * f y := by rw [hh, one_mul]
        _ = 2 * (f (half a) * f y) := by ring
        _ = 0 := by rw [h, mul_zero]
    · intro h
      rw [h, mul_zero]
  have hB (y : ZMod (3 ^ a)) : f (stp (half a) true y) ≠ 0 := by
    simpa [stp, map_mul, map_add, hf3, map_one] using hn
  have hz := stationary_halved_zero (piLaw a) g
    (stp (half a) false) (stp (half a) true) (piLaw_nonneg a)
    (fun y => by simp only [g]; split_ifs <;> norm_num)
    (fun y => by simp only [g, hA y])
    (fun y => by simp [g, hB y])
    (piLaw_stp_stationary a g) x
  have hx' : f x = 0 := hx
  simpa [g, hx'] using hz

noncomputable def piSharpError (a : ℕ) (N : ℤ) (n : ℕ) : ℝ :=
  (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
    if odd (itin n x) < a then
      1 - piLaw (a - odd (itin n x)) (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
    else 0

noncomputable def piWindowFreq (a : ℕ) (z : ZMod (3 ^ a)) (N : ℤ) (n : ℕ) : ℝ :=
  (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
    if (((Tn n x : ℤ)) : ZMod (3 ^ a)) = z then 1 else 0

theorem piWindowFreq_abs_le_sharp (a : ℕ) (z : ZMod (3 ^ a)) (N : ℤ) (n : ℕ) :
    |piWindowFreq a z N n - piLaw a z| ≤ piSharpError a N n := by
  classical
  have h := block_tv_sharp_piLaw a (fun y => if y = z then (1 : ℝ) else 0)
    (fun y => by split_ifs <;> norm_num) (fun y => by split_ifs <;> norm_num) N n
  simpa [piWindowFreq, piSharpError] using h

/-- The chapter enclosure enters only as the explicit upper-bound premise.
The residual error is the sharper C2 term, not the binomial tail. -/
theorem piWindowFreq_le_sharp_enclosure
    (hC : ∀ a : ℕ, 2 ^ a * Mmax a ≤ (1497 / 1000 : ℝ))
    (a : ℕ) (z : ZMod (3 ^ a)) (N : ℤ) (n : ℕ) :
    piWindowFreq a z N n ≤ (1497 / 1000) * (1 / 2) ^ a + piSharpError a N n := by
  have h1 := (abs_le.1 (piWindowFreq_abs_le_sharp a z N n)).2
  have h2 := le_Mmax a z
  have hp : (0 : ℝ) ≤ (1 / 2) ^ a := by positivity
  have he : (2 : ℝ) ^ a * (1 / 2) ^ a = 1 := by rw [← mul_pow]; norm_num
  have h3 : Mmax a ≤ (1497 / 1000 : ℝ) * (1 / 2) ^ a := by
    calc
      Mmax a = (2 ^ a * Mmax a) * (1 / 2) ^ a := by
        rw [mul_comm ((2 : ℝ) ^ a), mul_assoc, he, mul_one]
      _ ≤ _ := mul_le_mul_of_nonneg_right (hC a) hp
  linarith

end ShortcutSelection
