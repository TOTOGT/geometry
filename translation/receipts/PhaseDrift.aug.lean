/-
  PhaseDrift.lean — core Lean 4 only (no Mathlib, no custom axioms, no sorry).

  Subject: dm^3 toy model, Zenodo V3 (10.5281/zenodo.21147306), tex file
  dm3_toy_model_v3.tex.  This file is NOT the 16 declarations of
  LAW3M-Transport.zip (that archive was not available to the author of this
  file).  It formalizes four things:

    A. Proposition 4.2 (tex lines 436-438): delta' = -3 is constant drift,
       not exponential decay; the set {theta1 = 2 theta2} is not invariant
       under Y12 = d/dtheta1 + 2 d/dtheta2 (tex line 376).
    B. The resonance that IS neutral under Y12: eps = theta2 - 2 theta1.
    C. The gradient field of tex lines 362-363, 369-370: U' = -20 U, not -4 U.
    D. The torque numbers for V3's eq. (1.2) at (r, z) = (3/2, 0).
    E. A coupling that gives transverse exponent exactly -3.

  KERNEL-CHECKED here: exact identities over Rat (linear algebra, polynomial
  and rational arithmetic).
  NOT checked here (each needs Mathlib's real analysis):
    * existence/uniqueness of ODE solutions, and e^{-3t};
    * that sin has derivative 1 at 0 (needed to pass from the abstract
      coupling function s below to the sine coupling);
    * the partial derivatives used in section D (they are hand-derived and
      stated as closed forms; this file checks the arithmetic given them).
-/

namespace PhaseDrift

/-- A point of the universal cover of the 2-torus. -/
abbrev Pt := Rat × Rat

/-- delta = theta1 - 2 theta2: V3's "transverse deviation" (tex line 436). -/
def delta (p : Pt) : Rat := p.1 - 2 * p.2

/-- eps = theta2 - 2 theta1: the coordinate adapted to T2 = pi (theta2' = 2). -/
def eps (p : Pt) : Rat := p.2 - 2 * p.1

/-- Deposited product field Y12 = d/dtheta1 + 2 d/dtheta2 (tex line 376). -/
def Y12 : Pt := (1, 2)

/-- Flow of a constant field on the cover. -/
def flow (v : Pt) (t : Rat) (p : Pt) : Pt := (p.1 + t * v.1, p.2 + t * v.2)

/-- Lie derivative of delta along a constant vector. -/
def lieDelta (v : Pt) : Rat := v.1 - 2 * v.2

/-- Lie derivative of eps along a constant vector. -/
def lieEps (v : Pt) : Rat := v.2 - 2 * v.1

/-! ## A. Proposition 4.2 is drift, not decay -/

/-- tex line 437: delta' = 1 - 2*2 = -3 (the arithmetic is right). -/
theorem delta_rate : lieDelta Y12 = -3 := by simp only [lieDelta, Y12]; grind

/-- Exact solution on the cover: delta(t) = delta(0) - 3 t. -/
theorem delta_flow (t : Rat) (p : Pt) :
    delta (flow Y12 t p) = delta p - 3 * t := by
  simp only [delta, flow, Y12]; grind

/-- The ODE V3 needs, delta' = -3 delta, is false at delta = 0. -/
theorem decay_ode_false : ¬ ∀ p : Pt, lieDelta Y12 = -3 * delta p := by
  intro h
  have := h (0, 0)
  simp only [lieDelta, Y12, delta] at this
  grind

/-- The set {delta = 0} = Gamma_12 as written in V3 is NOT invariant under Y12. -/
theorem gamma12_not_invariant : ∃ p : Pt, delta p = 0 ∧ delta (flow Y12 1 p) ≠ 0 := by
  refine ⟨(0, 0), by simp only [delta]; grind, ?_⟩
  simp only [delta, flow, Y12]; grind

/-- No multiplier function c can give delta(t) = delta(0) * c(t) for all
    points and times (so "delta(t) = delta(0) e^{-3t}" is impossible for
    ANY c, exponential or not). -/
theorem no_multiplier : ¬ ∃ c : Rat → Rat, ∀ (p : Pt) (t : Rat),
    delta (flow Y12 t p) = delta p * c t := by
  rintro ⟨c, h⟩
  have := h (0, 0) 1
  simp only [delta, flow, Y12] at this
  grind

/-- General criterion: for a constant field (w1, w2), {delta = 0} is invariant
    exactly when w1 = 2 w2. -/
theorem delta_invariant_iff (v : Pt) :
    (∀ (p : Pt) (t : Rat), delta p = 0 → delta (flow v t p) = 0) ↔ v.1 = 2 * v.2 := by
  constructor
  · intro h
    have := h (0, 0) 1 (by simp only [delta]; grind)
    simp only [delta, flow] at this
    grind
  · intro h p t hp
    simp only [delta, flow] at *
    grind

/-- The deposited frequencies (1, 2) do not satisfy w1 = 2 w2. -/
theorem deposited_not_delta_resonant : ¬ (Y12.1 = 2 * Y12.2) := by
  simp only [Y12]; grind

/-! ## B. The resonance that is neutral -/

/-- eps is constant along Y12: the exponent is 0, not -3. -/
theorem eps_rate : lieEps Y12 = 0 := by simp only [lieEps, Y12]; grind

theorem eps_flow (t : Rat) (p : Pt) : eps (flow Y12 t p) = eps p := by
  simp only [eps, flow, Y12]; grind

/-- {eps = 0} is invariant under Y12 (and neutral: nothing is attracted). -/
theorem eps_zero_invariant (t : Rat) (p : Pt) (h : eps p = 0) :
    eps (flow Y12 t p) = 0 := by
  rw [eps_flow]; exact h

/-- Neutrality: two points on different level sets of eps stay a fixed
    distance apart in eps forever; no orbit approaches {eps = 0}. -/
theorem eps_not_attracting (t : Rat) :
    eps (flow Y12 t (0, 1)) - eps (flow Y12 t (0, 0)) = 1 := by
  rw [eps_flow, eps_flow]; simp only [eps]; grind

/-! ## C. The gradient field of tex lines 362-370 -/

/-- Z = (-2 d, 4 d) (tex line 363).  Its action on delta. -/
def Zfield (d : Rat) : Pt := (-2 * d, 4 * d)

theorem delta_under_Z (d : Rat) : lieDelta (Zfield d) = -10 * d := by
  simp only [lieDelta, Zfield]; grind

/-- U = delta^2 / 5 (tex line 369).  dU/dt = (2 delta / 5) * delta'. -/
theorem U_rate (d : Rat) : (2 * d / 5) * (lieDelta (Zfield d)) = -20 * (d * d / 5) := by
  rw [delta_under_Z]; grind

/-- V3 claims U' = -4 U (tex line 370).  That fails whenever delta != 0. -/
theorem claimed_rate_wrong (d : Rat) (h : d ≠ 0) :
    (2 * d / 5) * (lieDelta (Zfield d)) ≠ -4 * (d * d / 5) := by
  rw [U_rate]
  intro e
  apply h
  have : d * d = 0 := by grind
  grind

/-- With the field divided by |grad delta|^2 = 5, the rate -4 is correct:
    this is the normalization V3 needs but does not state. -/
theorem rescaled_rate (d : Rat) :
    (2 * d / 5) * (lieDelta (Zfield d) / 5) = -4 * (d * d / 5) := by
  rw [delta_under_Z]; grind

/-! ## D. Torque at (r, z) = (3/2, 0) for V3's equation (1.2)

  Equations (tex lines 95-97), at z = 0 where e^{-z} = 1:
    rdot  = r (1 - r^2) + 2 (r - 1)
    zdot  = r^2 - 2 (r - 1)^2
    Omega = thetadot = 1 - 2 (r - 1) / r
  Hand-derived partials at z = 0 (NOT kernel-derived):
    dOmega/dr = -2 / r^2        dOmega/dz = +2 (r - 1) / r
-/

def rdot (r : Rat) : Rat := r * (1 - r * r) + 2 * (r - 1)
def zdot (r : Rat) : Rat := r * r - 2 * (r - 1) * (r - 1)
def Omega (r : Rat) : Rat := 1 - 2 * (r - 1) / r
def Omegadot (r : Rat) : Rat := (-2 / (r * r)) * rdot r + (2 * (r - 1) / r) * zdot r

/-- Angular momentum L = r^2 Omega and its torque by the product rule. -/
def torque (r : Rat) : Rat := 2 * r * rdot r * Omega r + r * r * Omegadot r

/-- Same torque by a second route: L = r^2 - 2 r (r - 1) e^{-z}, so at z = 0
    dL/dt = (2 - 2 r) rdot + 2 r (r - 1) zdot. -/
def torque2 (r : Rat) : Rat := (2 - 2 * r) * rdot r + 2 * r * (r - 1) * zdot r

theorem rdot_at : rdot (3 / 2) = -7 / 8 := by simp only [rdot]; grind
theorem zdot_at : zdot (3 / 2) = 7 / 4 := by simp only [zdot]; grind
theorem Omega_at : Omega (3 / 2) = 1 / 3 := by simp only [Omega]; grind
theorem Omegadot_at : Omegadot (3 / 2) = 35 / 18 := by
  simp only [Omegadot, rdot, zdot]; grind
theorem L_at : (3 / 2 : Rat) * (3 / 2) * Omega (3 / 2) = 3 / 4 := by
  rw [Omega_at]; grind
theorem torque_V3_at : torque (3 / 2) = 7 / 2 := by
  simp only [torque, rdot, Omega, Omegadot, zdot]; grind
/-- LAW3M (theta' = 1): torque = 2 r rdot. -/
theorem torque_LAW3M_at : 2 * (3 / 2 : Rat) * rdot (3 / 2) = -21 / 8 := by
  simp only [rdot]; grind
/-- The two models have opposite torque signs at this state. -/
theorem torque_signs_opposite :
    2 * (3 / 2 : Rat) * rdot (3 / 2) < 0 ∧ 0 < torque (3 / 2) := by
  constructor
  · simp only [rdot]; grind
  · simp only [torque, rdot, Omega, Omegadot, zdot]; grind
/-- Both routes agree at the state (independent check of Omegadot). -/
theorem torque_routes_agree_at : torque (3 / 2) = torque2 (3 / 2) := by
  simp only [torque, torque2, rdot, Omega, Omegadot, zdot]; grind
/-- ... and for every r != 0 (polynomial/rational identity). -/
theorem torque_routes_agree (r : Rat) (h : r ≠ 0) : torque r = torque2 r := by
  simp only [torque, torque2, rdot, Omega, Omegadot, zdot]
  have : r * r ≠ 0 := by grind
  grind

/-! ## E. A coupling with transverse exponent exactly -3

  On the cover, take the master-slave-or-mutual family, with an arbitrary
  coupling function s (sine on the torus):
      theta1' = 1 + a * s (eps),   theta2' = 2 - b * s (eps).
  The uncoupled frequencies (1, 2) are exactly resonant in eps.
-/

def coupled (a b : Rat) (s : Rat → Rat) (p : Pt) : Pt :=
  (1 + a * s (eps p), 2 - b * s (eps p))

/-- eps' = -(b + 2a) s(eps), for ANY coupling function s. -/
theorem eps_coupled (a b : Rat) (s : Rat → Rat) (p : Pt) :
    lieEps (coupled a b s p) = -(b + 2 * a) * s (eps p) := by
  simp only [lieEps, coupled]; grind

/-- The zero set of eps is invariant if s 0 = 0. -/
theorem eps_zero_stays (a b : Rat) (s : Rat → Rat) (hs : s 0 = 0) (p : Pt)
    (hp : eps p = 0) : lieEps (coupled a b s p) = 0 := by
  rw [eps_coupled, hp, hs]; grind

/-- Linear coupling (s = id on the cover): eps' = -(b + 2a) eps. -/
theorem eps_linear (a b : Rat) (p : Pt) :
    lieEps (coupled a b id p) = -(b + 2 * a) * eps p := eps_coupled a b id p

/-- Exponent -3 exactly when b + 2a = 3.  Master-slave (a, b) = (0, 3),
    mutual (1, 1), and (3/2, 0) all qualify. -/
theorem exponent_minus_three (a b : Rat) (h : b + 2 * a = 3) (p : Pt) :
    lieEps (coupled a b id p) = -3 * eps p := by
  rw [eps_linear, h]

theorem master_slave_exponent (p : Pt) : lieEps (coupled 0 3 id p) = -3 * eps p :=
  exponent_minus_three 0 3 (by grind) p
theorem mutual_exponent (p : Pt) : lieEps (coupled 1 1 id p) = -3 * eps p :=
  exponent_minus_three 1 1 (by grind) p

/-- The coupling is not needed to be nonzero to get a different exponent:
    with no coupling the exponent is 0 (section B). -/
theorem uncoupled_neutral (p : Pt) : lieEps (coupled 0 0 id p) = 0 := by
  rw [eps_linear]; grind

end PhaseDrift

#print axioms PhaseDrift.delta_rate
#print axioms PhaseDrift.delta_flow
#print axioms PhaseDrift.decay_ode_false
#print axioms PhaseDrift.gamma12_not_invariant
#print axioms PhaseDrift.no_multiplier
#print axioms PhaseDrift.delta_invariant_iff
#print axioms PhaseDrift.deposited_not_delta_resonant
#print axioms PhaseDrift.eps_rate
#print axioms PhaseDrift.eps_flow
#print axioms PhaseDrift.eps_zero_invariant
#print axioms PhaseDrift.eps_not_attracting
#print axioms PhaseDrift.delta_under_Z
#print axioms PhaseDrift.U_rate
#print axioms PhaseDrift.claimed_rate_wrong
#print axioms PhaseDrift.rescaled_rate
#print axioms PhaseDrift.rdot_at
#print axioms PhaseDrift.zdot_at
#print axioms PhaseDrift.Omega_at
#print axioms PhaseDrift.Omegadot_at
#print axioms PhaseDrift.L_at
#print axioms PhaseDrift.torque_V3_at
#print axioms PhaseDrift.torque_LAW3M_at
#print axioms PhaseDrift.torque_signs_opposite
#print axioms PhaseDrift.torque_routes_agree_at
#print axioms PhaseDrift.torque_routes_agree
#print axioms PhaseDrift.eps_coupled
#print axioms PhaseDrift.eps_zero_stays
#print axioms PhaseDrift.eps_linear
#print axioms PhaseDrift.exponent_minus_three
#print axioms PhaseDrift.master_slave_exponent
#print axioms PhaseDrift.mutual_exponent
#print axioms PhaseDrift.uncoupled_neutral
