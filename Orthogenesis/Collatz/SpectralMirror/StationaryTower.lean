import Mathlib
import Orthogenesis.Collatz.SpectralMirror.UnrollRecursion
import Orthogenesis.Collatz.SpectralMirror.StationaryUnique
import Orthogenesis.Collatz.SpectralMirror.Pushforward

/-!
# Uniqueness of stationary laws along a tower (blind draft, never compiled)

Phase VIII-F, bridge modules 2 and 3 in abstract form.  A tower of finite types `X m` with reduction maps
`ρ m : X (m+1) → X m`, bijections `A m` (halve) and maps `B m` (3x+1 over 2) such that

* `hA`, `hB`: `ρ` commutes with `A` and `B`;
* `hfac`: `B (m+1)` factors through the reduction: `B (m+1) y = β m (ρ m y)`;
* `X 0` is a single point.

Then at every level there is at most one stationary weight of total mass 1 (`tower_unique`), by induction on `m`:
pushing a stationary weight down one level gives a stationary weight (module `Pushforward`), equal pushforwards
give equal `B`-fibre sums (`fibre_sum_factor`), and `stat_unique` closes the step.

NOT formalized here: the concrete instantiation (`X m = Z/3^m`, `A x = x/2`, `B x = (3x+1)/2`, the reduction, and the
proof that `B` factors through it), and existence of a stationary weight.
-/

namespace RamanujanJordan.StationaryTower

open RamanujanJordan.StationaryUnique RamanujanJordan.Pushforward

theorem fibre_sum_factor {X Z W : Type*} [Fintype X] [Fintype Z] [Fintype W]
    [DecidableEq X] [DecidableEq Z] [DecidableEq W]
    (ρ : X → Z) (β : Z → W) (p : X → ℝ) (w : W) :
    ∑ y ∈ Finset.univ.filter (fun y => β (ρ y) = w), p y
      = ∑ z ∈ Finset.univ.filter (fun z => β z = w),
          ∑ y ∈ Finset.univ.filter (fun y => ρ y = z), p y := by
  have hmaps : ∀ i ∈ Finset.univ.filter (fun y => β (ρ y) = w),
      ρ i ∈ Finset.univ.filter (fun z => β z = w) := by
    intro i hi
    simpa using hi
  have key := Finset.sum_fiberwise_of_maps_to hmaps p
  rw [← key]
  refine Finset.sum_congr rfl (fun z hz => ?_)
  have hzz : β z = w := (Finset.mem_filter.mp hz).2
  refine Finset.sum_congr ?_ (fun _ _ => rfl)
  ext y
  simp only [Finset.mem_filter, Finset.mem_univ, true_and]
  constructor
  · rintro ⟨_, h⟩
    exact h
  · intro h
    exact ⟨by rw [h]; exact hzz, h⟩

theorem tower_unique {X : ℕ → Type*} [∀ m, Fintype (X m)] [∀ m, DecidableEq (X m)]
    (ρ : ∀ m, X (m + 1) → X m) (A : ∀ m, X m ≃ X m) (B : ∀ m, X m → X m)
    (β : ∀ m, X m → X (m + 1))
    (hA : ∀ m y, ρ m (A (m + 1) y) = A m (ρ m y))
    (hB : ∀ m y, ρ m (B (m + 1) y) = B m (ρ m y))
    (hfac : ∀ m y, B (m + 1) y = β m (ρ m y))
    (h0 : Subsingleton (X 0)) :
    ∀ (m : ℕ) (p q : X m → ℝ),
      (∀ h : X m → ℝ, ∑ x, p x * ((h (A m x) + h (B m x)) / 2) = ∑ x, p x * h x) →
      (∀ h : X m → ℝ, ∑ x, q x * ((h (A m x) + h (B m x)) / 2) = ∑ x, q x * h x) →
      ∑ x, p x = 1 → ∑ x, q x = 1 → p = q := by
  intro m
  induction m with
  | zero =>
    intro p q _ _ hp hq
    funext x
    have h1 : ∑ a, p a = p x := Fintype.sum_subsingleton p x
    have h2 : ∑ a, q a = q x := Fintype.sum_subsingleton q x
    linarith
  | succ m ih =>
    intro p q statp statq hp hq
    haveI : Nonempty (X (m + 1)) := by
      by_contra hne
      rw [not_nonempty_iff] at hne
      have : ∑ x, p x = 0 := by simp
      linarith
    let pp : X m → ℝ := fun z => ∑ y ∈ Finset.univ.filter (fun y => ρ m y = z), p y
    let qq : X m → ℝ := fun z => ∑ y ∈ Finset.univ.filter (fun y => ρ m y = z), q y
    have spp : ∀ h : X m → ℝ, ∑ x, pp x * ((h (A m x) + h (B m x)) / 2) = ∑ x, pp x * h x :=
      pushforward_stat (ρ m) (A (m + 1)) (B (m + 1)) (A m) (B m) (hA m) (hB m) p statp
    have sqq : ∀ h : X m → ℝ, ∑ x, qq x * ((h (A m x) + h (B m x)) / 2) = ∑ x, qq x * h x :=
      pushforward_stat (ρ m) (A (m + 1)) (B (m + 1)) (A m) (B m) (hA m) (hB m) q statq
    have mp : ∑ x, pp x = 1 := by
      have := Finset.sum_fiberwise Finset.univ (ρ m) p
      simpa [pp, hp] using this
    have mq : ∑ x, qq x = 1 := by
      have := Finset.sum_fiberwise Finset.univ (ρ m) q
      simpa [qq, hq] using this
    have hpq : pp = qq := ih pp qq spp sqq mp mq
    have hBeq : ∀ x, ∑ y ∈ Finset.univ.filter (fun y => B (m + 1) y = x), p y
        = ∑ y ∈ Finset.univ.filter (fun y => B (m + 1) y = x), q y := by
      intro x
      have e1 := fibre_sum_factor (ρ m) (β m) p x
      have e2 := fibre_sum_factor (ρ m) (β m) q x
      have c : ∀ y, B (m + 1) y = β m (ρ m y) := hfac m
      simp only [c]
      rw [e1, e2]
      refine Finset.sum_congr rfl (fun z _ => ?_)
      exact congrFun hpq z
    exact stat_unique p q (A (m + 1)) (B (m + 1)) statp statq hBeq

end RamanujanJordan.StationaryTower
