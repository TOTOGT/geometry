import Mathlib

/-!
# Unrolled stationary recursion: abstract finite lemmas (blind draft, never compiled)

Phase VIII-F, step 1 of the stationary-law bridge.  Everything here is abstract: a finite set `X`, a weight
`p`, a bijection `A` ("halve") and a map `B` ("3x+1 over 2").  No modular arithmetic and no Collatz-specific
fact appears; the instantiation to `Z/3^a` and the marginal-consistency hypothesis are NOT formalized here.

* `pred_form_of_stat`: stationarity for all test functions gives the predecessor form
  `p x0 = (p (A.symm x0) + sum over {y | B y = x0} of p y) / 2`.
* `unroll_iter`: if `p x = p (d x)/2 + r x/2` for all `x`, then `p x` equals the first `n` terms of the
  geometric unrolling plus `(1/2)^n * p (d^[n] x)`.
* `unroll_periodic`: if `d^[N] x = x` then `(1 - (1/2)^N) * p x` equals the first `N` terms (a closed form).
-/

namespace RamanujanJordan.UnrollRecursion

variable {X : Type*} [Fintype X] [DecidableEq X]

theorem pred_form_of_stat (p : X → ℝ) (A : X ≃ X) (B : X → X)
    (stat : ∀ h : X → ℝ, ∑ x, p x * ((h (A x) + h (B x)) / 2) = ∑ x, p x * h x)
    (x0 : X) :
    p x0 = (p (A.symm x0) + ∑ y ∈ Finset.univ.filter (fun y => B y = x0), p y) / 2 := by
  have hs := stat (fun y => if y = x0 then (1 : ℝ) else 0)
  have hR : ∑ x, p x * (if x = x0 then (1 : ℝ) else 0) = p x0 := by
    simp
  have hA : ∑ x, p x * (if A x = x0 then (1 : ℝ) else 0) = p (A.symm x0) := by
    have : ∀ x, (if A x = x0 then (1 : ℝ) else 0) = if x = A.symm x0 then 1 else 0 := by
      intro x
      simp [Equiv.apply_eq_iff_eq_symm_apply]
    simp [this]
  have hB : ∑ x, p x * (if B x = x0 then (1 : ℝ) else 0)
      = ∑ y ∈ Finset.univ.filter (fun y => B y = x0), p y := by
    rw [Finset.sum_filter]
    exact Finset.sum_congr rfl (fun x _ => by split_ifs <;> simp)
  have hsplit : ∑ x, p x * (((if A x = x0 then (1 : ℝ) else 0) + (if B x = x0 then (1 : ℝ) else 0)) / 2)
      = (∑ x, p x * (if A x = x0 then (1 : ℝ) else 0)
          + ∑ x, p x * (if B x = x0 then (1 : ℝ) else 0)) / 2 := by
    rw [← Finset.sum_add_distrib, Finset.sum_div]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  rw [hsplit, hA, hB, hR] at hs
  linarith

theorem unroll_iter (p r : X → ℝ) (d : X → X)
    (hrec : ∀ x, p x = p (d x) / 2 + r x / 2) :
    ∀ (n : ℕ) (x : X),
      p x = ∑ k ∈ Finset.range n, (1 / 2 : ℝ) ^ (k + 1) * r (d^[k] x)
            + (1 / 2 : ℝ) ^ n * p (d^[n] x) := by
  intro n
  induction n with
  | zero => intro x; simp
  | succ n ih =>
    intro x
    have h1 := ih x
    have h2 := hrec (d^[n] x)
    rw [Function.iterate_succ_apply', Finset.sum_range_succ]
    rw [h2] at h1
    rw [h1]
    ring

theorem unroll_periodic (p r : X → ℝ) (d : X → X)
    (hrec : ∀ x, p x = p (d x) / 2 + r x / 2) (N : ℕ) (x : X) (hd : d^[N] x = x) :
    (1 - (1 / 2 : ℝ) ^ N) * p x
      = ∑ k ∈ Finset.range N, (1 / 2 : ℝ) ^ (k + 1) * r (d^[k] x) := by
  have h := unroll_iter p r d hrec N x
  rw [hd] at h
  linear_combination h

end RamanujanJordan.UnrollRecursion
