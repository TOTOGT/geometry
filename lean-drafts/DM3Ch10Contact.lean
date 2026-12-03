/-
  DM3Ch10Contact.lean -- Book IV, Chapter 10 toy contact system, formalized.
  Worker B, 2026-12-03.  STATUS WHEN WRITTEN: hand-derived, NEVER COMPILED.
  The first CI run is the first kernel verdict; repair only against its output.

  SCOPE.  Exactly the Chapter 10 system and nothing else:
      alpha = dz - r^2 dtheta   on (r,theta,z),   Reeb field R = d/dz,
      X = (rdot, thetadot, zdot) with
          rdot     = (r-1) (2 e^{-z} - r (r+1)),
          thetadot = 1,
          zdot     = r^2 - 2 (r-1)^2 e^{-z}.
  This file does NOT define a multi-flux architecture, the operators
  C, K, F, U, T, or any attractor claim.  No multi-flux architecture was found
  in the sources read (see GTCT-SAT-01-REPORT-v1.md, Item 8).

  WHAT THE THEOREMS SAY (so the names can be checked against the statements):
    * alpha_eval_dm3        alpha(X) = -2 (r-1)^2 e^{-z}  (exact)
    * horizontal_iff_unit_radius   alpha(X)=0  <->  r=1
    * dm3_ne_reeb           X is nowhere a multiple of R
    * unit_cylinder_tangent X(1,z) = (0,1,1)
    * helix_solves_ode / helix_is_legendrian  the curve (1, th0+t, z0+t) solves
                            the flow and is tangent to ker alpha (Legendrian
                            helix, NOT a Reeb orbit)
    * transverse_exact_expansion  rdot = -2(1-e^{-z})u - 3u^2 - u^3, u=r-1
    * variational_explicit_solution  closed-form solution of the linearization
                            xi' = -2(1-e^{-(z0+t)}) xi about the helix
    * variational_exponential_bound  |xi(t)| <= e^{2e^{-z0}} e^{-2t} |xi0|
                            LINEAR decay only; says nothing about global
                            nonlinear attraction.
    * reeb_alpha / reeb_interior / reeb_unique  R=(0,0,1) is the Reeb field
                            (alpha(R)=1, i_R d alpha = 0, unique for r /= 0).
-/
import Mathlib

namespace DM3Ch10

open Real

/-- Tangent vector at a point, components (d/dr, d/dtheta, d/dz). -/
abbrev Vec := ℝ × ℝ × ℝ

/-- alpha = dz - r^2 dtheta evaluated on a vector at radius r. -/
def alpha (r : ℝ) (v : Vec) : ℝ := v.2.2 - r ^ 2 * v.2.1

/-- d alpha = -2 r dr ∧ dtheta, as a bilinear form at radius r. -/
def dalpha (r : ℝ) (u v : Vec) : ℝ := -2 * r * (u.1 * v.2.1 - u.2.1 * v.1)

/-- The Reeb candidate d/dz. -/
def reeb : Vec := (0, 0, 1)

/-- The Chapter 10 vector field at (r, z). -/
noncomputable def X (r z : ℝ) : Vec :=
  ((r - 1) * (2 * exp (-z) - r * (r + 1)), 1, r ^ 2 - 2 * (r - 1) ^ 2 * exp (-z))

theorem reeb_alpha (r : ℝ) : alpha r reeb = 1 := by
  simp [alpha, reeb]

theorem reeb_interior (r : ℝ) (v : Vec) : dalpha r reeb v = 0 := by
  simp [dalpha, reeb]

theorem reeb_unique (r : ℝ) (hr : r ≠ 0) (R : Vec)
    (h1 : alpha r R = 1) (h2 : ∀ v, dalpha r R v = 0) : R = reeb := by
  obtain ⟨a, b, c⟩ := R
  have hb : -2 * r * (a * 1 - b * 0) = 0 := h2 (0, 1, 0)
  have ha : -2 * r * (a * 0 - b * 1) = 0 := h2 (1, 0, 0)
  have h1' : c - r ^ 2 * b = 1 := h1
  have ra : r * a = 0 := by linarith
  have rb : r * b = 0 := by linarith
  have a0 : a = 0 := (mul_eq_zero.mp ra).resolve_left hr
  have b0 : b = 0 := (mul_eq_zero.mp rb).resolve_left hr
  have c1 : c = 1 := by rw [b0] at h1'; linarith
  rw [a0, b0, c1]
  rfl

theorem alpha_eval_dm3 (r z : ℝ) :
    alpha r (X r z) = -2 * (r - 1) ^ 2 * exp (-z) := by
  simp only [alpha, X]
  ring

theorem horizontal_iff_unit_radius (r z : ℝ) :
    alpha r (X r z) = 0 ↔ r = 1 := by
  rw [alpha_eval_dm3]
  constructor
  · intro h
    have hp : 0 < exp (-z) := exp_pos _
    have h' : (r - 1) ^ 2 * exp (-z) = 0 := by linarith
    rcases mul_eq_zero.mp h' with h0 | h0
    · have : r - 1 = 0 := pow_eq_zero_iff (two_ne_zero) |>.mp h0
      linarith
    · exact absurd h0 hp.ne'
  · intro h
    subst h
    norm_num

