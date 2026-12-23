import Mathlib
import Orthogenesis.Collatz.SpectralMirror.UnrollRecursion

/-!
# Elementary uniqueness of the stationary law (blind draft, never compiled)

Abstract: finite `X`, bijection `A`, map `B`.  If two stationary weights `p`, `q` have the same
`B`-pushforward (`hB`: equal fibre sums over `{y | B y = x}`), then `p = q`.  Proof: by the predecessor form,
`d = p - q` satisfies `d x = d (A.symm x) / 2`; at a maximizer of `|d|` this forces `|d| = 0`.

In the Collatz setting `B_m` factors through reduction mod `3^(m-1)`, so `hB` follows from agreement of the
reductions (induction on `m`).  That induction, the fact that reductions of stationary laws are stationary,
and existence are NOT formalized here.
-/

namespace RamanujanJordan.StationaryUnique

open RamanujanJordan.UnrollRecursion

variable {X : Type*} [Fintype X] [DecidableEq X]

theorem stat_unique [Nonempty X] (p q : X → ℝ) (A : X ≃ X) (B : X → X)
    (statp : ∀ h : X → ℝ, ∑ x, p x * ((h (A x) + h (B x)) / 2) = ∑ x, p x * h x)
    (statq : ∀ h : X → ℝ, ∑ x, q x * ((h (A x) + h (B x)) / 2) = ∑ x, q x * h x)
    (hB : ∀ x, ∑ y ∈ Finset.univ.filter (fun y => B y = x), p y
            = ∑ y ∈ Finset.univ.filter (fun y => B y = x), q y) :
    p = q := by
  have hd : ∀ x, p x - q x = (p (A.symm x) - q (A.symm x)) / 2 := by
    intro x
    have h1 := pred_form_of_stat p A B statp x
    have h2 := pred_form_of_stat q A B statq x
    have h3 := hB x
    linarith
  obtain ⟨x0, _, hx0⟩ :=
    Finset.exists_max_image Finset.univ (fun x => |p x - q x|) Finset.univ_nonempty
  have hmax : ∀ y, |p y - q y| ≤ |p x0 - q x0| := fun y => hx0 y (Finset.mem_univ y)
  have hm : |p x0 - q x0| ≤ |p x0 - q x0| / 2 := by
    have h1 := abs_le.mp (hmax (A.symm x0))
    have h2 := hd x0
    rw [abs_le]
    constructor <;> linarith [h1.1, h1.2]
  have hm0 : |p x0 - q x0| = 0 := le_antisymm (by linarith) (abs_nonneg _)
  funext x
  have h5 : |p x - q x| ≤ 0 := by
    have := hmax x
    linarith
  have h6 : p x - q x = 0 := abs_nonpos_iff.mp h5
  linarith

end RamanujanJordan.StationaryUnique
