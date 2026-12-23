import Mathlib

/-!
# U3: selection theorem for the original Collatz permutation `L`

Domain and branch convention.  `L : ℤ → ℤ` is defined on all integers by the residue of `x` modulo 3
(`x % 3 ∈ {0,1,2}`, `x / 3` the floor quotient):

* `x = 3n`     ↦ `L x = 2n`,
* `x = 3n + 1` ↦ `L x = 4n + 1`,
* `x = 3n + 2` ↦ `L x = 4n + 3`.

On the nonnegative integers `L` is the permutation of `ℕ` from the original Collatz-permutation
formulation (`L_bijOn_nonneg`).  The ternary itinerary `tv k x` records the residues mod 3 of
`x, L x, …, L^(k-1) x`.

Main results:
* `tv_eq_iff`:  `tv k x = tv k y ↔ 3^k ∣ x - y`  (selection identity, over all integers);
* `exists_unique_rep`: every length-`k` ternary word has exactly one starting residue in `[0, 3^k)`.

No statement about positive-integer convergence is made.
-/

namespace TernarySelection

/-- The original permutation, extended to `ℤ` by the same three branch formulas. -/
def L (x : ℤ) : ℤ :=
  if x % 3 = 0 then 2 * (x / 3)
  else if x % 3 = 1 then 4 * (x / 3) + 1
  else 4 * (x / 3) + 3

/-- The residue symbol of `x` mod 3, as an element of `Fin 3`. -/
def sym (x : ℤ) : Fin 3 := ⟨(x % 3).toNat, by omega⟩

lemma sym_eq_iff (x y : ℤ) : sym x = sym y ↔ x % 3 = y % 3 := by
  unfold sym; rw [Fin.mk.injEq]; omega

/-- Ternary itinerary: the first `k` residue symbols of the `L`-orbit of `x`. -/
def tv : (k : ℕ) → ℤ → List.Vector (Fin 3) k
  | 0, _ => List.Vector.nil
  | k + 1, x => List.Vector.cons (sym x) (tv k (L x))

lemma cons_inj' {n : ℕ} (a b : Fin 3) (v w : List.Vector (Fin 3) n) :
    List.Vector.cons a v = List.Vector.cons b w ↔ a = b ∧ v = w := by
  constructor
  · intro h
    exact ⟨by simpa using congrArg List.Vector.head h, by simpa using congrArg List.Vector.tail h⟩
  · rintro ⟨rfl, rfl⟩; rfl

/-- On a common branch, `L` multiplies the difference by `2/3` or `4/3`. -/
lemma L_sub {x y : ℤ} (h : x % 3 = y % 3) :
    ∃ c : ℤ, (c = 2 ∨ c = 4) ∧ 3 * (L x - L y) = c * (x - y) := by
  unfold L
  have h0 : x % 3 = 0 ∨ x % 3 = 1 ∨ x % 3 = 2 := by omega
  rcases h0 with h0 | h0 | h0
  · have h1 : y % 3 = 0 := by omega
    exact ⟨2, Or.inl rfl, by simp only [h0, h1, if_true]; omega⟩
  · have h1 : y % 3 = 1 := by omega
    exact ⟨4, Or.inr rfl, by simp only [h0, h1]; norm_num; omega⟩
  · have h1 : y % 3 = 2 := by omega
    exact ⟨4, Or.inr rfl, by simp only [h0, h1]; norm_num; omega⟩

lemma coprime_c {c : ℤ} (hc : c = 2 ∨ c = 4) (k : ℕ) : IsCoprime ((3 : ℤ) ^ k) c := by
  apply IsCoprime.pow_left
  rcases hc with rfl | rfl
  · exact ⟨1, -1, by norm_num⟩
  · exact ⟨-1, 1, by norm_num⟩

