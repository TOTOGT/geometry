import HeatLoss
import Mathlib.Topology.Algebra.InfiniteSum.Real
namespace HeatLoss
theorem infiniteRecovery (A s x n : ℕ → ℝ) (B α β : ℝ)
    (ha : ∀ i, 0 ≤ A i) (hb : 0 ≤ B) (hd : ∀ i, 1 ≤ A i+B*(s i)^2)
    (hx : ∀ m, (∑ i ∈ Finset.range m, A i*(x i)^2) ≤ α)
    (hn : ∀ m, (∑ i ∈ Finset.range m, B*(n i)^2) ≤ β) :
    let E := fun i => (x i - B*s i*(s i*x i+n i)/(A i+B*(s i)^2))^2
    Summable E ∧ (∑' i, E i) ≤ α+β := by
  intro E
  have h : ∀ m, (∑ i ∈ Finset.range m, E i) ≤ α+β := by
    intro m
    refine le_trans ?_ (add_le_add (hx m) (hn m))
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_le_sum fun i _ => coordinate _ _ _ _ _ (ha i) hb (hd i)
  have hs := summable_of_sum_range_le (f := E) (fun i => sq_nonneg _) h
  exact ⟨hs, hs.tsum_le_of_sum_range_le h⟩
end HeatLoss
#print axioms HeatLoss.infiniteRecovery
