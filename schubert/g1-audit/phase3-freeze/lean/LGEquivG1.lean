import Mathlib
import LGFinal
import LGNonVacuity

/-!
# LGEquivG1 (DISPOSABLE PHASE III FILE; not part of the frozen v9 corpus)

For an arbitrary function `H`, the hypothesis `GeomIdW H` of `theorem11a_geom_only` is equivalent to its conclusion.
Uses only `algCharW_proved` (via `theorem11a_geom_only`) and `card_ind_eq`.
-/
namespace DM3LG
variable {m : ℕ}

theorem geomIdW_iff_count (H : Finset (Fin m) → ℕ → ℕ) :
    GeomIdW H ↔ ∀ (S0 : Finset (Fin m)) (j : ℕ), 1 ≤ j → H S0 j = Nat.card (MonoParityMap j (Dg S0)) := by
  constructor
  · intro hG S0 j hj
    exact theorem11a_geom_only H hG S0 hj
  · intro h S0 j hj L hL
    have h1 : H S0 j = Nat.card (IndPath j S0) := by
      rw [h S0 j hj, card_ind_eq hj]
    rw [algCharW_proved S0 j hj L hL]
    exact_mod_cast h1

/-- Corollary: the predicate `GeomIdW` is satisfied by exactly one function on `1 ≤ j`. -/
theorem geomIdW_unique {H H' : Finset (Fin m) → ℕ → ℕ} (h : GeomIdW H) (h' : GeomIdW H') :
    ∀ S0 j, 1 ≤ j → H S0 j = H' S0 j := by
  intro S0 j hj
  rw [(geomIdW_iff_count H).1 h S0 j hj, (geomIdW_iff_count H').1 h' S0 j hj]

end DM3LG
