import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

namespace Phase
noncomputable section
open Real
def mismatch (x y : ℝ) := x - 2*y
def phase (x y : ℝ) := y - 2*x
def lockedOld (x y : ℝ) := sin (mismatch x y) = 0 ∧ cos (mismatch x y) = 1

theorem drift (x y t : ℝ) :
    mismatch (x+t) (y+2*t) = mismatch x y - 3*t := by
  unfold mismatch
  ring

theorem counterexample :
    lockedOld 0 0 ∧ ¬lockedOld (0 + π/3) (0 + 2*(π/3)) := by
  constructor
  · simp [lockedOld, mismatch]
  · intro h
    have c := h.2
    rw [drift, show mismatch 0 0 - 3*(π/3) = -π by unfold mismatch; ring,
      cos_neg, cos_pi] at c
    linarith

theorem noExp :
    mismatch (0+1) (0+2*1) ≠ mismatch 0 0 * exp (-3*1) := by
  simp [mismatch]
  norm_num

theorem neutral (x y t : ℝ) :
    phase (x+t) (y+2*t) = phase x y := by
  unfold phase
  ring

theorem oldGradient (d : ℝ) :
    2*d*(-2*d - 2*(4*d))/5 = -20*(d^2/5) := by ring

def first (w e : ℝ) := w + (6/5)*sin e
def second (w e : ℝ) := 2*w - (3/5)*sin e
def rhs (e : ℝ) := -3 * sin e

theorem feedback (w e : ℝ) :
    second w e - 2*first w e = rhs e := by
  unfold first second rhs
  ring

theorem tangent (w e : ℝ) :
    first w e + 2*second w e = 5*w := by
  unfold first second
  ring

theorem minimal (a b s : ℝ) (h : b - 2*a = -3*s) :
    a^2 + b^2 = (9/5)*s^2 + 5*(a - (6/5)*s)^2 := by
  rw [show b = 2*a - 3*s by linarith]
  ring

theorem transverse : HasDerivAt rhs (-3) 0 := by
  unfold rhs
  simpa using (Real.hasDerivAt_sin 0).const_mul (-3 : ℝ)

theorem anti : HasDerivAt rhs 3 π := by
  unfold rhs
  simpa using (Real.hasDerivAt_sin π).const_mul (-3 : ℝ)

theorem periodic (e : ℝ) : rhs (e + 2*π) = rhs e := by
  simp [rhs]

def gain (t : ℝ) := exp (-3*t)
def path (b t : ℝ) := 2 * arctan (b * gain t)

