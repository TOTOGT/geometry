import Mathlib
import Orthogenesis.Collatz.ShortcutSelection

/-!
# Finite integer certificate for the rank of the cut matrix (obligation C1)

Formalizes, for the actual `ShortcutSelection.cutMat`, the mixed pairing argument of
`deliverables/chatgpt/2026-12-22-finite-rank-certificate/proof.md` (ChatGPT, reX 904f122), restricted to
the long-suffix case `3^k ≤ 2^m` used for the exact rank.
-/

open ShortcutSelection

namespace FiniteRank

/-- If `d` is not divisible by `2^m` there is `δ` with `d δ ≡ 2^(m-1) (mod 2^m)`. -/
lemma exists_shift (m : ℕ) (hm : 1 ≤ m) (d : ℤ) (hd : ¬ ((2 : ℤ) ^ m ∣ d)) :
    ∃ δ : ℤ, (2 : ℤ) ^ m ∣ d * δ - 2 ^ (m - 1) := by
  have hgdvd : ((Int.gcd d (2 ^ m) : ℕ) : ℤ) ∣ (2 : ℤ) ^ m := Int.gcd_dvd_right d (2 ^ m)
  have hgd : ((Int.gcd d (2 ^ m) : ℕ) : ℤ) ∣ d := Int.gcd_dvd_left d (2 ^ m)
  have hgN : Int.gcd d (2 ^ m) ∣ 2 ^ m := by
    have : ((Int.gcd d (2 ^ m) : ℕ) : ℤ) ∣ ((2 ^ m : ℕ) : ℤ) := by push_cast; exact hgdvd
    exact_mod_cast this
  obtain ⟨v, hv, hgv⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hgN
  have hvm : v < m := by
    by_contra hc
    have : v = m := by omega
    subst this
    apply hd
    have : ((2 ^ v : ℕ) : ℤ) ∣ d := by rw [← hgv]; exact hgd
    exact_mod_cast this
  have hbez := Int.gcd_eq_gcd_ab d (2 ^ m)
  rw [hgv] at hbez
  push_cast at hbez
  refine ⟨Int.gcdA d (2 ^ m) * 2 ^ (m - 1 - v), ⟨-(Int.gcdB d (2 ^ m) * 2 ^ (m - 1 - v)), ?_⟩⟩
  have e1 : (2 : ℤ) ^ v * 2 ^ (m - 1 - v) = 2 ^ (m - 1) := by
    rw [← pow_add]; congr 1; omega
  have e2 : (2 : ℤ) ^ m = 2 ^ (m - 1) * 2 := by
    rw [← pow_succ]; congr 1; omega
  have : d * (Int.gcdA d (2 ^ m) * 2 ^ (m - 1 - v)) - 2 ^ (m - 1)
      = (2 ^ v - 2 ^ m * Int.gcdB d (2 ^ m)) * 2 ^ (m - 1 - v) - 2 ^ (m - 1) := by
    linear_combination (2 ^ (m - 1 - v) : ℤ) * (-hbez)
  rw [this]
  linear_combination e1


/-- Number of `h ∈ [0, 2^m)` with `2^m ∣ A + d h`. -/
noncomputable def cnt (m : ℕ) (A d : ℤ) : ℕ :=
  ((Finset.Ico (0 : ℤ) (2 ^ m)).filter (fun h => (2 : ℤ) ^ m ∣ A + d * h)).card

