/- PhaseGeneral · Lean 4.32.0 and Mathlib 81a5d257c8e4. Revised from 71d345f6. -/
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

namespace PhaseGeneral
noncomputable section
open Real Filter Topology

def rhsK (k e : ℝ) : ℝ := -k * sin e
def gainK (k t : ℝ) : ℝ := exp (-k*t)
def pathK (k b t : ℝ) : ℝ := 2 * arctan (b * gainK k t)

/-- the rate of the first/second frequencies for any a b : eps' = -(b + 2a) sin eps -/
theorem feedbackK (a b w e : ℝ) :
    (2*w - b*sin e) - 2*(w + a*sin e) = rhsK (b + 2*a) e := by
  unfold rhsK; ring

theorem gainKODE (k t : ℝ) : HasDerivAt (gainK k) (-k * gainK k t) t := by
  unfold gainK
  simpa [mul_comm] using ((hasDerivAt_id' t).const_mul (-k)).exp

theorem doubleK (v : ℝ) : sin (2 * arctan v) = 2*v/(1+v^2) := by
  rw [sin_two_mul, sin_arctan, cos_arctan]
  rw [mul_assoc 2, div_mul_div_comm, Real.mul_self_sqrt (by positivity)]
  ring

/-- every k: the closed form solves eps' = -k sin eps -/
theorem solvesK (k b t : ℝ) : HasDerivAt (pathK k b) (rhsK k (pathK k b t)) t := by
  have H := (((gainKODE k t).const_mul b).arctan).const_mul (2 : ℝ)
  unfold pathK rhsK
  rw [doubleK]
  refine H.congr_deriv ?_
  ring

theorem exactRateK (k t : ℝ) (h : t ≠ 0) : log (gainK k t) / t = -k := by
  unfold gainK
  rw [Real.log_exp, mul_div_cancel_right₀ _ h]

/-- linearisation: slope of the right-hand side at 0 is -k, at pi it is +k -/
theorem slopeZeroK (k : ℝ) : HasDerivAt (rhsK k) (-k) 0 := by
  unfold rhsK
  simpa using (Real.hasDerivAt_sin 0).const_mul (-k)
theorem slopePiK (k : ℝ) : HasDerivAt (rhsK k) k π := by
  unfold rhsK
  simpa using (Real.hasDerivAt_sin π).const_mul (-k)

/-- the antipode and the origin are equilibria -/
theorem zeroFixedK (k : ℝ) : rhsK k 0 = 0 := by simp [rhsK]
theorem piFixedK (k : ℝ) : rhsK k π = 0 := by simp [rhsK]

/-- k > 0: the gain tends to 0, so the lifted phase tends to 0 (convergence of every start except the antipode) -/
theorem gainTendstoZero (k : ℝ) (hk : 0 < k) : Tendsto (gainK k) atTop (𝓝 0) := by
  unfold gainK
  have : Tendsto (fun t : ℝ => -k * t) atTop atBot :=
    tendsto_id.const_mul_atTop_of_neg (by linarith)
  exact Real.tendsto_exp_atBot.comp this

theorem pathTendstoZero (k b : ℝ) (hk : 0 < k) : Tendsto (pathK k b) atTop (𝓝 0) := by
  have h := ((gainTendstoZero k hk).const_mul b)
  have h2 := (continuous_arctan.tendsto (b * 0)).comp (by simpa using h)
  unfold pathK
  simpa using (h2.const_mul 2)

/-- bound: |path| <= 2 |b| gain  (arctan |x| <= |x|) -/
theorem pathBoundK (k b t : ℝ) : |pathK k b t| ≤ 2 * |b| * gainK k t := by
  unfold pathK
  have h1 : |arctan (b * gainK k t)| ≤ |b * gainK k t| := by
    have bound (x : ℝ) (hx : 0 ≤ x) : arctan x ≤ x := by
      simpa only [tan_arctan] using Real.le_tan (arctan_nonneg.mpr hx) (arctan_lt_pi_div_two x)
    generalize b * gainK k t = x
    rcases le_total 0 x with hx | hx
    · rw [abs_of_nonneg hx, abs_of_nonneg (arctan_nonneg.mpr hx)]
      exact bound x hx
    · rw [abs_of_nonpos hx, abs_of_nonpos (arctan_le_zero.mpr hx)]
      simpa only [arctan_neg] using bound (-x) (neg_nonneg.mpr hx)
  have hg : 0 ≤ gainK k t := (exp_pos _).le
  rw [abs_mul, abs_of_nonneg hg] at h1
  rw [abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 2)]
  linarith

/-- Full chain rule at any time where the phase law holds. -/
theorem lyapK (e : ℝ → ℝ) (k t : ℝ)
    (he : HasDerivAt e (rhsK k (e t)) t) :
    HasDerivAt (fun u => 1 - cos (e u)) (-k * sin (e t)^2) t := by
  refine (he.cos.const_sub 1).congr_deriv ?_
  unfold rhsK
  ring

/-- Derive the real phase equation directly from both angular velocities. -/
theorem inducedK (x y : ℝ → ℝ) (a b w t : ℝ)
    (hx : HasDerivAt x (w + a*sin (y t - 2*x t)) t)
    (hy : HasDerivAt y (2*w - b*sin (y t - 2*x t)) t) :
    HasDerivAt (fun u => y u - 2*x u) (rhsK (b+2*a) (y t - 2*x t)) t := by
  exact (hy.sub (hx.const_mul 2)).congr_deriv (feedbackK a b w _)

theorem coupledLyapK (x y : ℝ → ℝ) (a b w t : ℝ)
    (hx : HasDerivAt x (w + a*sin (y t - 2*x t)) t)
    (hy : HasDerivAt y (2*w - b*sin (y t - 2*x t)) t) :
    HasDerivAt (fun u => 1 - cos (y u - 2*x u))
      (-(b+2*a) * sin (y t - 2*x t)^2) t := by
  exact lyapK (fun u => y u - 2*x u) _ _ (inducedK x y a b w t hx hy)

def flowK (k e t : ℝ) := pathK k (tan (e/2)) t

theorem startK (k e : ℝ) (lo : -π < e) (hi : e < π) : flowK k e 0 = e := by
  simp only [flowK, pathK, gainK, mul_zero, exp_zero, mul_one]
  rw [arctan_tan (by linarith) (by linarith)]
  ring

theorem sensitivityK (k t : ℝ) :
    HasDerivAt (fun e => flowK k e t) (gainK k t) 0 := by
  have h := (Real.hasDerivAt_tan (x := (0:ℝ)/2) (by simp)).comp 0 ((hasDerivAt_id' (0:ℝ)).div_const 2)
  have H := ((h.mul_const (gainK k t)).arctan).const_mul (2 : ℝ)
  unfold flowK pathK
  refine H.congr_deriv ?_
  simp

theorem exponentK (k t : ℝ) (ht : 0 < t) :
    log |deriv (fun e => flowK k e t) 0| / t = -k := by
  rw [(sensitivityK k t).deriv, abs_of_pos (show 0 < gainK k t from exp_pos _)]
  exact exactRateK k t ht.ne'

/-- The missing angular-velocity chain rule. -/
theorem sineRateK (e : ℝ → ℝ) (k t : ℝ)
    (he : HasDerivAt e (rhsK k (e t)) t) :
    HasDerivAt (fun u => sin (e u)) (-k * sin (e t) * cos (e t)) t := by
  refine he.sin.congr_deriv ?_
  unfold rhsK
  ring

theorem torqueK (r w e : ℝ → ℝ) (a k t f g : ℝ)
    (hr : HasDerivAt r f t) (hw : HasDerivAt w g t)
    (he : HasDerivAt e (rhsK k (e t)) t) :
    HasDerivAt (fun u => r u * r u * (w u + a * sin (e u)))
      (2*r t*f*w t + r t^2*g + a*sin (e t)*(2*r t*f)
        - a*k*r t^2*sin (e t)*cos (e t)) t := by
  refine ((hr.mul hr).mul (hw.add ((sineRateK e k t he).const_mul a))).congr_deriv ?_
  simp only [Pi.mul_apply, Pi.add_apply]
  ring

end
end PhaseGeneral
#print axioms PhaseGeneral.feedbackK
#print axioms PhaseGeneral.gainKODE
#print axioms PhaseGeneral.doubleK
#print axioms PhaseGeneral.solvesK
#print axioms PhaseGeneral.exactRateK
#print axioms PhaseGeneral.slopeZeroK
#print axioms PhaseGeneral.slopePiK
#print axioms PhaseGeneral.zeroFixedK
#print axioms PhaseGeneral.piFixedK
#print axioms PhaseGeneral.gainTendstoZero
#print axioms PhaseGeneral.pathTendstoZero
#print axioms PhaseGeneral.pathBoundK
#print axioms PhaseGeneral.lyapK
#print axioms PhaseGeneral.inducedK
#print axioms PhaseGeneral.coupledLyapK
#print axioms PhaseGeneral.startK
#print axioms PhaseGeneral.sensitivityK
#print axioms PhaseGeneral.exponentK
#print axioms PhaseGeneral.sineRateK
#print axioms PhaseGeneral.torqueK
