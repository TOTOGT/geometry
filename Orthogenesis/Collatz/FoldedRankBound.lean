import Mathlib
import Orthogenesis.Collatz.FoldedCount
import Orthogenesis.Collatz.OrderThree
/-!
Universal upper bound for the folded cut-matrix rank, over `ℚ`, by a real Haar expansion
(no Fourier analysis, no independence argument):
`rank <= (4^m + 20)/6` for `m >= 2`, for ANY family of rows `(3^(b i), t i)`.
Not proved here: sharpness, the exact rank criterion (needs independence), the link from
`cutMat k m` to this folded matrix, and the equality of ranks over `ℚ` and `ℝ`.
-/
namespace HaarRank

def ind (n : ℕ) (t w : ℤ) : ℚ := if w % 2 ^ n = t % 2 ^ n then 1 else 0
def psi (n : ℕ) (τ w : ℤ) : ℚ :=
  (if w % 2 ^ (n + 1) = τ then 1 else 0) - (if w % 2 ^ (n + 1) = τ + 2 ^ n then 1 else 0)
def eps (n : ℕ) (t : ℤ) : ℚ := if t % 2 ^ (n + 1) < 2 ^ n then 1 else -1

lemma mod_half (H a : ℤ) (hH : 0 < H) (w : ℤ) (ha : a = w % (2 * H)) :
    w % H = if a < H then a else a - H := by
  have h0 : 0 ≤ a := by rw [ha]; exact Int.emod_nonneg _ (by omega)
  have h1 : a < 2 * H := by rw [ha]; exact Int.emod_lt_of_pos _ (by omega)
  have e : w % H = a % H := by
    rw [ha]; exact (Int.emod_emod_of_dvd w (Dvd.intro_left 2 rfl)).symm
  rw [e]
  split_ifs with h
  · exact Int.emod_eq_of_lt h0 h
  · have : a % H = (a - H) % H := by
      have := Int.add_mul_emod_self_left (a - H) H 1
      simpa using this.symm
    rw [this]; exact Int.emod_eq_of_lt (by omega) (by omega)

lemma haar_step (H : ℤ) (hH : 0 < H) (w t : ℤ) :
    2 * (if w % (2 * H) = t % (2 * H) then (1:ℚ) else 0) =
      (if w % H = t % H then 1 else 0) +
      (if t % (2 * H) < H then (1:ℚ) else -1) *
        ((if w % (2 * H) = t % H then (1:ℚ) else 0) - (if w % (2 * H) = t % H + H then 1 else 0)) := by
  have ha := mod_half H (w % (2 * H)) hH w rfl
  have hc := mod_half H (t % (2 * H)) hH t rfl
  have a0 : 0 ≤ w % (2 * H) := Int.emod_nonneg _ (by omega)
  have a1 : w % (2 * H) < 2 * H := Int.emod_lt_of_pos _ (by omega)
  have c0 : 0 ≤ t % (2 * H) := Int.emod_nonneg _ (by omega)
  have c1 : t % (2 * H) < 2 * H := Int.emod_lt_of_pos _ (by omega)
  rw [ha, hc]
  generalize w % (2 * H) = a at *
  generalize t % (2 * H) = c at *
  split_ifs <;> first | (exfalso; omega) | norm_num

lemma ind_succ (n : ℕ) (t w : ℤ) :
    ind (n + 1) t w = (ind n t w + eps n t * psi n (t % 2 ^ n) w) / 2 := by
  have h := haar_step ((2:ℤ) ^ n) (by positivity) w t
  have e : (2:ℤ) * 2 ^ n = 2 ^ (n + 1) := by ring
  rw [e] at h
  unfold ind eps psi
  linarith

