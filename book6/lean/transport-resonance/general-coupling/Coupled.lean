/-! Coupled.lean -- core Lean 4.32.0 only (no Mathlib).  Rational algebra for
    (1) the sign regimes of the general synchronisation law  eps' = -k sin(eps), k = b + 2a,
    (2) the coupled angular-momentum balance, with s = sin eps and c = cos eps as free rationals.
    NOT kernel-checked here: that d/dt sin(eps) = cos(eps) eps' (a chain-rule step; see PhaseGeneral.lean, uncompiled),
    and that the model's second body has the unit inertia assumed in `body2`. -/
namespace Coupled

/-- eps = theta2 - 2 theta1 with theta1' = 1 + a s, theta2' = 2 - b s : eps' = -(b+2a) s. -/
theorem eps_rate (a b s : Rat) : (2 - b*s) - 2*(1 + a*s) = -((b + 2*a) * s) := by grind

theorem sq_nonneg' (s : Rat) : 0 ≤ s*s := by
  by_cases h : 0 ≤ s
  · exact Rat.mul_nonneg h h
  · have h' : 0 ≤ -s := by grind
    have := Rat.mul_nonneg h' h'
    grind

/-- Lyapunov V = 1 - cos eps has V' = sin eps * eps' = -k s^2.  Sign: k >= 0 gives V' <= 0. -/
theorem lyap_value (k s : Rat) : s * (-(k*s)) = -(k*(s*s)) := by grind
theorem lyap_nonpos (k s : Rat) (hk : 0 ≤ k) : s * (-(k*s)) ≤ 0 := by
  have h : 0 ≤ s*s := sq_nonneg' s
  have h2 : 0 ≤ k*(s*s) := Rat.mul_nonneg hk h
  grind
theorem lyap_nonneg_of_neg (k s : Rat) (hk : k ≤ 0) : 0 ≤ s * (-(k*s)) := by
  have h : 0 ≤ s*s := sq_nonneg' s
  have h2 : k*(s*s) ≤ 0 := by
    have := Rat.mul_nonneg (show 0 ≤ -k by grind) h
    grind
  grind
theorem lyap_zero (s : Rat) : s * (-((0:Rat)*s)) = 0 := by grind

/-- Linearisation of -k sin at 0 and at pi (cos 0 = 1, cos pi = -1 supplied as hypotheses). -/
theorem lin_zero (k c : Rat) (hc : c = 1) : -k*c = -k := by grind
theorem lin_pi (k c : Rat) (hc : c = -1) : -k*c = k := by grind

/-- Coupled angular momentum of body 1: L = r^2 w, w = Om + a s.  With r' = F, Om' = Omd and
    w' = Omd + a c eps' = Omd - a k s c (chain rule supplied as the hypothesis hw), the torque is
    tau = 2 r F w + r^2 w'. -/
theorem torque1 (r F Om Omd a k s c w wd : Rat)
    (hw : w = Om + a*s) (hwd : wd = Omd - a*k*s*c) :
    2*r*F*w + r*r*wd = (2*r*F*Om + r*r*Omd) + a*s*(2*r*F) - a*k*(r*r)*(s*c) := by
  subst hw; subst hwd; grind

/-- At (r,z) = (3/2,0): F = -7/8, Om = 1/3, Omd = 35/18.  Uncoupled torque 7/2 (as in PhaseDrift.torque_V3_at). -/
theorem torque_V3_value : 2*(3/2)*(-7/8)*(1/3) + (3/2)*(3/2)*(35/18) = (7/2 : Rat) := by grind
theorem torque1_at (a k s c : Rat) :
    2*(3/2)*(-7/8)*(1/3 + a*s) + (3/2)*(3/2)*(35/18 - a*k*s*c)
      = 7/2 - (21/8)*a*s - (9/4)*a*k*(s*c) := by grind

/-- Body 2 (ASSUMPTION, not in V3: unit inertia).  w2 = 2 - b s, w2' = -b c eps' = b k s c. -/
theorem body2 (b k s c w2 w2d : Rat) (h : w2 = 2 - b*s) (hd : w2d = b*k*s*c) :
    w2d = b*k*(s*c) ∧ w2 = 2 - b*s := by
  subst h; subst hd; constructor <;> grind

/-- Exchange: the coupling terms add to a*s*2rF - a*k*r^2*s*c on body 1 and b*k*s*c on body 2 (unit inertia). -/
theorem exchange (r F a b k s c : Rat) (hk : k = b + 2*a) :
    (a*s*(2*r*F) - a*k*(r*r)*(s*c)) + b*k*(s*c)
      = a*s*(2*r*F) + k*(s*c)*(b - a*(r*r)) := by
  subst hk; grind
end Coupled
#print axioms Coupled.eps_rate
#print axioms Coupled.sq_nonneg'
#print axioms Coupled.lyap_value
#print axioms Coupled.lyap_nonpos
#print axioms Coupled.lyap_nonneg_of_neg
#print axioms Coupled.lyap_zero
#print axioms Coupled.lin_zero
#print axioms Coupled.lin_pi
#print axioms Coupled.torque1
#print axioms Coupled.torque_V3_value
#print axioms Coupled.torque1_at
#print axioms Coupled.body2
#print axioms Coupled.exchange
