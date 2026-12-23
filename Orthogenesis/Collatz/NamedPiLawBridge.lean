import Orthogenesis.Collatz.MarginalConsistency
import Orthogenesis.Collatz.SpectralMirror.RateSandwich

/-!
# Named public stationary-law bridge
The spectral source is mirrored from TOTOGT/Collatz-Spectral-Geometry
a51b94a51fc557d3f4dfcd8325f3f32089248a6e (imports relocated only).
No spectral enclosure constants are assumed.  The named probability is the
actual RateSandwich.piLaw, not a new choice of stationary distribution.
-/

open scoped BigOperators
namespace ShortcutSelection
open RamanujanJordan.CollatzTower RamanujanJordan.RateSandwich

theorem piLaw_stp_stationary (a : ℕ) (g : ZMod (3 ^ a) → ℝ) :
    ∑ y, piLaw a y * ((g (stp (half a) false y) + g (stp (half a) true y)) / 2) =
      ∑ y, piLaw a y * g y := by
  simpa [stp, A, B, RamanujanJordan.HalvingTower.halveEquiv_apply,
    RamanujanJordan.HalvingTower.bMap] using piLaw_stat a g

/-- The arbitrary reduction, not just a one-level reduction, preserves the
named spectral law. The proof uses stationarity at the reduced modulus
and uniqueness there, with no restriction on b. -/
theorem piLaw_marginal (a b : ℕ) (z : ZMod (3 ^ (a - b))) :
    marginalWeight (piLaw a) b z = piLaw (a - b) z := by
  have hhalf : reduceOdd a b (half a) = half (a - b) :=
    RamanujanJordan.HalvingTower.halve_hom (reduceOdd a b)
      (half a) (half (a - b)) (half_spec a) (half_spec (a - b))
  have hs := marginalWeight_stationary (half a) (piLaw a)
    (piLaw_stp_stationary a) b
  rw [hhalf] at hs
  have hspec : ∀ g : ZMod (3 ^ (a - b)) → ℝ,
      ∑ x, marginalWeight (piLaw a) b x *
        ((g (A (a - b) x) + g (B (a - b) x)) / 2) =
          ∑ x, marginalWeight (piLaw a) b x * g x := by
    intro g
    simpa [stp, A, B, RamanujanJordan.HalvingTower.halveEquiv_apply,
      RamanujanJordan.HalvingTower.bMap] using hs g
  have he := collatz_stationary_unique (a - b) (marginalWeight (piLaw a) b)
    (piLaw (a - b)) hspec (piLaw_stat (a - b))
    (marginalWeight_sum (piLaw a) (piLaw_mass a) b) (piLaw_mass (a - b))
  exact congrFun he z

/-- C2 using the actual public spectral piLaw, with no separate
marginal-consistency hypothesis. -/
theorem block_tv_sharp_piLaw (a : ℕ) (g : ZMod (3 ^ a) → ℝ)
    (hg0 : ∀ y, 0 ≤ g y) (hg1 : ∀ y, g y ≤ 1) (N : ℤ) (n : ℕ) :
    |(1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), g (((Tn n x : ℤ)) : ZMod (3 ^ a))
      - ∑ y, piLaw a y * g y|
    ≤ (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n),
      (if odd (itin n x) < a then
        1 - piLaw (a - odd (itin n x)) (reduceOdd a (odd (itin n x)) (x : ZMod (3 ^ a)))
       else 0) := by
  exact block_tv_sharp_of_consistent (half a) (half_spec a) piLaw
    (piLaw_nonneg a) (piLaw_mass a) (piLaw_stp_stationary a)
    (fun b _ z => piLaw_marginal a b z) g hg0 hg1 N n

end ShortcutSelection