lemma ind_expand (m : ℕ) (t w : ℤ) :
    ind m t w = (1 / 2 : ℚ) ^ m +
      ∑ n ∈ Finset.range m, (1 / 2 : ℚ) ^ (m - n) * (eps n t * psi n (t % 2 ^ n) w) := by
  induction m with
  | zero => simp [ind]
  | succ m ih =>
    rw [ind_succ, ih, Finset.sum_range_succ]
    have hs : ∑ n ∈ Finset.range m, (1 / 2 : ℚ) ^ (m + 1 - n) * (eps n t * psi n (t % 2 ^ n) w) =
        (∑ n ∈ Finset.range m, (1 / 2 : ℚ) ^ (m - n) * (eps n t * psi n (t % 2 ^ n) w)) / 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl (fun n hn => ?_)
      have := Finset.mem_range.1 hn
      rw [show m + 1 - n = (m - n) + 1 by omega]; ring
    rw [hs, show m + 1 - m = 1 by omega]
    ring

lemma psi_congr (n : ℕ) (τ w w' : ℤ) (h : w % 2 ^ (n + 1) = w' % 2 ^ (n + 1)) :
    psi n τ w = psi n τ w' := by simp only [psi, h]

lemma entry_iff (M t u y : ℤ) (hy0 : 0 ≤ y) (hy1 : y < M) :
    ((t + u) % M = y) ↔ ((y - u) % M = t % M) := by
  constructor
  · intro h
    have h' : Int.ModEq M (t + u) y := by
      unfold Int.ModEq; rw [h, Int.emod_eq_of_lt hy0 hy1]
    have := (h'.sub_right u).symm
    simpa [Int.ModEq] using this
  · intro h
    have h' : Int.ModEq M (y - u) t := h
    have := h'.add_right u
    simp only [sub_add_cancel] at this
    have h2 : y % M = (t + u) % M := this
    rw [← h2, Int.emod_eq_of_lt hy0 hy1]


open Finset

def ordL (L : ℕ) : ℕ := if 3 ≤ L then 2 ^ (L - 2) else L

lemma ordL_pos (L : ℕ) (h : 1 ≤ L) : 0 < ordL L := by
  unfold ordL; split_ifs <;> first | positivity | omega

lemma three_pow_ordL (L : ℕ) (hL : 1 ≤ L) : (3 : ZMod (2 ^ L)) ^ ordL L = 1 := by
  by_cases h : 3 ≤ L
  · have e : ordL L = 2 ^ (L - 2) := by simp [ordL, h]
    rw [e, ← OrderThree.orderOf_three L h]; exact pow_orderOf_eq_one _
  · have : L = 1 ∨ L = 2 := by omega
    rcases this with rfl | rfl
    · have e : ordL 1 = 1 := by decide
      rw [e]; show (3 : ZMod 2) ^ 1 = 1; decide
    · have e : ordL 2 = 2 := by decide
      rw [e]; show (3 : ZMod 4) ^ 2 = 1; decide

lemma pow_mod_one {R : Type*} [Monoid R] (x : R) (o : ℕ) (ho : x ^ o = 1) (b : ℕ) :
    x ^ (b % o) = x ^ b := by
  conv_rhs => rw [← Nat.mod_add_div b o, pow_add, pow_mul, ho, one_pow, mul_one]

def Ssig (L : ℕ) : Finset ℕ := (range (ordL L)).image fun b => ((3 : ZMod (2 ^ L)) ^ b).val

lemma card_Ssig (L : ℕ) : (Ssig L).card ≤ ordL L := by
  unfold Ssig; exact card_image_le.trans (by simp)

def Phi (m n σ τ : ℕ) : Fin (2 ^ m) × Fin (2 ^ m) → ℚ :=
  fun c => psi n (τ : ℤ) (((c.2 : ℕ) : ℤ) - (σ : ℤ) * ((c.1 : ℕ) : ℤ))

def fam (m : ℕ) : Finset (Fin (2 ^ m) × Fin (2 ^ m) → ℚ) :=
  insert (fun _ => (1 : ℚ))
    ((range m).biUnion fun n => ((Ssig (n + 1)) ×ˢ (range (2 ^ n))).image fun p => Phi m n p.1 p.2)

lemma card_fam (m : ℕ) : (fam m).card ≤ 1 + ∑ n ∈ range m, ordL (n + 1) * 2 ^ n := by
  unfold fam
  refine (card_insert_le _ _).trans ?_
  have : ((range m).biUnion fun n => ((Ssig (n + 1)) ×ˢ (range (2 ^ n))).image
      fun p => Phi m n p.1 p.2).card ≤ ∑ n ∈ range m, ordL (n + 1) * 2 ^ n := by
    refine card_biUnion_le.trans (sum_le_sum fun n _ => ?_)
    refine card_image_le.trans ?_
    rw [card_product, card_range]
    exact Nat.mul_le_mul_right _ (card_Ssig _)
  omega

lemma sum_eq (m : ℕ) (hm : 2 ≤ m) :
    1 + ∑ n ∈ range m, ordL (n + 1) * 2 ^ n = FoldedCount.totalKeys m := by
  induction m, hm using Nat.le_induction with
  | base => simp [FoldedCount.totalKeys, sum_range_succ, ordL]
  | succ n hn ih =>
    have hs : FoldedCount.totalKeys (n + 1) =
        FoldedCount.totalKeys n + FoldedCount.levelKeys (n + 1) := by
      unfold FoldedCount.totalKeys
      rw [Finset.sum_Icc_succ_top (by omega)]
      ring
    have hl : FoldedCount.levelKeys (n + 1) = 2 ^ (n - 1) * 2 ^ n := by
      unfold FoldedCount.levelKeys
      rw [show n + 1 - 2 = n - 1 by omega, show n + 1 - 1 = n by omega]
    have ho : ordL (n + 1) = 2 ^ (n - 1) := by
      simp only [ordL, show 3 ≤ n + 1 by omega, if_true]
      rw [show n + 1 - 2 = n - 1 by omega]
    rw [hs, hl, ← ih, sum_range_succ, ho]
    ring

lemma three_modeq (n b : ℕ) :
    (3 : ℤ) ^ b ≡ ((((3 : ZMod (2 ^ (n + 1))) ^ b).val : ℕ) : ℤ) [ZMOD 2 ^ (n + 1)] := by
  have h := (ZMod.intCast_eq_intCast_iff ((3 : ℤ) ^ b)
    ((((3 : ZMod (2 ^ (n + 1))) ^ b).val : ℕ) : ℤ) (2 ^ (n + 1))).1 (by simp)
  push_cast at h
  exact h


lemma row_eq (m b : ℕ) (t : ℤ) :
    (fun c : Fin (2 ^ m) × Fin (2 ^ m) =>
      (if (t + 3 ^ b * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0)) =
    (1 / 2 : ℚ) ^ m • (fun _ => (1 : ℚ)) +
      ∑ n ∈ range m, ((1 / 2 : ℚ) ^ (m - n) * eps n t) •
        Phi m n (((3 : ZMod (2 ^ (n + 1))) ^ b).val) ((t % 2 ^ n).toNat) := by
  funext c
  have hy0 : (0 : ℤ) ≤ ((c.2 : ℕ) : ℤ) := by positivity
  have hy1 : ((c.2 : ℕ) : ℤ) < 2 ^ m := by exact_mod_cast c.2.isLt
  have h1 : (if (t + 3 ^ b * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0)
      = ind m t (((c.2 : ℕ) : ℤ) - 3 ^ b * ((c.1 : ℕ) : ℤ)) := by
    unfold ind
    simp only [entry_iff (2 ^ m) t _ _ hy0 hy1]
  rw [h1, ind_expand]
  simp only [Pi.add_apply, Pi.smul_apply, Finset.sum_apply, smul_eq_mul, mul_one]
  congr 1
  refine Finset.sum_congr rfl (fun n _ => ?_)
  have hnn : 0 ≤ t % 2 ^ n := Int.emod_nonneg _ (by positivity)
  have ht : (((t % 2 ^ n).toNat : ℕ) : ℤ) = t % 2 ^ n := Int.toNat_of_nonneg hnn
  have hmod : (((c.2 : ℕ) : ℤ) - 3 ^ b * ((c.1 : ℕ) : ℤ)) % 2 ^ (n + 1) =
      (((c.2 : ℕ) : ℤ) - ((((3 : ZMod (2 ^ (n + 1))) ^ b).val : ℕ) : ℤ) * ((c.1 : ℕ) : ℤ))
        % 2 ^ (n + 1) :=
    Int.ModEq.sub_left _ (Int.ModEq.mul_right _ (three_modeq n b))
  unfold Phi
  rw [ht, ← psi_congr n _ _ _ hmod]
  ring

lemma ssig_mem (n b : ℕ) : ((((3 : ZMod (2 ^ (n + 1))) ^ b).val : ℕ)) ∈ Ssig (n + 1) := by
  unfold Ssig
  rw [mem_image]
  refine ⟨b % ordL (n + 1), mem_range.2 (Nat.mod_lt _ (ordL_pos _ (by omega))), ?_⟩
  rw [pow_mod_one _ _ (three_pow_ordL (n + 1) (by omega))]

lemma row_mem (m b : ℕ) (t : ℤ) :
    (fun c : Fin (2 ^ m) × Fin (2 ^ m) =>
      (if (t + 3 ^ b * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0))
      ∈ Submodule.span ℚ ((fam m : Finset _) : Set _) := by
  rw [row_eq]
  refine Submodule.add_mem _ (Submodule.smul_mem _ _ (Submodule.subset_span ?_))
    (Submodule.sum_mem _ fun n hn => Submodule.smul_mem _ _ (Submodule.subset_span ?_))
  · simp [fam]
  · have hn' := mem_range.1 hn
    have hnn : 0 ≤ t % 2 ^ n := Int.emod_nonneg _ (by positivity)
    have hlt : t % 2 ^ n < 2 ^ n := Int.emod_lt_of_pos _ (by positivity)
    have ht : (((t % 2 ^ n).toNat : ℕ) : ℤ) = t % 2 ^ n := Int.toNat_of_nonneg hnn
    have hτ : (t % 2 ^ n).toNat < 2 ^ n := by
      have : (((t % 2 ^ n).toNat : ℕ) : ℤ) < ((2 ^ n : ℕ) : ℤ) := by rw [ht]; push_cast; exact hlt
      exact_mod_cast this
    simp only [fam, Finset.coe_insert, Set.mem_insert_iff, Finset.mem_coe]
    right
    rw [mem_biUnion]
    exact ⟨n, hn, mem_image.2 ⟨(_, (t % 2 ^ n).toNat), mem_product.2 ⟨ssig_mem n b, mem_range.2 hτ⟩, rfl⟩⟩

theorem folded_rank_le {ι : Type*} [Fintype ι] (m : ℕ) (hm : 2 ≤ m) (b : ι → ℕ) (t : ι → ℤ) :
    (Matrix.of fun (i : ι) (c : Fin (2 ^ m) × Fin (2 ^ m)) =>
      (if (t i + 3 ^ b i * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0)).rank
      ≤ FoldedCount.totalKeys m := by
  rw [Matrix.rank_eq_finrank_span_row]
  have hsub : Submodule.span ℚ (Set.range (Matrix.of fun (i : ι) (c : Fin (2 ^ m) × Fin (2 ^ m)) =>
      (if (t i + 3 ^ b i * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0)).row) ≤
      Submodule.span ℚ ((fam m : Finset _) : Set _) := by
    rw [Submodule.span_le]
    rintro _ ⟨i, rfl⟩
    exact row_mem m (b i) (t i)
  have h1 := Submodule.finrank_mono hsub
  have h2 := finrank_span_finset_le_card (R := ℚ) (fam m)
  exact h1.trans (h2.trans ((card_fam m).trans (sum_eq m hm).le))


/-- Universal folded-rank bound in closed form (over `ℚ`; powers of 3 mod `2^m` against all residues). -/
theorem folded_rank_le_formula {ι : Type*} [Fintype ι] (m : ℕ) (hm : 2 ≤ m) (b : ι → ℕ) (t : ι → ℤ) :
    (Matrix.of fun (i : ι) (c : Fin (2 ^ m) × Fin (2 ^ m)) =>
      (if (t i + 3 ^ b i * ((c.1 : ℕ) : ℤ)) % 2 ^ m = ((c.2 : ℕ) : ℤ) then (1 : ℚ) else 0)).rank
      ≤ (4 ^ m + 20) / 6 := by
  rw [← FoldedCount.totalKeys_eq m hm]; exact folded_rank_le m hm b t

end HaarRank


#print axioms HaarRank.folded_rank_le
#print axioms HaarRank.folded_rank_le_formula