theorem gainODE (t : ℝ) :
    HasDerivAt gain (-3 * gain t) t := by
  unfold gain
  simpa [mul_comm] using ((hasDerivAt_id' t).const_mul (-3 : ℝ)).exp

theorem double (v : ℝ) :
    sin (2 * arctan v) = 2*v/(1+v^2) := by
  rw [sin_two_mul, sin_arctan, cos_arctan]
  rw [mul_assoc 2, div_mul_div_comm, Real.mul_self_sqrt (by positivity)]
  ring

theorem nonlinear (b t : ℝ) :
    HasDerivAt (path b) (rhs (path b t)) t := by
  have H := (((gainODE t).const_mul b).arctan).const_mul (2 : ℝ)
  unfold path rhs
  rw [double]
  refine H.congr_deriv ?_
  ring

theorem initial (b : ℝ) : path b 0 = 2*arctan b := by
  simp [path, gain]

theorem ratio (b t : ℝ) : tan (path b t / 2) = b * gain t := by
  unfold path
  rw [mul_div_cancel_left₀ _ (by norm_num : (2 : ℝ) ≠ 0), tan_arctan]

theorem exactRate (t : ℝ) (h : t ≠ 0) : log (gain t) / t = -3 := by
  unfold gain
  rw [Real.log_exp, mul_div_cancel_right₀ _ h]

def flow (e t : ℝ) := path (tan (e/2)) t

theorem start (e : ℝ) (lo : -π < e) (hi : e < π) :
    flow e 0 = e := by
  unfold flow
  rw [initial, arctan_tan (by linarith) (by linarith)]
  ring

theorem sensitivity (t : ℝ) :
    HasDerivAt (fun e => flow e t) (gain t) 0 := by
  have h := (Real.hasDerivAt_tan (x := (0:ℝ)/2) (by simp)).comp 0 ((hasDerivAt_id' (0:ℝ)).div_const 2)
  have k := ((h.mul_const (gain t)).arctan).const_mul (2 : ℝ)
  unfold flow path
  refine k.congr_deriv ?_
  simp

theorem exponent (t : ℝ) (h : 0 < t) :
    log |deriv (fun e => flow e t) 0| / t = -3 := by
  rw [(sensitivity t).deriv, abs_of_pos (show 0 < gain t from exp_pos _)]
  exact exactRate t h.ne'

theorem induced (x y : ℝ → ℝ) (t w : ℝ)
    (hx : HasDerivAt x (first w (phase (x t) (y t))) t)
    (hy : HasDerivAt y (second w (phase (x t) (y t))) t) :
    HasDerivAt (fun s => phase (x s) (y s)) (rhs (phase (x t) (y t))) t := by
  exact (hy.sub (hx.const_mul 2)).congr_deriv (feedback w _)

theorem productRule (r w : ℝ → ℝ) (t f g : ℝ)
    (hr : HasDerivAt r f t) (hw : HasDerivAt w g t) :
    HasDerivAt (fun s => r s * r s * w s) (2*r t*f*w t+r t*r t*g) t := by
  refine ((hr.mul hr).mul hw).congr_deriv ?_
  simp only [Pi.mul_apply]
  ring

theorem torque (r z : ℝ → ℝ) (t f b : ℝ)
    (hr : HasDerivAt r f t) (hz : HasDerivAt z b t) :
    HasDerivAt (fun s => r s*r s-2*r s*(r s-1)*exp (-z s))
      ((2*r t-2*(2*r t-1)*exp (-z t))*f+2*r t*(r t-1)*exp (-z t)*b) t := by
  refine ((hr.mul hr).sub (((hr.const_mul 2).mul (hr.sub_const 1)).mul hz.neg.exp)).congr_deriv ?_
  simp only [Pi.mul_apply, Pi.neg_apply]
  ring

theorem angular (r z : ℝ → ℝ) (t f b : ℝ) (hp : 0 < r t)
    (hr : HasDerivAt r f t) (hz : HasDerivAt z b t) :
    HasDerivAt (fun s => 1-2*(r s-1)*exp (-z s)/r s)
      (-2*exp (-z t)*f/(r t)^2+2*(r t-1)*exp (-z t)*b/r t) t := by
  have H := ((((hr.sub_const 1).const_mul 2).mul hz.neg.exp).div hr hp.ne').const_sub 1
  refine H.congr_deriv ?_
  simp only [Pi.mul_apply, Pi.neg_apply]
  field_simp
  ring

def liftX (s e : ℝ) := (s-2*e)/5
def liftY (s e : ℝ) := (2*s+e)/5

theorem reconstruct (s e : ℝ) :
    phase (liftX s e) (liftY s e) = e ∧ liftX s e + 2*liftY s e = s := by
  unfold phase liftX liftY
  constructor <;> ring

theorem lifted (S : ℝ → ℝ) (b t w : ℝ) (hs : HasDerivAt S (5*w) t) :
    HasDerivAt (fun u => liftX (S u) (path b u)) (first w (path b t)) t ∧
    HasDerivAt (fun u => liftY (S u) (path b u)) (second w (path b t)) t := by
  have he := nonlinear b t
  constructor
  · refine ((hs.sub (he.const_mul 2)).div_const 5).congr_deriv ?_
    unfold first rhs
    ring
  · refine (((hs.const_mul 2).add he).div_const 5).congr_deriv ?_
    unfold second rhs
    ring

theorem neutralRate (x y t : ℝ) :
    HasDerivAt (fun e => phase (x+t) (y+e+2*t)) 1 0 := by
  simp only [phase]
  simpa using (((hasDerivAt_id' (0:ℝ)).const_add y).sub_const (2*x))

end
end Phase
#print axioms Phase.drift
#print axioms Phase.counterexample
#print axioms Phase.noExp
#print axioms Phase.neutral
#print axioms Phase.oldGradient
#print axioms Phase.feedback
#print axioms Phase.tangent
#print axioms Phase.minimal
#print axioms Phase.transverse
#print axioms Phase.anti
#print axioms Phase.periodic
#print axioms Phase.gainODE
#print axioms Phase.double
#print axioms Phase.nonlinear
#print axioms Phase.initial
#print axioms Phase.ratio
#print axioms Phase.exactRate
#print axioms Phase.start
#print axioms Phase.sensitivity
#print axioms Phase.exponent
#print axioms Phase.induced
#print axioms Phase.productRule
#print axioms Phase.torque
#print axioms Phase.angular
#print axioms Phase.reconstruct
#print axioms Phase.lifted
#print axioms Phase.neutralRate
