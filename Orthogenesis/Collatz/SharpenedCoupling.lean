import Orthogenesis.Collatz.ShortcutSelection

/-!
# Sharper finite-block coupling (C2)

The residual disagreement is the weight outside the fibre of reduction modulo
3^(a-b), where b counts the odd letters. We use the actual pushforward weight;
identification with a separately specified stationary law requires marginal
consistency. The bound itself needs no enclosure constants.
-/

open scoped BigOperators
namespace ShortcutSelection

/-- Reduction to the modulus remaining after b odd letters. -/
def reduceOdd (a b : ℕ) : ZMod (3 ^ a) →+* ZMod (3 ^ (a - b)) :=
  ZMod.castHom (Nat.pow_dvd_pow 3 (Nat.sub_le a b)) _

/-- Cancelling the nonzero power of three in an integer divisibility
statement identifies the kernel of the reduction. -/
theorem three_mul_eq_zero_iff_reduce {a b : ℕ} (hb : b ≤ a)
    (z : ZMod (3 ^ a)) :
    (3 : ZMod (3 ^ a)) ^ b * z = 0 ↔ reduceOdd a b z = 0 := by
  obtain ⟨j, rfl⟩ := (ZMod.intCast_surjective (n := 3 ^ a)) z
  have hc :
      (3 : ZMod (3 ^ a)) ^ b * (j : ZMod (3 ^ a)) =
        (((3 : ℤ) ^ b * j : ℤ) : ZMod (3 ^ a)) := by
    push_cast <;> rfl
  rw [hc, ZMod.intCast_zmod_eq_zero_iff_dvd, map_intCast,
    ZMod.intCast_zmod_eq_zero_iff_dvd]
  push_cast
  have hp : (3 : ℤ) ^ a = 3 ^ b * 3 ^ (a - b) := by
    rw [← pow_add, Nat.add_sub_of_le hb]
  rw [hp]
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have hn : (3 : ℤ) ^ b ≠ 0 := by positivity
    apply mul_left_cancel₀ hn
    simpa only [mul_assoc] using hk
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    rw [hk, mul_assoc]

/-- The common-word endpoints agree precisely in the remaining congruence
class, while b ≤ a. Multiplication by the inverse of two is invertible. -/
theorem common_word_agree_iff {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1)
    (w : List Bool) (hb : odd w ≤ a) (u v : ZMod (3 ^ a)) :
    Phi h w u = Phi h w v ↔
      reduceOdd a (odd w) u = reduceOdd a (odd w) v := by
  have hu : (2 : ZMod (3 ^ a)) ^ w.length * h ^ w.length = 1 := by
    rw [← mul_pow, hh, one_pow]
  have he :
      Phi h w u = Phi h w v ↔ (3 : ZMod (3 ^ a)) ^ odd w * (u - v) = 0 := by
    constructor
    · intro e
      have ez : h ^ w.length * ((3 : ZMod (3 ^ a)) ^ odd w * (u - v)) = 0 := by
        rw [← mul_assoc, ← Phi_sub h w u v, e, sub_self]
      calc (3 : ZMod (3 ^ a)) ^ odd w * (u - v)
          = (2 : ZMod (3 ^ a)) ^ w.length *
              (h ^ w.length * ((3 : ZMod (3 ^ a)) ^ odd w * (u - v))) := by
                rw [← mul_assoc, hu, one_mul]
        _ = 0 := by rw [ez, mul_zero]
    · intro e
      apply sub_eq_zero.mp
      rw [Phi_sub, mul_assoc, e, mul_zero]
  rw [he, three_mul_eq_zero_iff_reduce hb, map_sub, sub_eq_zero]

/-- Pushforward of the supplied weights to the actual reduced modulus.
No stationarity or separate marginal-consistency assumption is concealed
in this definition. -/
noncomputable def marginalWeight {a : ℕ} (π : ZMod (3 ^ a) → ℝ)
    (b : ℕ) (z : ZMod (3 ^ (a - b))) : ℝ :=
  ∑ y, if reduceOdd a b y = z then π y else 0

