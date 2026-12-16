/- AlgebraicBound: the per-mode algebra behind the decoder upper bound in
   "The Geometry of Information Loss" (Book VI), section "The best possible decoder".
   Written for Lean 4.32.0 / Mathlib 81a5d257c8e4 (the PhaseGeneral pin).
   STATUS: written, NOT compiled by its author (no Lean available in the authoring environment).
   Do not treat as kernel-checked until a receipt exists.

   Variable mapping (reconstructed by the translator, NOT stated in the chapter; reviewer must confirm):
     per mode j:  A = alpha * a_j,  B = beta / epsilon^2,  s = sigma_j,  d = A + B*s^2 = alpha*a_j + beta*b_j,
     x = source coefficient x_j,  eta = noise coefficient,  y = s*x + eta,
     decoder  xhat = B*s*y / d  (= beta*sigma_j*y / (epsilon^2 * d_j)).                              -/
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.FieldSimp
import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Analysis.Normed.Module.Basic

namespace InfoLoss

def dd (A B s : ℝ) : ℝ := A + B * s ^ 2

noncomputable def decoder (A B s x η : ℝ) : ℝ := B * s * (s * x + η) / dd A B s

/-- the book's algebraic identity -/
theorem identity (A B s x η : ℝ) :
    dd A B s * (A * x ^ 2 + B * η ^ 2) - (A * x - B * s * η) ^ 2 = A * B * (s * x + η) ^ 2 := by
  unfold dd; ring

theorem identity_nonneg (A B s x η : ℝ) (hA : 0 ≤ A) (hB : 0 ≤ B) :
    0 ≤ dd A B s * (A * x ^ 2 + B * η ^ 2) - (A * x - B * s * η) ^ 2 := by
  rw [identity]; positivity

/-- decoder error in closed form -/
theorem decoder_error (A B s x η : ℝ) (hd : dd A B s ≠ 0) :
    decoder A B s x η - x = (B * s * η - A * x) / dd A B s := by
  unfold decoder
  have h : dd A B s = A + B * s ^ 2 := rfl
  field_simp
  rw [h]; ring

