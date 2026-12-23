import Mathlib

/-!
# Reduction sends stationary weights to stationary weights (blind draft, never compiled)

Abstract: `f : X → Y` is equivariant (`f (A x) = A' (f x)`, `f (B x) = B' (f x)`).  If `p` is stationary for
`(A, B)` on `X`, then its pushforward `q y = sum over {x | f x = y} of p x` is stationary for `(A', B')` on `Y`.
Not formalized here: the instantiation `f = reduction Z/3^m -> Z/3^(m-1)`.
-/

namespace RamanujanJordan.Pushforward

variable {X Y : Type*} [Fintype X] [Fintype Y] [DecidableEq Y]

theorem pushforward_sum (f : X → Y) (p : X → ℝ) (g : Y → ℝ) :
    ∑ y, (∑ x ∈ Finset.univ.filter (fun x => f x = y), p x) * g y = ∑ x, p x * g (f x) := by
  have h1 : ∑ y, (∑ x ∈ Finset.univ.filter (fun x => f x = y), p x) * g y
      = ∑ y, ∑ x ∈ Finset.univ.filter (fun x => f x = y), p x * g (f x) := by
    refine Finset.sum_congr rfl (fun y _ => ?_)
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl (fun x hx => ?_)
    rw [(Finset.mem_filter.mp hx).2]
  rw [h1]
  exact Finset.sum_fiberwise Finset.univ f (fun x => p x * g (f x))

theorem pushforward_stat (f : X → Y) (A B : X → X) (A' B' : Y → Y)
    (hA : ∀ x, f (A x) = A' (f x)) (hB : ∀ x, f (B x) = B' (f x)) (p : X → ℝ)
    (stat : ∀ h : X → ℝ, ∑ x, p x * ((h (A x) + h (B x)) / 2) = ∑ x, p x * h x)
    (h : Y → ℝ) :
    ∑ y, (∑ x ∈ Finset.univ.filter (fun x => f x = y), p x) * ((h (A' y) + h (B' y)) / 2)
      = ∑ y, (∑ x ∈ Finset.univ.filter (fun x => f x = y), p x) * h y := by
  rw [pushforward_sum f p (fun y => (h (A' y) + h (B' y)) / 2), pushforward_sum f p h]
  have key := stat (fun x => h (f x))
  have e : ∀ x, (h (f (A x)) + h (f (B x))) / 2 = (h (A' (f x)) + h (B' (f x))) / 2 := by
    intro x
    rw [hA x, hB x]
  simpa only [e] using key

end RamanujanJordan.Pushforward