/-- Exact common-word disagreement probability. For a word with at least a
odd branches the endpoints always coalesce. Otherwise the agreement mass
is the weight of the remaining congruence class. -/
theorem coupling_disagreement_eq {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1)
    (π : ZMod (3 ^ a) → ℝ) (hπ1 : ∑ y, π y = 1)
    (w : List Bool) (x : ZMod (3 ^ a)) :
    (∑ y, π y * (if Phi h w x = Phi h w y then (0 : ℝ) else 1)) =
      if odd w < a then 1 - marginalWeight π (odd w) (reduceOdd a (odd w) x)
      else 0 := by
  classical
  by_cases hb : odd w < a
  · rw [if_pos hb]
    calc
      _ = ∑ y, (π y - if reduceOdd a (odd w) y = reduceOdd a (odd w) x then π y else 0) := by
        apply Finset.sum_congr rfl
        intro y _
        by_cases hr : reduceOdd a (odd w) y = reduceOdd a (odd w) x
        · have hp := (common_word_agree_iff h hh w hb.le x y).2 hr.symm
          simp [hp, hr]
        · have hp : Phi h w x ≠ Phi h w y :=
            fun e => hr ((common_word_agree_iff h hh w hb.le x y).1 e).symm
          simp [hp, hr]
      _ = _ := by simp only [Finset.sum_sub_distrib, hπ1, marginalWeight]
  · rw [if_neg hb]
    apply Finset.sum_eq_zero
    intro y _
    rw [Phi_eq_of_odd_ge h w (by omega) x y]
    simp

/-- Sharpened finite-window bound, valid for every stationary probability
weight and every [0,1]-valued test. The individual summands are exact
disagreement probabilities; the inequality is the coupling inequality. -/
theorem block_tv_sharp {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1)
    (π : ZMod (3 ^ a) → ℝ)
    (hπ0 : ∀ y, 0 ≤ π y) (hπ1 : ∑ y, π y = 1)
    (hπ : ∀ g : ZMod (3 ^ a) → ℝ,
      ∑ y, π y * ((g (stp h false y) + g (stp h true y)) / 2) = ∑ y, π y * g y)
    (g : ZMod (3 ^ a) → ℝ) (hg0 : ∀ y, 0 ≤ g y) (hg1 : ∀ y, g y ≤ 1)
    (N : ℤ) (n : ℕ) :
    |(1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), g (((Tn n x : ℤ)) : ZMod (3 ^ a))
      - ∑ y, π y * g y|
    ≤ (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
      (if odd (itin n x) < a then
        1 - marginalWeight π (odd (itin n x))
          (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
       else 0) := by
  classical
  set H : List Bool → ℝ := fun w => ∑ y, π y * g (Phi h w y) with hH
  have hπg : ∑ y, π y * g y =
      (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), H (itin n x) := by
    rw [stat_iter h π hπ n g, window_sum, wsum_eq_sum]
  have hpt : ∀ x : ℤ, |g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x)|
      ≤ if odd (itin n x) < a then
        1 - marginalWeight π (odd (itin n x))
          (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
        else 0 := by
    intro x
    have hE : g (((Tn n x : ℤ)) : ZMod (3 ^ a))
        = ∑ y, π y * g (Phi h (itin n x) (x : ZMod (3 ^ a))) := by
      rw [cast_Tn h hh, ← Finset.sum_mul, hπ1, one_mul]
    have hdiff :
        ∑ y, π y * g (Phi h (itin n x) (x : ZMod (3 ^ a))) - H (itin n x) =
          ∑ y, π y * (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y)) := by
      simp only [hH, mul_sub, Finset.sum_sub_distrib]
    rw [hE, hdiff, ← coupling_disagreement_eq h hh π hπ1 (itin n x) (x : ZMod (3 ^ a))]
    calc
      |∑ y, π y *
          (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y))|
        ≤ ∑ y, |π y *
          (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y))| :=
            Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ y, π y *
          (if Phi h (itin n x) (x : ZMod (3 ^ a)) = Phi h (itin n x) y
            then (0 : ℝ) else 1) := by
        apply Finset.sum_le_sum
        intro y _
        rw [abs_mul, abs_of_nonneg (hπ0 y)]
        apply mul_le_mul_of_nonneg_left _ (hπ0 y)
        by_cases e : Phi h (itin n x) (x : ZMod (3 ^ a)) = Phi h (itin n x) y
        · simp [e]
        · rw [if_neg e, abs_le]
          constructor <;> linarith [hg0 (Phi h (itin n x) (x : ZMod (3 ^ a))),
            hg1 (Phi h (itin n x) (x : ZMod (3 ^ a))),
            hg0 (Phi h (itin n x) y), hg1 (Phi h (itin n x) y)]
  rw [hπg, ← mul_sub, abs_mul, ← Finset.sum_sub_distrib]
  have h2n : (0 : ℝ) < 1 / 2 ^ n := by positivity
  rw [abs_of_pos h2n]
  apply mul_le_mul_of_nonneg_left _ h2n.le
  calc
    |∑ x ∈ Finset.Ico N (N + 2 ^ n),
        (g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x))|
      ≤ ∑ x ∈ Finset.Ico N (N + 2 ^ n),
          |g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x)| :=
            Finset.abs_sum_le_sum_abs _ _
    _ ≤ _ := Finset.sum_le_sum (fun x _ => hpt x)

end ShortcutSelection