/-- per-mode error bound: err^2 <= (A x^2 + B eta^2) / d -/
theorem err_sq_le (A B s x η : ℝ) (hA : 0 ≤ A) (hB : 0 ≤ B) (hd : 0 < dd A B s) :
    (decoder A B s x η - x) ^ 2 ≤ (A * x ^ 2 + B * η ^ 2) / dd A B s := by
  rw [decoder_error A B s x η hd.ne', div_pow, div_le_div_iff₀ (pow_pos hd 2) hd]
  have hN : (B * s * η - A * x) ^ 2 = dd A B s * (A * x ^ 2 + B * η ^ 2) - A * B * (s * x + η) ^ 2 := by
    unfold dd; ring
  have hP : 0 ≤ A * B * (s * x + η) ^ 2 := by positivity
  rw [hN]
  nlinarith [mul_nonneg hd.le hP]

/-- with dual feasibility d >= 1 the per-mode bound loses the division -/
theorem err_sq_le_of_one_le (A B s x η : ℝ) (hA : 0 ≤ A) (hB : 0 ≤ B) (h1 : 1 ≤ dd A B s) :
    (decoder A B s x η - x) ^ 2 ≤ A * x ^ 2 + B * η ^ 2 := by
  have hd : 0 < dd A B s := by linarith
  have hQ : 0 ≤ A * x ^ 2 + B * η ^ 2 := by positivity
  calc (decoder A B s x η - x) ^ 2 ≤ (A * x ^ 2 + B * η ^ 2) / dd A B s := err_sq_le A B s x η hA hB hd
    _ ≤ A * x ^ 2 + B * η ^ 2 := by
        rw [div_le_iff₀ hd]; nlinarith [mul_nonneg hQ (sub_nonneg.mpr h1)]

/-! Tail reduction (modes j > K are unobserved: b j = 0; a is nondecreasing from K+1). -/

/-- dual tail reduction: the constraint at K+1 implies every later dual constraint -/
theorem dual_tail (a b : ℕ → ℝ) (K : ℕ) (α β : ℝ) (hα : 0 ≤ α)
    (hmono : ∀ j, K + 1 ≤ j → a (K + 1) ≤ a j) (hb : ∀ j, K + 1 ≤ j → b j = 0)
    (h : 1 ≤ α * a (K + 1) + β * b (K + 1)) :
    ∀ j, K + 1 ≤ j → 1 ≤ α * a j + β * b j := by
  intro j hj
  have h2 := hb (K + 1) (le_refl _)
  have h1 := hb j hj
  rw [h2] at h
  rw [h1]
  have := mul_le_mul_of_nonneg_left (hmono j hj) hα
  linarith

/-- primal tail reduction, a-budget: moving the mass of tail modes to K+1 does not increase the a-budget -/
theorem tail_mass_a (a : ℕ → ℝ) (K : ℕ) (T : Finset ℕ) (z : ℕ → ℝ)
    (hT : ∀ j ∈ T, K + 1 ≤ j) (hz : ∀ j ∈ T, 0 ≤ z j)
    (hmono : ∀ j, K + 1 ≤ j → a (K + 1) ≤ a j) :
    a (K + 1) * ∑ j ∈ T, z j ≤ ∑ j ∈ T, a j * z j := by
  rw [Finset.mul_sum]
  exact Finset.sum_le_sum (fun j hj => mul_le_mul_of_nonneg_right (hmono j (hT j hj)) (hz j hj))

/-- primal tail reduction, b-budget: tail modes contribute nothing, so the b-budget is unchanged -/
theorem tail_mass_b (b : ℕ → ℝ) (K : ℕ) (T : Finset ℕ) (z : ℕ → ℝ)
    (hT : ∀ j ∈ T, K + 1 ≤ j) (hb : ∀ j, K + 1 ≤ j → b j = 0) :
    ∑ j ∈ T, b j * z j = 0 := by
  apply Finset.sum_eq_zero
  intro j hj
  rw [hb j (hT j hj), zero_mul]

/-- antipodal lower bound: no decoder output is within less than ‖x‖ of both x and -x -/
theorem antipodal_lower_bound {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (x d : E) :
    ‖x‖ ≤ max ‖d - x‖ ‖d - -x‖ := by
  have h1 : ‖(2 : ℝ) • x‖ ≤ ‖d - x‖ + ‖d - -x‖ := by
    have e : (2 : ℝ) • x = (d - -x) - (d - x) := by rw [two_smul]; abel
    rw [e]
    calc ‖(d - -x) - (d - x)‖ ≤ ‖d - -x‖ + ‖d - x‖ := norm_sub_le _ _
      _ = ‖d - x‖ + ‖d - -x‖ := add_comm _ _
  rw [norm_smul, Real.norm_two] at h1
  by_contra hc
  replace hc := not_le.mp hc
  have := max_lt_iff.mp hc
  linarith [this.1, this.2]

/-- decoder upper bound for a finite diagonal model: if every mode has d_j >= 1, the source obeys
    sum a_j x_j^2 <= 1 and the noise obeys sum eta_j^2 <= eps^2, then the total squared error is at most alpha + beta -/
theorem decoder_upper_bound (n : ℕ) (a σ x η : ℕ → ℝ) (α β ε : ℝ)
    (hα : 0 ≤ α) (hβ : 0 ≤ β) (hε : 0 < ε) (ha : ∀ j, 0 ≤ a j)
    (hd : ∀ j ∈ Finset.range n, 1 ≤ α * a j + β * σ j ^ 2 / ε ^ 2)
    (hx : ∑ j ∈ Finset.range n, a j * x j ^ 2 ≤ 1)
    (hη : ∑ j ∈ Finset.range n, η j ^ 2 ≤ ε ^ 2) :
    ∑ j ∈ Finset.range n, (decoder (α * a j) (β / ε ^ 2) (σ j) (x j) (η j) - x j) ^ 2 ≤ α + β := by
  have hε2 : ε ^ 2 ≠ 0 := by positivity
  have hB : 0 ≤ β / ε ^ 2 := by positivity
  calc ∑ j ∈ Finset.range n, (decoder (α * a j) (β / ε ^ 2) (σ j) (x j) (η j) - x j) ^ 2
      ≤ ∑ j ∈ Finset.range n, (α * a j * x j ^ 2 + β / ε ^ 2 * η j ^ 2) := by
        apply Finset.sum_le_sum
        intro j hj
        apply err_sq_le_of_one_le (α * a j) (β / ε ^ 2) (σ j) (x j) (η j) (mul_nonneg hα (ha j)) hB
        have h := hd j hj
        unfold dd
        have e : β / ε ^ 2 * σ j ^ 2 = β * σ j ^ 2 / ε ^ 2 := by ring
        linarith
    _ = α * ∑ j ∈ Finset.range n, a j * x j ^ 2 + β / ε ^ 2 * ∑ j ∈ Finset.range n, η j ^ 2 := by
        rw [Finset.sum_add_distrib, Finset.mul_sum, Finset.mul_sum]
        congr 1 <;> apply Finset.sum_congr rfl <;> intro j _ <;> ring
    _ ≤ α * 1 + β / ε ^ 2 * ε ^ 2 := by
        have h1 := mul_le_mul_of_nonneg_left hx hα
        have h2 := mul_le_mul_of_nonneg_left hη hB
        linarith
    _ = α + β := by field_simp

/-- abstract minimax recovery: a symmetric admissible set S, a record map R, a witness xs with -xs in S giving the
    same record, and a decoder D0 whose worst-case error on S is at most ‖xs‖.  Then no decoder does better than ‖xs‖
    on S, and D0 attains it -/
theorem minimax_optimal {E G : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (S : Set E) (R : E → G) (D0 : G → E) (xs : E) (r : ℝ)
    (hxs : xs ∈ S) (hneg : -xs ∈ S) (hR : R xs = R (-xs)) (hnorm : ‖xs‖ = r)
    (hup : ∀ x ∈ S, ‖D0 (R x) - x‖ ≤ r) :
    (∀ D : G → E, ∃ x ∈ S, r ≤ ‖D (R x) - x‖) ∧ (∀ x ∈ S, ‖D0 (R x) - x‖ ≤ r) := by
  refine ⟨?_, hup⟩
  intro D
  have h := antipodal_lower_bound xs (D (R xs))
  rcases le_max_iff.mp h with h1 | h2
  · exact ⟨xs, hxs, by rw [← hnorm]; exact h1⟩
  · refine ⟨-xs, hneg, ?_⟩
    rw [← hnorm, ← hR]
    exact h2

/-- the diagonal decoder acting on a whole record y -/
noncomputable def diagDecoder (α β ε : ℝ) (a σ : ℕ → ℝ) (y : ℕ → ℝ) (j : ℕ) : ℝ :=
  β / ε ^ 2 * σ j * y j / dd (α * a j) (β / ε ^ 2) (σ j)

theorem diagDecoder_eq (α β ε : ℝ) (a σ x η : ℕ → ℝ) (j : ℕ) :
    diagDecoder α β ε a σ (fun k => σ k * x k + η k) j = decoder (α * a j) (β / ε ^ 2) (σ j) (x j) (η j) := rfl

/-- minimax value of the finite diagonal model, in certificate form.  Hypotheses: dual feasibility (every d_j >= 1) and a
    primal witness xs that satisfies both budgets with squared norm exactly alpha + beta.  Conclusion: no decoder has
    worst-case squared error below alpha + beta over source/noise pairs obeying the budgets, and the diagonal decoder
    never exceeds it. -/
theorem diagonal_minimax (n : ℕ) (a σ : ℕ → ℝ) (α β ε : ℝ)
    (hα : 0 ≤ α) (hβ : 0 ≤ β) (hε : 0 < ε) (ha : ∀ j, 0 ≤ a j)
    (hd : ∀ j ∈ Finset.range n, 1 ≤ α * a j + β * σ j ^ 2 / ε ^ 2)
    (xs : ℕ → ℝ) (hxs1 : ∑ j ∈ Finset.range n, a j * xs j ^ 2 ≤ 1)
    (hxs2 : ∑ j ∈ Finset.range n, σ j ^ 2 * xs j ^ 2 ≤ ε ^ 2)
    (hxs3 : ∑ j ∈ Finset.range n, xs j ^ 2 = α + β) :
    (∀ D : (ℕ → ℝ) → (ℕ → ℝ), ∃ x η : ℕ → ℝ,
        ∑ j ∈ Finset.range n, a j * x j ^ 2 ≤ 1 ∧ ∑ j ∈ Finset.range n, η j ^ 2 ≤ ε ^ 2 ∧
        α + β ≤ ∑ j ∈ Finset.range n, (D (fun k => σ k * x k + η k) j - x j) ^ 2) ∧
    (∀ x η : ℕ → ℝ, ∑ j ∈ Finset.range n, a j * x j ^ 2 ≤ 1 → ∑ j ∈ Finset.range n, η j ^ 2 ≤ ε ^ 2 →
        ∑ j ∈ Finset.range n, (diagDecoder α β ε a σ (fun k => σ k * x k + η k) j - x j) ^ 2 ≤ α + β) := by
  refine ⟨?_, ?_⟩
  · intro D
    have r1 : (fun k => σ k * xs k + -(σ k * xs k)) = fun _ => (0 : ℝ) := by funext k; ring
    have r2 : (fun k => σ k * -xs k + σ k * xs k) = fun _ => (0 : ℝ) := by funext k; ring
    have b1 : ∑ j ∈ Finset.range n, (-(σ j * xs j)) ^ 2 ≤ ε ^ 2 := by
      have : ∑ j ∈ Finset.range n, (-(σ j * xs j)) ^ 2 = ∑ j ∈ Finset.range n, σ j ^ 2 * xs j ^ 2 :=
        Finset.sum_congr rfl (fun j _ => by ring)
      rw [this]; exact hxs2
    have b2 : ∑ j ∈ Finset.range n, (σ j * xs j) ^ 2 ≤ ε ^ 2 := by
      have : ∑ j ∈ Finset.range n, (σ j * xs j) ^ 2 = ∑ j ∈ Finset.range n, σ j ^ 2 * xs j ^ 2 :=
        Finset.sum_congr rfl (fun j _ => by ring)
      rw [this]; exact hxs2
    have a2 : ∑ j ∈ Finset.range n, a j * (-xs j) ^ 2 ≤ 1 := by
      have : ∑ j ∈ Finset.range n, a j * (-xs j) ^ 2 = ∑ j ∈ Finset.range n, a j * xs j ^ 2 :=
        Finset.sum_congr rfl (fun j _ => by ring)
      rw [this]; exact hxs1
    have key : 2 * (α + β) ≤ ∑ j ∈ Finset.range n, ((D (fun _ => 0) j - xs j) ^ 2 + (D (fun _ => 0) j + xs j) ^ 2) := by
      rw [← hxs3, Finset.mul_sum]
      exact Finset.sum_le_sum (fun j _ => by nlinarith [sq_nonneg (D (fun _ => 0) j)])
    rw [Finset.sum_add_distrib] at key
    by_cases h1 : α + β ≤ ∑ j ∈ Finset.range n, (D (fun k => σ k * xs k + -(σ k * xs k)) j - xs j) ^ 2
    · exact ⟨xs, fun j => -(σ j * xs j), hxs1, b1, h1⟩
    · refine ⟨fun j => -xs j, fun j => σ j * xs j, a2, b2, ?_⟩
      rw [r1] at h1
      rw [r2]
      have e2 : ∑ j ∈ Finset.range n, (D (fun _ => 0) j - -xs j) ^ 2 = ∑ j ∈ Finset.range n, (D (fun _ => 0) j + xs j) ^ 2 :=
        Finset.sum_congr rfl (fun j _ => by ring)
      show α + β ≤ ∑ j ∈ Finset.range n, (D (fun _ => 0) j - -xs j) ^ 2
      rw [e2]
      have h1' := not_le.mp h1
      linarith
  · intro x η hx hη
    refine le_trans (le_of_eq ?_) (decoder_upper_bound n a σ x η α β ε hα hβ hε ha hd hx hη)
    exact Finset.sum_congr rfl (fun j _ => by rw [diagDecoder_eq])

end InfoLoss

#print axioms InfoLoss.identity
#print axioms InfoLoss.identity_nonneg
#print axioms InfoLoss.decoder_error
#print axioms InfoLoss.err_sq_le
#print axioms InfoLoss.err_sq_le_of_one_le
#print axioms InfoLoss.dual_tail
#print axioms InfoLoss.tail_mass_a
#print axioms InfoLoss.tail_mass_b
#print axioms InfoLoss.antipodal_lower_bound
#print axioms InfoLoss.decoder_upper_bound
#print axioms InfoLoss.minimax_optimal
#print axioms InfoLoss.diagDecoder_eq
#print axioms InfoLoss.diagonal_minimax