/-- Translation invariance of the solution count by the half period. -/
lemma cnt_shift (m : ℕ) (hm : 1 ≤ m) (A d : ℤ) (hd : ¬ ((2 : ℤ) ^ m ∣ d)) :
    cnt m (A + 2 ^ (m - 1)) d = cnt m A d := by
  obtain ⟨δ, e, he⟩ := exists_shift m hm d hd
  have hM : (0 : ℤ) < 2 ^ m := by positivity
  unfold cnt
  symm
  refine Finset.card_nbij' (fun h => (h - δ) % 2 ^ m) (fun h => (h + δ) % 2 ^ m) ?_ ?_ ?_ ?_
  · intro h hh
    simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_Ico] at hh ⊢
    obtain ⟨⟨h0, h1⟩, a, ha⟩ := hh
    refine ⟨⟨Int.emod_nonneg _ hM.ne', Int.emod_lt_of_pos _ hM⟩, ?_⟩
    have hq := Int.emod_def (h - δ) (2 ^ m)
    refine ⟨a - e - d * ((h - δ) / 2 ^ m), ?_⟩
    rw [hq]
    linear_combination ha - he
  · intro h hh
    simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_Ico] at hh ⊢
    obtain ⟨⟨h0, h1⟩, a, ha⟩ := hh
    refine ⟨⟨Int.emod_nonneg _ hM.ne', Int.emod_lt_of_pos _ hM⟩, ?_⟩
    have hq := Int.emod_def (h + δ) (2 ^ m)
    refine ⟨a + e - d * ((h + δ) / 2 ^ m), ?_⟩
    rw [hq]
    linear_combination ha + he
  · intro h hh
    simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_Ico] at hh
    obtain ⟨⟨h0, h1⟩, _⟩ := hh
    show ((h - δ) % 2 ^ m + δ) % 2 ^ m = h
    rw [Int.add_emod, Int.emod_emod, ← Int.add_emod]
    simp only [sub_add_cancel]
    exact Int.emod_eq_of_lt h0 h1
  · intro h hh
    simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_Ico] at hh
    obtain ⟨⟨h0, h1⟩, _⟩ := hh
    show ((h + δ) % 2 ^ m - δ) % 2 ^ m = h
    rw [Int.sub_emod, Int.emod_emod, ← Int.sub_emod]
    simp only [add_sub_cancel_right]
    exact Int.emod_eq_of_lt h0 h1


lemma odd_itin_le (k : ℕ) (x : ℤ) : odd (itin k x) ≤ k := by
  have := odd_le_length (itin k x); rwa [itin_length] at this

/-- Affine behaviour of `T^k` along an arithmetic progression of step `2^k`. -/
lemma Tn_affine (k : ℕ) (x h : ℤ) :
    Tn k (x + 2 ^ k * h) = Tn k x + 3 ^ (odd (itin k x)) * h := by
  have hd : itin k (x + 2 ^ k * h) = itin k x := by
    rw [itin_eq_iff_dvd]; exact ⟨h, by ring⟩
  have h1 := affine_composition (itin k x) x (follows_itin k x)
  have h2 := affine_composition (itin k x) (x + 2 ^ k * h) (by rw [← hd]; exact follows_itin k _)
  rw [itin_length] at h1 h2
  have hp : (0:ℤ) < 2 ^ k := by positivity
  have : (2:ℤ) ^ k * Tn k (x + 2 ^ k * h) = 2 ^ k * (Tn k x + 3 ^ (odd (itin k x)) * h) := by
    linear_combination h2 - h1
  exact mul_left_cancel₀ hp.ne' this

lemma T_neg {x : ℤ} (hx : x < 0) : T x < 0 := by
  rcases Int.emod_two_eq_zero_or_one x with h | h
  · have := T_even h; omega
  · have := T_odd h; omega

lemma Tn_neg : ∀ (k : ℕ) (x : ℤ), x < 0 → Tn k x < 0
  | 0, x, hx => hx
  | k + 1, x, hx => by simp only [Tn]; exact Tn_neg k _ (T_neg hx)

/-- For `0 ≤ x < 2^k`, `T^k x < 3^b` where `b` is the number of odd steps. -/
lemma Tn_lt_three_pow_odd (k : ℕ) {x : ℤ} (hx0 : 0 ≤ x) (hx : x < 2 ^ k) :
    Tn k x < 3 ^ (odd (itin k x)) := by
  have h := Tn_affine k x (-1)
  have hn := Tn_neg k (x + 2 ^ k * (-1)) (by linarith)
  rw [h] at hn
  linarith