theorem dm3_ne_reeb (r z c : ℝ) : X r z ≠ c • reeb := by
  intro h
  have := congrArg (fun v : Vec => v.2.1) h
  simp [X, reeb] at this

theorem unit_cylinder_tangent (z : ℝ) : X 1 z = (0, 1, 1) := by
  refine Prod.ext ?_ (Prod.ext ?_ ?_) <;> simp [X]

/-- The helix (1, th0 + t, z0 + t) solves the flow componentwise. -/
theorem helix_solves_ode (th0 z0 t : ℝ) :
    HasDerivAt (fun _ : ℝ => (1 : ℝ)) (X 1 (z0 + t)).1 t ∧
    HasDerivAt (fun s : ℝ => th0 + s) (X 1 (z0 + t)).2.1 t ∧
    HasDerivAt (fun s : ℝ => z0 + s) (X 1 (z0 + t)).2.2 t := by
  have e := unit_cylinder_tangent (z0 + t)
  rw [e]
  exact ⟨hasDerivAt_const t (1 : ℝ), (hasDerivAt_id t).const_add th0,
    (hasDerivAt_id t).const_add z0⟩

/-- The velocity of the helix lies in ker alpha at r = 1, yet the velocity
is not a multiple of the Reeb field: a Legendrian helix, not a Reeb orbit. -/
theorem helix_is_legendrian (z0 t : ℝ) :
    alpha 1 (X 1 (z0 + t)) = 0 ∧ ∀ c : ℝ, X 1 (z0 + t) ≠ c • reeb :=
  ⟨(horizontal_iff_unit_radius 1 (z0 + t)).mpr rfl, fun c => dm3_ne_reeb 1 (z0 + t) c⟩

theorem transverse_exact_expansion (r z : ℝ) :
    (X r z).1 = -2 * (1 - exp (-z)) * (r - 1) - 3 * (r - 1) ^ 2 - (r - 1) ^ 3 := by
  simp only [X]
  ring

/-- Closed-form solution of xi' = -2 (1 - e^{-(z0+t)}) xi. -/
noncomputable def xi (ξ0 z0 t : ℝ) : ℝ :=
  ξ0 * exp (-2 * t + 2 * exp (-z0) * (1 - exp (-t)))

theorem xi_zero (ξ0 z0 : ℝ) : xi ξ0 z0 0 = ξ0 := by
  simp [xi]

theorem variational_explicit_solution (ξ0 z0 t : ℝ) :
    HasDerivAt (xi ξ0 z0) (-2 * (1 - exp (-(z0 + t))) * xi ξ0 z0 t) t := by
  have h1 : HasDerivAt (fun s : ℝ => -s) (-1) t := (hasDerivAt_id t).neg
  have h2 : HasDerivAt (fun s : ℝ => exp (-s)) (exp (-t) * (-1)) t := h1.exp
  have h3 : HasDerivAt (fun s : ℝ => -2 * s + 2 * exp (-z0) * (1 - exp (-s)))
      (-2 + 2 * exp (-z0) * exp (-t)) t := by
    have h := ((hasDerivAt_id' t).const_mul (-2 : ℝ)).add
      ((h2.const_sub (1 : ℝ)).const_mul (2 * exp (-z0)))
    refine h.congr_deriv ?_
    ring
  have h4 : HasDerivAt (xi ξ0 z0)
      (ξ0 * (exp (-2 * t + 2 * exp (-z0) * (1 - exp (-t))) *
        (-2 + 2 * exp (-z0) * exp (-t)))) t := (h3.exp).const_mul ξ0
  have e : exp (-(z0 + t)) = exp (-z0) * exp (-t) := by rw [neg_add, exp_add]
  refine h4.congr_deriv ?_
  unfold xi
  rw [e]
  ring

theorem variational_exponential_bound (ξ0 z0 t : ℝ) :
    |xi ξ0 z0 t| ≤ exp (2 * exp (-z0)) * exp (-2 * t) * |ξ0| := by
  unfold xi
  rw [abs_mul, abs_of_pos (exp_pos _)]
  have hp : 0 ≤ 2 * exp (-z0) * exp (-t) := by positivity
  have hle : exp (-2 * t + 2 * exp (-z0) * (1 - exp (-t)))
      ≤ exp (2 * exp (-z0)) * exp (-2 * t) := by
    rw [← exp_add]
    apply exp_le_exp.mpr
    nlinarith [hp]
  calc |ξ0| * exp (-2 * t + 2 * exp (-z0) * (1 - exp (-t)))
      ≤ |ξ0| * (exp (2 * exp (-z0)) * exp (-2 * t)) :=
        mul_le_mul_of_nonneg_left hle (abs_nonneg ξ0)
    _ = exp (2 * exp (-z0)) * exp (-2 * t) * |ξ0| := by ring

end DM3Ch10