/-- **Selection identity.**  The first `k` ternary symbols of `x` and `y` agree iff `3^k ∣ x - y`. -/
theorem tv_eq_iff : ∀ (k : ℕ) (x y : ℤ), tv k x = tv k y ↔ (3 : ℤ) ^ k ∣ x - y
  | 0, x, y => by simp [tv]
  | k + 1, x, y => by
    have ih := tv_eq_iff k (L x) (L y)
    simp only [tv, cons_inj', sym_eq_iff, ih]
    constructor
    · rintro ⟨hr, hd⟩
      obtain ⟨c, hc, hLs⟩ := L_sub hr
      have h3 : (3 : ℤ) ^ (k + 1) ∣ c * (x - y) := by
        rw [← hLs, pow_succ']
        exact mul_dvd_mul_left 3 hd
      exact (coprime_c hc (k + 1)).dvd_of_dvd_mul_left h3
    · intro h
      have h3 : (3 : ℤ) ∣ x - y := (dvd_pow_self 3 (Nat.succ_ne_zero k)).trans h
      have hr : x % 3 = y % 3 := by omega
      refine ⟨hr, ?_⟩
      obtain ⟨c, hc, hLs⟩ := L_sub hr
      have h3' : (3 : ℤ) ^ (k + 1) ∣ 3 * (L x - L y) := by
        rw [hLs]; exact h.mul_left c
      rw [pow_succ'] at h3'
      exact (mul_dvd_mul_iff_left (by norm_num : (3 : ℤ) ≠ 0)).1 h3'

/-- **Canonical starting residue.**  Every length-`k` ternary word is the itinerary of exactly one
integer in `[0, 3^k)`. -/
theorem exists_unique_rep (k : ℕ) (w : List.Vector (Fin 3) k) :
    ∃! r : ℤ, r ∈ Finset.Ico (0 : ℤ) (3 ^ k) ∧ tv k r = w := by
  have hinj : Set.InjOn (tv k) (Finset.Ico (0 : ℤ) (3 ^ k) : Set ℤ) := by
    intro x hx y hy hxy
    simp only [Finset.coe_Ico, Set.mem_Ico] at hx hy
    have hd := (tv_eq_iff k x y).1 hxy
    have : x - y = 0 := Int.eq_zero_of_abs_lt_dvd hd (by rw [abs_lt]; constructor <;> linarith)
    omega
  have hcard : ((Finset.Ico (0 : ℤ) (3 ^ k)).image (tv k)).card = Fintype.card (List.Vector (Fin 3) k) := by
    rw [Finset.card_image_of_injOn hinj, Int.card_Ico, card_vector, Fintype.card_fin]
    simp only [sub_zero]
    exact_mod_cast Int.toNat_natCast (3 ^ k)
  have huniv := Finset.eq_univ_of_card _ hcard
  have hw : w ∈ (Finset.Ico (0 : ℤ) (3 ^ k)).image (tv k) := by rw [huniv]; exact Finset.mem_univ w
  obtain ⟨r, hr, hrw⟩ := Finset.mem_image.1 hw
  refine ⟨r, ⟨hr, hrw⟩, ?_⟩
  rintro s ⟨hs, hsw⟩
  exact hinj (by simpa using hs) (by simpa using hr) (hsw.trans hrw.symm)

/-- `L` preserves nonnegativity. -/
lemma L_nonneg {x : ℤ} (hx : 0 ≤ x) : 0 ≤ L x := by
  unfold L; split_ifs <;> omega

/-- `L` is a permutation of the nonnegative integers. -/
theorem L_bijOn_nonneg : Set.BijOn L (Set.Ici 0) (Set.Ici 0) := by
  refine ⟨fun x hx => L_nonneg hx, ?_, ?_⟩
  · intro x hx y hy hxy
    simp only [Set.mem_Ici] at hx hy
    unfold L at hxy
    split_ifs at hxy <;> omega
  · intro m hm
    simp only [Set.mem_Ici] at hm
    have hm4 : m % 2 = 0 ∨ m % 4 = 1 ∨ m % 4 = 3 := by omega
    rcases hm4 with h | h | h
    · refine ⟨3 * (m / 2), by simp only [Set.mem_Ici]; omega, ?_⟩
      unfold L; split_ifs <;> omega
    · refine ⟨3 * (m / 4) + 1, by simp only [Set.mem_Ici]; omega, ?_⟩
      unfold L; split_ifs <;> omega
    · refine ⟨3 * (m / 4) + 2, by simp only [Set.mem_Ici]; omega, ?_⟩
      unfold L; split_ifs <;> omega

end TernarySelection

#print axioms TernarySelection.tv_eq_iff
#print axioms TernarySelection.exists_unique_rep
#print axioms TernarySelection.L_bijOn_nonneg
