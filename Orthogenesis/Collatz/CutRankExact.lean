import Orthogenesis.Collatz.FiniteRank

/-!
# Upper bound and exact rank of the long-suffix cut matrix

The lower bound is the independent finite mixed-pairing argument of
FiniteRank. Every row is zero or the graph row of its odd-count/endpoint
pair; this gives the upper bound without an additional pairing argument.
-/

open scoped BigOperators
open FiniteRank

namespace ShortcutSelection

noncomputable def endpointPairs (k : ℕ) : Finset (ℕ × ℤ) :=
  (Finset.Ico (0 : ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r))

/-- No condition on suffix length is needed for the upper bound. -/
theorem cut_rank_le_pairs (k m : ℕ) : (cutMat k m).rank ≤ (endpointPairs k).card := by
  classical
  let E := endpointPairs k
  let V : ↥E → (↥(Finset.Ico (0 : ℤ) (2 ^ m)) × ↥(words m) → ℝ) :=
    fun p c => if (c.2 : List Bool) =
      itin m (p.1.2 + 3 ^ p.1.1 * (c.1 : ℤ)) then 1 else 0
  have hspan : Submodule.span ℝ (Set.range (cutMat k m)) ≤
      Submodule.span ℝ (Set.range V) := by
    apply Submodule.span_le.mpr
    rintro _ ⟨i, rfl⟩
    by_cases h : (i.2 : List Bool) = itin k (i.1 : ℤ)
    · let p : ↥E := ⟨(odd (itin k (i.1 : ℤ)), Tn k (i.1 : ℤ)),
          Finset.mem_image.2 ⟨i.1.1, i.1.2, rfl⟩⟩
      apply Submodule.subset_span
      refine ⟨p, ?_⟩
      funext c
      simp only [V, p, cutMat, h]
      rw [if_congr (row_entry k m (i.1 : ℤ) (c.1 : ℤ) (c.2 : List Bool)) rfl rfl]
    · have hz : cutMat k m i = 0 := by
        funext c
        have hpre : itin k ((i.1 : ℤ) + 2 ^ k * (c.1 : ℤ)) = itin k (i.1 : ℤ) := by
          rw [itin_eq_iff_dvd]
          exact ⟨(c.1 : ℤ), by ring⟩
        have hlen : (i.2 : List Bool).length = k := (mem_words k _).1 i.2.2
        have hf : ¬ itin (k + m) ((i.1 : ℤ) + 2 ^ k * (c.1 : ℤ)) =
            (i.2 : List Bool) ++ (c.2 : List Bool) := by
          intro he
          rw [itin_append, hpre] at he
          have hp := List.append_inj_left he (by rw [itin_length, hlen])
          exact h hp.symm
        simp [cutMat, hf]
      rw [hz]
      exact Submodule.zero_mem _
  calc
    (cutMat k m).rank = Module.finrank ℝ (Submodule.span ℝ (Set.range (cutMat k m))) :=
      Matrix.rank_eq_finrank_span_row _
    _ ≤ Module.finrank ℝ (Submodule.span ℝ (Set.range V)) := Submodule.finrank_mono hspan
    _ ≤ Fintype.card ↥E := finrank_range_le_card (R := ℝ) V
    _ = (endpointPairs k).card := Fintype.card_coe E

/-- The cardinality of the set of pairs is exactly the sum of the
cardinalities of the distinct endpoint sets for each odd count. -/
theorem endpointPairs_card (k : ℕ) :
    (endpointPairs k).card = ∑ b ∈ Finset.range (k + 1), (endpts k b).card := by
  classical
  set P := endpointPairs k with hP
  have hmaps : ∀ x ∈ P, x.1 ∈ Finset.range (k + 1) := by
    intro x hx
    obtain ⟨r, _, rfl⟩ := Finset.mem_image.1 hx
    exact Finset.mem_range.2 (Nat.lt_succ_of_le (odd_itin_le k r))
  have hfib := Finset.card_eq_sum_card_fiberwise hmaps
  rw [hfib]
  apply Finset.sum_congr rfl
  intro b _
  have hset : (endpts k b).image (fun t => (b, t)) = P.filter (fun x => x.1 = b) := by
    ext p
    constructor
    · intro hp
      obtain ⟨t, ht, rfl⟩ := Finset.mem_image.1 hp
      obtain ⟨r, hr, rfl⟩ := Finset.mem_image.1 ht
      obtain ⟨hr1, hr2⟩ := Finset.mem_filter.1 hr
      exact Finset.mem_filter.2 ⟨Finset.mem_image.2 ⟨r, hr1, by simp [hr2]⟩, rfl⟩
    · intro hp
      obtain ⟨hpP, hpb⟩ := Finset.mem_filter.1 hp
      obtain ⟨r, hr, he⟩ := Finset.mem_image.1 hpP
      have hb : odd (itin k r) = b := (congrArg Prod.fst he).trans hpb
      refine Finset.mem_image.2 ⟨Tn k r, Finset.mem_image.2
        ⟨r, Finset.mem_filter.2 ⟨hr, hb⟩, rfl⟩, ?_⟩
      have hs : Tn k r = p.2 := congrArg Prod.snd he
      exact Prod.ext hpb.symm hs
  rw [← hset, Finset.card_image_of_injective _ (fun a b h => (Prod.mk.inj h).2 :
    Function.Injective (fun t : ℤ => (b, t)))]

/-- Exact rank in the long-suffix regime, including the degenerate zero cut. -/
theorem cut_rank_exact (k m : ℕ) (hm : 3 ^ k ≤ 2 ^ m) :
    (cutMat k m).rank = ∑ b ∈ Finset.range (k + 1), (endpts k b).card := by
  rw [← endpointPairs_card]
  apply le_antisymm (cut_rank_le_pairs k m)
  by_cases hm1 : 1 ≤ m
  · exact cut_rank_pairs k m hm1 hm
  · have hm0 : m = 0 := by omega
    subst m
    have hk0 : k = 0 := by
      by_contra hk
      have h : 3 ^ 1 ≤ 3 ^ k := pow_le_pow_right₀ (by decide : (1 : ℕ) ≤ 3) (by omega)
      simp at h hm
      omega
    subst k
    have hsingle : Finset.Ico (0 : ℤ) 1 = {0} := by
      ext x
      simp only [Finset.mem_Ico, Finset.mem_singleton]
      omega
    have he := cut_rank_ge 0 0 hm
    simpa [endpointPairs, hsingle] using he

/-- C1 with no factor of k+1 and the zero-cut case included. -/
theorem cut_rank_bound_sharp (k m : ℕ) (hm : 3 ^ k ≤ 2 ^ m) :
    (3 / 2 : ℝ) ^ k ≤ (cutMat k m).rank := by
  rw [cut_rank_exact k m hm]
  exact_mod_cast sum_endpts_ge k

end ShortcutSelection