/-- The entry of the active row of `r` at column `(h, q)`. -/
lemma row_entry (k m : ℕ) (r h : ℤ) (q : List Bool) :
    (itin (k + m) (r + 2 ^ k * h) = itin k r ++ q) ↔
      q = itin m (Tn k r + 3 ^ (odd (itin k r)) * h) := by
  rw [itin_append, Tn_affine, show itin k (r + 2 ^ k * h) = itin k r from by
    rw [itin_eq_iff_dvd]; exact ⟨h, by ring⟩, List.append_cancel_left_eq]
  constructor <;> intro e <;> exact e.symm


/-- Signed test vector attached to a pair `(b, t)`. -/
noncomputable def psi (m : ℕ) (p : ℕ × ℤ) :
    (↥(Finset.Ico (0:ℤ) (2 ^ m)) × ↥(words m)) → ℝ := fun c =>
  (if (c.2 : List Bool) = itin m (p.2 + 3 ^ p.1 * (c.1 : ℤ)) then 1 else 0)
  - (if (c.2 : List Bool) = itin m (p.2 + 3 ^ p.1 * (c.1 : ℤ) + 2 ^ (m - 1)) then 1 else 0)

/-- Pairing of the active row of `r` with the test vector of `p`. -/
lemma pairing (k m : ℕ) (r : ℤ) (hr : r ∈ Finset.Ico (0:ℤ) (2 ^ k)) (p : ℕ × ℤ) :
    ∑ c, cutMat k m (⟨r, hr⟩, ⟨itin k r, (mem_words k _).2 (itin_length k _)⟩) c * psi m p c
      = (cnt m (Tn k r - p.2) (3 ^ (odd (itin k r)) - 3 ^ p.1) : ℝ)
        - (cnt m (Tn k r - p.2 - 2 ^ (m - 1)) (3 ^ (odd (itin k r)) - 3 ^ p.1) : ℝ) := by
  set G : ℤ → List Bool → ℝ := fun h q =>
    if q = itin m (Tn k r + 3 ^ (odd (itin k r)) * h) then
      ((if q = itin m (p.2 + 3 ^ p.1 * h) then (1:ℝ) else 0)
        - (if q = itin m (p.2 + 3 ^ p.1 * h + 2 ^ (m - 1)) then (1:ℝ) else 0)) else 0 with hG
  have pt : ∀ (h : ↥(Finset.Ico (0:ℤ) (2 ^ m))) (q : ↥(words m)),
      cutMat k m (⟨r, hr⟩, ⟨itin k r, (mem_words k _).2 (itin_length k _)⟩) (h, q) * psi m p (h, q)
        = G h.1 q.1 := by
    intro h q
    simp only [cutMat, psi, hG]
    rw [if_congr (row_entry k m r h.1 q.1) rfl rfl]
    by_cases hq : q.1 = itin m (Tn k r + 3 ^ (odd (itin k r)) * h.1) <;> simp [hq]
  simp_rw [Fintype.sum_prod_type, pt]
  rw [Finset.sum_coe_sort (Finset.Ico (0:ℤ) (2 ^ m)) (fun h => ∑ q : ↥(words m), G h q.1)]
  have inner : ∀ h ∈ Finset.Ico (0:ℤ) (2 ^ m), ∑ q : ↥(words m), G h q.1
      = (if itin m (Tn k r + 3 ^ (odd (itin k r)) * h) = itin m (p.2 + 3 ^ p.1 * h) then (1:ℝ) else 0)
        - (if itin m (Tn k r + 3 ^ (odd (itin k r)) * h) = itin m (p.2 + 3 ^ p.1 * h + 2 ^ (m - 1))
            then (1:ℝ) else 0) := by
    intro h _
    rw [Finset.sum_coe_sort (words m) (G h)]
    simp only [hG]
    rw [Finset.sum_ite_eq' (words m) (itin m (Tn k r + 3 ^ (odd (itin k r)) * h))]
    rw [if_pos ((mem_words m _).2 (itin_length m _))]
  rw [Finset.sum_congr rfl inner, Finset.sum_sub_distrib]
  unfold cnt
  rw [Finset.sum_boole, Finset.sum_boole]
  have e1 : ∀ h : ℤ, (itin m (Tn k r + 3 ^ (odd (itin k r)) * h) = itin m (p.2 + 3 ^ p.1 * h)) ↔
      (2 : ℤ) ^ m ∣ (Tn k r - p.2) + (3 ^ (odd (itin k r)) - 3 ^ p.1) * h := by
    intro h; rw [itin_eq_iff_dvd]; apply iff_of_eq; congr 1; ring
  have e2 : ∀ h : ℤ, (itin m (Tn k r + 3 ^ (odd (itin k r)) * h)
      = itin m (p.2 + 3 ^ p.1 * h + 2 ^ (m - 1))) ↔
      (2 : ℤ) ^ m ∣ (Tn k r - p.2 - 2 ^ (m - 1)) + (3 ^ (odd (itin k r)) - 3 ^ p.1) * h := by
    intro h; rw [itin_eq_iff_dvd]; apply iff_of_eq; congr 1; ring
  rw [Finset.filter_congr (fun h _ => e1 h), Finset.filter_congr (fun h _ => e2 h)]


lemma cnt_zero (m : ℕ) (A : ℤ) : cnt m A 0 = if (2 : ℤ) ^ m ∣ A then 2 ^ m else 0 := by
  unfold cnt
  simp only [zero_mul, add_zero]
  by_cases h : (2 : ℤ) ^ m ∣ A
  · rw [if_pos h, Finset.filter_true_of_mem (fun _ _ => h)]
    simp only [Int.card_Ico, sub_zero]
    exact_mod_cast Int.toNat_natCast (2 ^ m)
  · rw [if_neg h, Finset.filter_false_of_mem (fun _ _ => h)]
    simp

lemma odd_eq_length : ∀ w : List Bool, odd w = w.length → w = List.replicate w.length true
  | [], _ => rfl
  | c :: w, h => by
    have hle := odd_le_length w
    cases c
    · simp [odd] at h; omega
    · simp [odd] at h
      have := odd_eq_length w (by omega)
      show true :: w = List.replicate (w.length + 1) true
      rw [List.replicate_succ]
      exact congrArg _ this

lemma same_start (k : ℕ) {r r' : ℤ} (hr : r ∈ Finset.Ico (0:ℤ) (2 ^ k))
    (hr' : r' ∈ Finset.Ico (0:ℤ) (2 ^ k)) (h1 : odd (itin k r) = k) (h2 : odd (itin k r') = k) :
    r = r' := by
  have e1 := odd_eq_length (itin k r) (by rw [itin_length]; exact h1)
  have e2 := odd_eq_length (itin k r') (by rw [itin_length]; exact h2)
  rw [itin_length] at e1 e2
  have : itin k r = itin k r' := by rw [e1, e2]
  have hd := (itin_eq_iff_dvd k r r').1 this
  have b1 := Finset.mem_Ico.1 hr; have b2 := Finset.mem_Ico.1 hr'
  have : r - r' = 0 := Int.eq_zero_of_abs_lt_dvd hd (by rw [abs_lt]; constructor <;> linarith)
  omega

/-- The pairing of active rows with test vectors is `2^m` times the identity on realized pairs. -/
lemma pair_val (k m : ℕ) (hm1 : 1 ≤ m) (hm : 3 ^ k ≤ 2 ^ m) (r r' : ℤ)
    (hr : r ∈ Finset.Ico (0:ℤ) (2 ^ k)) (hr' : r' ∈ Finset.Ico (0:ℤ) (2 ^ k)) :
    ∑ c, cutMat k m (⟨r, hr⟩, ⟨itin k r, (mem_words k _).2 (itin_length k _)⟩) c
        * psi m (odd (itin k r'), Tn k r') c
      = if (odd (itin k r), Tn k r) = (odd (itin k r'), Tn k r') then (2 : ℝ) ^ m else 0 := by
  rw [pairing]
  simp only
  have hMpos : (0:ℤ) < 2 ^ m := by positivity
  have hHpos : (0:ℤ) < 2 ^ (m - 1) := by positivity
  have hMH : (2:ℤ) ^ m = 2 * 2 ^ (m - 1) := by
    rw [← pow_succ']; congr 1; omega
  have hm' : (3:ℤ) ^ k ≤ 2 ^ m := by exact_mod_cast hm
  have b1 := Finset.mem_Ico.1 hr; have b2 := Finset.mem_Ico.1 hr'
  have t1 := Tn_lt_three_pow_odd k b1.1 b1.2
  have t2 := Tn_lt_three_pow_odd k b2.1 b2.2
  have t1' := Tn_nonneg k r b1.1
  have t2' := Tn_nonneg k r' b2.1
  set b := odd (itin k r) with hb
  set s := odd (itin k r') with hs
  have bk : b ≤ k := odd_itin_le k r
  have sk : s ≤ k := odd_itin_le k r'
  by_cases hbs : b = s
  · -- same number of odd steps
    have hd0 : (3:ℤ) ^ b - 3 ^ s = 0 := by rw [hbs]; ring
    rw [hd0, cnt_zero, cnt_zero]
    have hkey : ((2:ℤ) ^ m ∣ Tn k r - Tn k r' ↔ Tn k r = Tn k r') ∧
        ¬ ((2:ℤ) ^ m ∣ Tn k r - Tn k r' - 2 ^ (m - 1)) := by
      rcases Nat.lt_or_ge b k with hlt | hge
      · have h3 : (3:ℤ) ^ b < 2 ^ (m - 1) := by
          have : (3:ℤ) ^ (b + 1) ≤ 3 ^ k := pow_le_pow_right₀ (by norm_num) hlt
          rw [pow_succ] at this
          nlinarith
        have h3' : Tn k r' < 2 ^ (m - 1) := by rw [hbs] at t1; linarith
        have h3'' : Tn k r < 2 ^ (m - 1) := by linarith
        refine ⟨⟨fun hd => ?_, fun e => by rw [e]; simp⟩, fun hd => ?_⟩
        · have := Int.eq_zero_of_abs_lt_dvd hd (by rw [abs_lt]; constructor <;> linarith)
          omega
        · have := Int.eq_zero_of_abs_lt_dvd hd (by rw [abs_lt]; constructor <;> linarith)
          linarith
      · have hbk : b = k := le_antisymm bk hge
        have hsk' : s = k := by omega
        have := same_start k hr hr' hbk hsk'
        subst this
        refine ⟨⟨fun _ => rfl, fun _ => by simp⟩, fun hd => ?_⟩
        have hd' : (2:ℤ) ^ m ∣ 2 ^ (m - 1) := by simpa using hd
        have := Int.le_of_dvd hHpos hd'
        linarith
    obtain ⟨hA, hB⟩ := hkey
    rw [if_neg hB]
    by_cases ht : Tn k r = Tn k r'
    · have h1 : (2:ℤ) ^ m ∣ Tn k r - Tn k r' := hA.2 ht
      rw [if_pos h1, if_pos (by rw [hbs, ht])]
      push_cast; ring
    · have h1 : ¬ (2:ℤ) ^ m ∣ Tn k r - Tn k r' := fun h => ht (hA.1 h)
      rw [if_neg h1, if_neg (by intro e; apply ht; exact (Prod.mk.inj e).2)]
      simp
  · -- different numbers of odd steps: the difference of powers of 3 is not divisible by 2^m
    have hne : (3:ℤ) ^ b - 3 ^ s ≠ 0 := by
      intro h
      have : (3:ℤ) ^ b = 3 ^ s := by linarith
      exact hbs (Nat.pow_right_injective (by norm_num : 2 ≤ 3) (by exact_mod_cast this))
    have hnd : ¬ ((2:ℤ) ^ m ∣ (3:ℤ) ^ b - 3 ^ s) := by
      intro hd
      have := Int.eq_zero_of_abs_lt_dvd hd (by
        have p1 : (3:ℤ) ^ b ≤ 3 ^ k := pow_le_pow_right₀ (by norm_num) bk
        have p2 : (3:ℤ) ^ s ≤ 3 ^ k := pow_le_pow_right₀ (by norm_num) sk
        have p3 : (0:ℤ) < 3 ^ b := by positivity
        have p4 : (0:ℤ) < 3 ^ s := by positivity
        rw [abs_lt]; constructor <;> linarith)
      exact hne this
    have := cnt_shift m hm1 (Tn k r - Tn k r' - 2 ^ (m - 1)) _ hnd
    rw [show Tn k r - Tn k r' - 2 ^ (m - 1) + 2 ^ (m - 1) = Tn k r - Tn k r' by ring] at this
    rw [this, if_neg (by intro e; exact hbs (Prod.mk.inj e).1)]
    ring


/-- **C1 (long-suffix exact count).** For `1 ≤ m` and `3^k ≤ 2^m`, the rank of the cut matrix is at least
the number of distinct pairs `(b, t)`, `b` the number of odd steps and `t = T^k r`, `0 ≤ r < 2^k`. -/
theorem cut_rank_pairs (k m : ℕ) (hm1 : 1 ≤ m) (hm : 3 ^ k ≤ 2 ^ m) :
    ((Finset.Ico (0:ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r))).card
      ≤ (cutMat k m).rank := by
  set E := (Finset.Ico (0:ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r)) with hE
  have hrep : ∀ t : ↥E, ∃ r : ℤ, r ∈ Finset.Ico (0:ℤ) (2 ^ k) ∧
      (odd (itin k r), Tn k r) = t.1 := fun t => Finset.mem_image.1 t.2
  choose rep hrepmem hrepT using hrep
  let rowIdx : ↥E → (↥(Finset.Ico (0:ℤ) (2 ^ k)) × ↥(words k)) := fun t =>
    (⟨rep t, hrepmem t⟩, ⟨itin k (rep t), (mem_words k _).2 (itin_length k _)⟩)
  let v : ↥E → (↥(Finset.Ico (0:ℤ) (2 ^ m)) × ↥(words m) → ℝ) := fun t => cutMat k m (rowIdx t)
  have key : ∀ t t0 : ↥E, ∑ c, v t c * psi m t0.1 c = if t = t0 then (2:ℝ) ^ m else 0 := by
    intro t t0
    have := pair_val k m hm1 hm (rep t) (rep t0) (hrepmem t) (hrepmem t0)
    rw [hrepT t, hrepT t0] at this
    exact this.trans (if_congr Subtype.ext_iff.symm rfl rfl)
  have li : LinearIndependent ℝ v := by
    rw [Fintype.linearIndependent_iff]
    intro g hg t0
    have h0 : ∑ c, (∑ t, g t • v t) c * psi m t0.1 c = 0 := by rw [hg]; simp
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Finset.sum_mul] at h0
    rw [Finset.sum_comm] at h0
    have h1 : ∀ t, ∑ c, g t * v t c * psi m t0.1 c = g t * (if t = t0 then (2:ℝ) ^ m else 0) := by
      intro t; rw [← key t t0, Finset.mul_sum]; exact Finset.sum_congr rfl (fun c _ => by ring)
    simp only [h1, mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true] at h0
    have hp : (2:ℝ) ^ m ≠ 0 := by positivity
    exact (mul_eq_zero.1 h0).resolve_right hp
  have hspan : Submodule.span ℝ (Set.range v) ≤ Submodule.span ℝ (Set.range (cutMat k m)) :=
    Submodule.span_mono (by rintro _ ⟨t, rfl⟩; exact ⟨rowIdx t, rfl⟩)
  calc E.card = Fintype.card ↥E := (Fintype.card_coe E).symm
    _ = Module.finrank ℝ (Submodule.span ℝ (Set.range v)) := (finrank_span_eq_card li).symm
    _ ≤ Module.finrank ℝ (Submodule.span ℝ (Set.range (cutMat k m))) := Submodule.finrank_mono hspan
    _ = (cutMat k m).rank := (Matrix.rank_eq_finrank_span_row _).symm

/-- The number of distinct pairs is at least `(3/2)^k` (no loss of a factor `k+1`). -/
theorem pairs_card_ge (k : ℕ) :
    (3 / 2 : ℝ) ^ k ≤
      (((Finset.Ico (0:ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r))).card : ℝ) := by
  set P := (Finset.Ico (0:ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r)) with hP
  have hmaps : ∀ x ∈ P, x.1 ∈ Finset.range (k + 1) := by
    intro x hx
    obtain ⟨r, _, rfl⟩ := Finset.mem_image.1 hx
    exact Finset.mem_range.2 (Nat.lt_succ_of_le (odd_itin_le k r))
  have hfib := Finset.card_eq_sum_card_fiberwise hmaps
  have hle : ∀ b ∈ Finset.range (k + 1), (endpts k b).card ≤ (P.filter (fun x => x.1 = b)).card := by
    intro b _
    have hsub : (endpts k b).image (fun t => (b, t)) ⊆ P.filter (fun x => x.1 = b) := by
      intro x hx
      obtain ⟨t, ht, rfl⟩ := Finset.mem_image.1 hx
      obtain ⟨r, hr, rfl⟩ := Finset.mem_image.1 ht
      obtain ⟨hr1, hr2⟩ := Finset.mem_filter.1 hr
      exact Finset.mem_filter.2 ⟨Finset.mem_image.2 ⟨r, hr1, by simp [hr2]⟩, rfl⟩
    rw [← Finset.card_image_of_injective _ (fun a b h => (Prod.mk.inj h).2 : Function.Injective
      (fun t : ℤ => (b, t)))]
    exact Finset.card_le_card hsub
  have hsum : ∑ b ∈ Finset.range (k + 1), (endpts k b).card ≤ P.card := by
    rw [hfib]; exact Finset.sum_le_sum hle
  have := sum_endpts_ge k
  have h2 : (∑ b ∈ Finset.range (k + 1), ((endpts k b).card : ℝ)) ≤ (P.card : ℝ) := by
    exact_mod_cast hsum
  linarith

/-- **C1.** For `1 ≤ m` and `3^k ≤ 2^m`, `(3/2)^k ≤ rank (cutMat k m)`. -/
theorem cut_rank_three_halves (k m : ℕ) (hm1 : 1 ≤ m) (hm : 3 ^ k ≤ 2 ^ m) :
    (3 / 2 : ℝ) ^ k ≤ (cutMat k m).rank := by
  have h1 := pairs_card_ge k
  have h2 : (((Finset.Ico (0:ℤ) (2 ^ k)).image (fun r => (odd (itin k r), Tn k r))).card : ℝ)
      ≤ (cutMat k m).rank := by exact_mod_cast cut_rank_pairs k m hm1 hm
  linarith

end FiniteRank

#print axioms FiniteRank.pair_val
#print axioms FiniteRank.cut_rank_pairs
#print axioms FiniteRank.cut_rank_three_halves

