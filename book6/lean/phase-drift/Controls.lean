import PhaseDrift
open PhaseDrift
-- Each of these is FALSE and must be rejected by the kernel pipeline.
example : lieDelta Y12 = -2 := by simp only [lieDelta, Y12]; grind
example : ∀ p : Pt, lieDelta Y12 = -3 * delta p := by
  intro p; simp only [lieDelta, Y12, delta]; grind
example (d : Rat) : (2 * d / 5) * (lieDelta (Zfield d)) = -4 * (d * d / 5) := by
  rw [delta_under_Z]; grind
example : torque (3/2) = -21/8 := by simp only [torque, rdot, Omega, Omegadot, zdot]; grind
example : lieEps Y12 = -3 := by simp only [lieEps, Y12]; grind
