import Candidate
namespace Profile
noncomputable def idx (b x : ℝ) := Real.log x / Real.log b
noncomputable def gain (b x : ℝ) := Real.exp (-(idx b x) * Real.log b)
noncomputable def power (x β : ℝ) := Real.exp (β * Real.log x)
noncomputable def ratio (b x β ρ : ℝ) :=
  (ρ * power x β * gain b x) / (ρ * x⁻¹)

theorem index_neg {b x : ℝ} (hb : 1 < b) (hx : 0 < x) (hi : x < 1) :
    idx b x < 0 :=
  div_neg_of_neg_of_pos (Real.log_neg hx hi) (Real.log_pos hb)

theorem gain_exact {b x : ℝ} (hb : 1 < b) (hx : 0 < x) :
    gain b x = x⁻¹ := by
  unfold gain idx
  rw [neg_mul, div_mul_cancel₀ _ (Real.log_pos hb).ne', Real.exp_neg, Real.exp_log hx]

theorem L6 {b x : ℝ} (hb : 1 < b) (hx : 0 < x) (hi : x < 1) :
    1 < gain b x := by
  unfold gain
  rw [← Real.exp_zero, Real.exp_lt_exp]
  exact mul_pos (neg_pos.mpr (index_neg hb hx hi)) (Real.log_pos hb)

theorem L7 : gain NuclearPhysicsB.η (1/3) = 3 := by
  rw [gain_exact NuclearPhysicsB.η_gt_one (by norm_num : (0:ℝ) < 1/3)]
  norm_num

theorem ratio_eq {b x ρ : ℝ} (hb : 1 < b) (hx : 0 < x) (hr : 0 < ρ) (β : ℝ) :
    ratio b x β ρ = power x β := by
  unfold ratio
  rw [gain_exact hb hx]
  exact (div_eq_iff (mul_pos hr (inv_pos.mpr hx)).ne').2 (by ring)

theorem ratio_lt_one {b x β ρ : ℝ} (hb : 1 < b) (hx : 0 < x)
    (hi : x < 1) (hr : 0 < ρ) (hp : 0 < β) : ratio b x β ρ < 1 := by
  rw [ratio_eq hb hx hr]
  exact Real.exp_lt_one_iff.mpr (mul_neg_of_pos_of_neg hp (Real.log_neg hx hi))

theorem ratio_increasing {b x y β ρ : ℝ} (hb : 1 < b) (hx : 0 < x)
    (h : x < y) (hr : 0 < ρ) (hp : 0 < β) : ratio b x β ρ < ratio b y β ρ := by
  rw [ratio_eq hb hx hr, ratio_eq hb (hx.trans h) hr]
  exact Real.exp_lt_exp.mpr (mul_lt_mul_of_pos_left (Real.log_lt_log hx h) hp)

#print axioms index_neg
#print axioms gain_exact
#print axioms L6
#print axioms L7
#print axioms ratio_eq
#print axioms ratio_lt_one
#print axioms ratio_increasing
end Profile
