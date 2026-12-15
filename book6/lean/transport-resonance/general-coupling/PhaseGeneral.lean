/- PhaseGeneral.lean -- DRAFT, NOT COMPILED, NOT KERNEL-CHECKED.
   Written 2026-12-15 by Claude without access to a Mathlib build (the cloud workspace could not fetch it and the
   Mac VM could not load it).  It generalises Phase.lean (k = 3) to an arbitrary real k = b + 2a by replacing the
   constant 3.  Every proof below is the Phase.lean proof with the constant changed; none has been run.
   Status for every declaration: UNCHECKED until `lake env lean PhaseGeneral.lean` exits 0 and #print axioms
   shows only propext, Classical.choice, Quot.sound.  Pinned: Lean 4.32.0, Mathlib 81a5d257c8e4. -/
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
  simpa [pathK] using (h2.const_mul 2)

/-- bound: |path| <= 2 |b| gain  (arctan |x| <= |x|) -/
theorem pathBoundK (k b t : ℝ) : |pathK k b t| ≤ 2 * |b| * gainK k t := by
  unfold pathK
  have h1 : |arctan (b * gainK k t)| ≤ |b * gainK k t| := by
    have := abs_arctan_le (b * gainK k t)   -- name unverified; replace by the Mathlib lemma |arctan x| <= |x|
    exact this
  have hg : 0 ≤ gainK k t := (exp_pos _).le
  rw [abs_mul, abs_of_nonneg hg] at h1
  rw [abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 2)]
  linarith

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
