import Mathlib

/-!
# The shortcut Collatz map: affine composition and the selection isometry

First formalization step for the Book VII chapter. Separate from the chapter package.

* `T` is the shortcut map on `ℤ`: `x ↦ x/2` for even `x`, `x ↦ (3x+1)/2` for odd `x`.
* `affine_composition`: along a word `w` that `x` follows, `2^|w| · T^|w|(x) = 3^b x + d(w)`, where `b` counts the
  odd steps and `d(true :: w) = 3^b(w) + 2 d(w)`, `d(false :: w) = 2 d(w)`.
* `two_pow_dvd_sub_iff`: the first `k` parities of `x` and `y` agree exactly when `2^k ∣ x - y`
  (the selection identity: common prefix length equals the 2-adic valuation of `x - y`).

Also: itineraries `itin`, canonical representatives `Pk` (existence, uniqueness, compatibility under
reduction mod 2^k), the stabilization characterization of positive-integer realizability
(`realizable_iff_stabilizes`, an elementary restatement), and `allodd_not_realized`.

Status: compiled, no `sorry`. See the axiom audit at the end.
-/

namespace ShortcutSelection

/-- The shortcut Collatz map on the integers. -/
def T (x : ℤ) : ℤ := if x % 2 = 0 then x / 2 else (3 * x + 1) / 2

/-- Parity as a Boolean: `true` for odd. -/
def par (x : ℤ) : Bool := decide (x % 2 = 1)

lemma T_even {x : ℤ} (h : x % 2 = 0) : 2 * T x = x := by
  unfold T; rw [if_pos h]; omega

lemma T_odd {x : ℤ} (h : x % 2 = 1) : 2 * T x = 3 * x + 1 := by
  unfold T; rw [if_neg (by omega)]; omega

/-- Iterates of `T`. -/
def Tn : ℕ → ℤ → ℤ
  | 0, x => x
  | n + 1, x => Tn n (T x)

/-- The word `w` is followed by `x`: the `i`-th parity of the orbit of `x` is `w i`. -/
def follows : List Bool → ℤ → Prop
  | [], _ => True
  | c :: w, x => par x = c ∧ follows w (T x)

/-- Number of odd steps (letters `true`). -/
def odd : List Bool → ℕ
  | [] => 0
  | c :: w => (if c then 1 else 0) + odd w

/-- The additive offset of the affine map of a word. -/
def off : List Bool → ℤ
  | [] => 0
  | false :: w => 2 * off w
  | true :: w => 3 ^ (odd w) + 2 * off w

theorem affine_composition : ∀ (w : List Bool) (x : ℤ), follows w x →
    2 ^ w.length * Tn w.length x = 3 ^ (odd w) * x + off w
  | [], x, _ => by simp [Tn, odd, off]
  | c :: w, x, ⟨hc, hw⟩ => by
    have ih := affine_composition w (T x) hw
    cases c
    · have hx : x % 2 = 0 := by
        unfold par at hc; simp at hc; omega
      have h2 := T_even hx
      have ho : odd (false :: w) = odd w := by simp [odd]
      rw [ho]
      simp only [List.length_cons, Tn, off, pow_succ]
      calc 2 ^ w.length * 2 * Tn w.length (T x) = 2 * (2 ^ w.length * Tn w.length (T x)) := by ring
        _ = 2 * (3 ^ odd w * T x + off w) := by rw [ih]
        _ = 3 ^ odd w * (2 * T x) + 2 * off w := by ring
        _ = 3 ^ odd w * x + 2 * off w := by rw [h2]
    · have hx : x % 2 = 1 := by
        unfold par at hc; simpa using hc
      have h2 := T_odd hx
      have ho : odd (true :: w) = 1 + odd w := by simp [odd]
      rw [ho]
      simp only [List.length_cons, Tn, off, pow_succ]
      calc 2 ^ w.length * 2 * Tn w.length (T x) = 2 * (2 ^ w.length * Tn w.length (T x)) := by ring
        _ = 2 * (3 ^ odd w * T x + off w) := by rw [ih]
        _ = 3 ^ odd w * (2 * T x) + 2 * off w := by ring
        _ = 3 ^ odd w * (3 * x + 1) + 2 * off w := by rw [h2]
        _ = 3 ^ (1 + odd w) * x + (3 ^ odd w + 2 * off w) := by ring

/-- One step of the selection identity. If `x ≡ y (mod 2)` then `T x - T y` is `(x - y)/2` times 1 or 3. -/
lemma T_sub {x y : ℤ} (h : x % 2 = y % 2) :
    2 * (T x - T y) = (if x % 2 = 0 then 1 else 3) * (x - y) := by
  rcases Int.emod_two_eq_zero_or_one x with hx | hx
  · have hy : y % 2 = 0 := by omega
    have := T_even hx; have := T_even hy
    simp [hx]; omega
  · have hy : y % 2 = 1 := by omega
    have := T_odd hx; have := T_odd hy
    simp [hx]; omega

/-- The selection identity: the first `k` parities of `x` and `y` agree iff `2^k ∣ x - y`. -/
theorem two_pow_dvd_sub_iff : ∀ (k : ℕ) (x y : ℤ),
    (∀ i < k, par (Tn i x) = par (Tn i y)) ↔ (2 ^ k : ℤ) ∣ x - y := by
  intro k
  induction k with
  | zero => intro x y; simp
  | succ k ih =>
    intro x y
    constructor
    · intro h
      have h0 : par x = par y := by simpa [Tn] using h 0 (by omega)
      have hmod : x % 2 = y % 2 := by
        revert h0; unfold par; intro h0
        have h1 := decide_eq_decide.1 h0
        omega
      have htail : ∀ i < k, par (Tn i (T x)) = par (Tn i (T y)) := by
        intro i hi; simpa [Tn] using h (i + 1) (by omega)
      obtain ⟨m, hm⟩ := (ih (T x) (T y)).1 htail
      have hs := T_sub hmod
      rcases Int.emod_two_eq_zero_or_one x with hx | hx
      · simp [hx] at hs
        exact ⟨m, by rw [pow_succ]; linarith⟩
      · simp [hx] at hs
        have h3 : (2 : ℤ) ^ (k + 1) ∣ 3 * (x - y) := ⟨m, by rw [pow_succ]; linarith⟩
        have hcop : IsCoprime ((2 : ℤ) ^ (k + 1)) 3 :=
          IsCoprime.pow_left ⟨-1, 1, by norm_num⟩
        exact hcop.dvd_of_dvd_mul_left h3
    · intro h i hi
      have h2 : (2 : ℤ) ∣ x - y := (dvd_pow_self 2 (by omega : k + 1 ≠ 0)).trans h
      have hmod : x % 2 = y % 2 := by omega
      rcases Nat.eq_zero_or_pos i with hi0 | hi1
      · subst hi0
        simp only [Tn]; unfold par; rw [hmod]
      · obtain ⟨j, rfl⟩ : ∃ j, i = j + 1 := ⟨i - 1, by omega⟩
        have hs := T_sub hmod
        have hk : (2 : ℤ) ^ k ∣ T x - T y := by
          obtain ⟨m, hm⟩ := h
          rw [pow_succ] at hm
          rcases Int.emod_two_eq_zero_or_one x with hx | hx
          · simp [hx] at hs
            exact ⟨m, by linarith⟩
          · simp [hx] at hs
            exact ⟨m * 3, by linarith⟩
        have := (ih (T x) (T y)).2 hk j (by omega)
        simpa [Tn] using this

/-- The number of odd steps is at most the length. -/
lemma odd_le_length : ∀ w : List Bool, odd w ≤ w.length
  | [] => by simp [odd]
  | c :: w => by
    have := odd_le_length w
    cases c <;> simp [odd] <;> omega

/-- The offset is nonnegative. -/
lemma off_nonneg : ∀ w : List Bool, 0 ≤ off w
  | [] => by simp [off]
  | false :: w => by simp only [off]; have := off_nonneg w; omega
  | true :: w => by
    simp only [off]; have := off_nonneg w
    have : (0:ℤ) ≤ 3 ^ odd w := by positivity
    omega

/-- Cut-rank offset bound: `off w · 2^b < 2^k · 3^b`, with `k = |w|` and `b` the number of odd steps.
Equivalently `0 ≤ off w < 2^(k-b) 3^b`: the offsets of a fixed-`b` family live in a short interval. -/
theorem off_bound : ∀ w : List Bool, off w * 2 ^ odd w < 2 ^ w.length * 3 ^ odd w
  | [] => by simp [off, odd]
  | false :: w => by
    have ih := off_bound w
    have ho : odd (false :: w) = odd w := by simp [odd]
    rw [ho]; simp only [off, List.length_cons, pow_succ]
    nlinarith [ih]
  | true :: w => by
    have ih := off_bound w
    have hb := odd_le_length w
    have ho : odd (true :: w) = 1 + odd w := by simp [odd]
    have h2 : (2:ℤ) ^ odd w ≤ 2 ^ w.length := pow_le_pow_right₀ (by norm_num) hb
    have h3 : (0:ℤ) < 3 ^ odd w := by positivity
    rw [ho]; simp only [off, List.length_cons, pow_succ, pow_add]
    nlinarith [ih, mul_le_mul_of_nonneg_right h2 h3.le]

lemma off_false (w : List Bool) : off (false :: w) = 2 * off w := by simp [off]
lemma off_true (w : List Bool) : off (true :: w) = 3 ^ odd w + 2 * off w := by simp [off]
lemma odd_false (w : List Bool) : odd (false :: w) = odd w := by simp [odd]
lemma odd_true (w : List Bool) : odd (true :: w) = 1 + odd w := by simp [odd]

/-- `3^n` is odd. -/
lemma three_pow_odd (n : ℕ) : (3 : ℤ) ^ n % 2 = 1 := by
  induction n with
  | zero => norm_num
  | succ n ih => rw [pow_succ]; omega

/-- Parity of the offset reads off the first symbol: `D(B w)` is odd and `D(A w)` is even. -/
lemma off_parity_true (w : List Bool) : off (true :: w) % 2 = 1 := by
  rw [off_true]; have := three_pow_odd (odd w); omega

lemma off_parity_false (w : List Bool) : off (false :: w) % 2 = 0 := by
  rw [off_false]; omega

/-- **Offset injectivity.** Two words of the same length with the same number of odd steps and the
same offset are equal. Parity of `D` identifies the first symbol; the recursion
`D(Aw) = 2D(w)`, `D(Bw) = 3^b(w) + 2D(w)` then gives the suffix by induction. -/
theorem off_injective : ∀ (u v : List Bool), u.length = v.length → odd u = odd v → off u = off v → u = v
  | [], [], _, _, _ => rfl
  | [], _ :: _, h, _, _ => by simp at h
  | _ :: _, [], h, _, _ => by simp at h
  | a :: u, b :: v, hl, ho, hd => by
    have hl' : u.length = v.length := by simpa using hl
    cases a <;> cases b
    · have ho' : odd u = odd v := by rwa [odd_false, odd_false] at ho
      rw [off_false, off_false] at hd
      rw [off_injective u v hl' ho' (by omega)]
    · exfalso
      have h1 := off_parity_false u; have h2 := off_parity_true v; omega
    · exfalso
      have h1 := off_parity_true u; have h2 := off_parity_false v; omega
    · have ho' : odd u = odd v := by rw [odd_true, odd_true] at ho; omega
      rw [off_true, off_true, ho'] at hd
      rw [off_injective u v hl' ho' (by omega)]

/-- The offset bound in the form `0 ≤ D < 2^(k-b) 3^b`. -/
theorem off_lt (w : List Bool) : off w < 2 ^ (w.length - odd w) * 3 ^ odd w := by
  have h := off_bound w
  have hb := odd_le_length w
  have hk : (2:ℤ) ^ w.length = 2 ^ (w.length - odd w) * 2 ^ odd w := by
    rw [← pow_add]; congr 1; omega
  rw [hk] at h
  have hp : (0:ℤ) < 2 ^ odd w := by positivity
  nlinarith [h, hp]

/-- **Endpoint multiplicity bound (interval form).** NOTE: this is weaker than the elementary bound
`card ≤ C(k,b) ≤ 2^k ≤ 2^(k-b) 3^b`; its value is the injective offset representation, not the count.

(Original statement:) The words of length `k` with exactly `b` odd steps number at most
`2^(k-b) 3^b`, because their offsets are distinct integers in `[0, 2^(k-b) 3^b)`. -/
theorem card_words_le (S : Finset (List Bool)) (k b : ℕ)
    (hS : ∀ w ∈ S, w.length = k ∧ odd w = b) :
    (S.card : ℤ) ≤ 2 ^ (k - b) * 3 ^ b := by
  have hinj : Set.InjOn off (S : Set (List Bool)) := by
    intro u hu v hv huv
    obtain ⟨h1, h2⟩ := hS u hu; obtain ⟨h3, h4⟩ := hS v hv
    exact off_injective u v (by omega) (by omega) huv
  have hmaps : ∀ w ∈ S, off w ∈ Finset.Ico (0:ℤ) (2 ^ (k - b) * 3 ^ b) := by
    intro w hw
    obtain ⟨h1, h2⟩ := hS w hw
    have := off_lt w; have := off_nonneg w
    rw [h1, h2] at *
    simp only [Finset.mem_Ico]; exact ⟨by assumption, by assumption⟩
  have h := Finset.card_le_card_of_injOn off hmaps hinj
  rw [Int.card_Ico, sub_zero] at h
  have hpos : (0:ℤ) ≤ 2 ^ (k - b) * 3 ^ b := by positivity
  have := Int.toNat_of_nonneg hpos
  omega

/-! ## Infinite itineraries and realizability -/

/-- The itinerary word of `x` of length `k`. -/
def itin : ℕ → ℤ → List Bool
  | 0, _ => []
  | k + 1, x => par x :: itin k (T x)

lemma itin_length : ∀ (k : ℕ) (x : ℤ), (itin k x).length = k
  | 0, _ => rfl
  | k + 1, x => by simp [itin, itin_length k]

lemma follows_itin : ∀ (k : ℕ) (x : ℤ), follows (itin k x) x
  | 0, _ => trivial
  | k + 1, x => ⟨rfl, follows_itin k (T x)⟩

lemma itin_eq_iff : ∀ (k : ℕ) (x y : ℤ),
    itin k x = itin k y ↔ ∀ i < k, par (Tn i x) = par (Tn i y)
  | 0, x, y => by simp [itin]
  | k + 1, x, y => by
    rw [itin, itin, List.cons.injEq, itin_eq_iff k]
    constructor
    · rintro ⟨h0, h⟩ i hi
      cases i with
      | zero => simpa [Tn] using h0
      | succ j => simpa [Tn] using h j (by omega)
    · intro h
      exact ⟨by simpa [Tn] using h 0 (by omega),
             fun j hj => by simpa [Tn] using h (j + 1) (by omega)⟩

theorem itin_eq_iff_dvd (k : ℕ) (x y : ℤ) : itin k x = itin k y ↔ (2 ^ k : ℤ) ∣ x - y := by
  rw [itin_eq_iff]; exact two_pow_dvd_sub_iff k x y

lemma itin_succ : ∀ (k : ℕ) (z : ℤ), itin (k + 1) z = itin k z ++ [par (Tn k z)]
  | 0, z => by simp [itin, Tn]
  | k + 1, z => by
    rw [itin, itin_succ k (T z), itin]; simp [Tn]

lemma itin_getElem? : ∀ (k : ℕ) (x : ℤ) (i : ℕ), i < k → (itin k x)[i]? = some (par (Tn i x))
  | 0, _, _, h => by omega
  | k + 1, x, 0, _ => by simp [itin, Tn]
  | k + 1, x, j + 1, h => by
    simp only [itin, List.getElem?_cons_succ, Tn]
    exact itin_getElem? k (T x) j (by omega)

/-- Adding `2^k` flips the parity of the `k`-th step: `T^k(x + 2^k) = T^k x + 3^b`. -/
lemma Tn_add_pow (k : ℕ) (x : ℤ) :
    Tn k (x + 2 ^ k) = Tn k x + 3 ^ (odd (itin k x)) := by
  have hd : itin k (x + 2 ^ k) = itin k x := by
    rw [itin_eq_iff_dvd]; simp
  have h1 := affine_composition (itin k x) x (follows_itin k x)
  have h2 := affine_composition (itin k x) (x + 2 ^ k) (by rw [← hd]; exact follows_itin k _)
  rw [itin_length] at h1 h2
  have hp : (0:ℤ) < 2 ^ k := by positivity
  have : (2:ℤ) ^ k * Tn k (x + 2 ^ k) = 2 ^ k * (Tn k x + 3 ^ (odd (itin k x))) := by
    nlinarith [h1, h2]
  exact mul_left_cancel₀ hp.ne' this

/-- Every finite word of length `k` is the itinerary of a residue in `[0, 2^k)`. -/
theorem itin_surj : ∀ (k : ℕ) (u : List Bool), u.length = k →
    ∃ x : ℤ, 0 ≤ x ∧ x < 2 ^ k ∧ itin k x = u
  | 0, u, h => ⟨0, le_refl _, by norm_num, by
      rw [List.length_eq_zero_iff] at h; subst h; simp [itin]⟩
  | k + 1, u, h => by
    obtain ⟨u', c, rfl⟩ : ∃ u' c, u = u' ++ [c] := by
      rcases List.eq_nil_or_concat u with h0 | ⟨u', c, h0⟩
      · subst h0; simp at h
      · exact ⟨u', c, by simpa using h0⟩
    have hl : u'.length = k := by simp at h; omega
    obtain ⟨x, hx0, hx1, hx⟩ := itin_surj k u' hl
    have hflip : par (Tn k (x + 2 ^ k)) ≠ par (Tn k x) := by
      rw [Tn_add_pow]; unfold par
      have := three_pow_odd (odd (itin k x))
      intro hh
      have := decide_eq_decide.1 hh
      omega
    have hp : (2:ℤ) ^ (k + 1) = 2 * 2 ^ k := by ring
    by_cases hc : par (Tn k x) = c
    · exact ⟨x, hx0, by omega, by rw [itin_succ, hx, hc]⟩
    · have hd : itin k (x + 2 ^ k) = itin k x := by rw [itin_eq_iff_dvd]; simp
      refine ⟨x + 2 ^ k, by positivity, by omega, ?_⟩
      rw [itin_succ, hd, hx]
      have : par (Tn k (x + 2 ^ k)) = c := by
        revert hflip hc; cases par (Tn k (x + 2 ^ k)) <;> cases par (Tn k x) <;> cases c <;> simp
      rw [this]

/-- Length-`k` prefix of an infinite word. -/
def pre (w : ℕ → Bool) (k : ℕ) : List Bool := (List.range k).map w

/-- `r` is the canonical representative of `w` at level `k`. -/
def Pk (w : ℕ → Bool) (k : ℕ) (r : ℤ) : Prop := 0 ≤ r ∧ r < 2 ^ k ∧ itin k r = pre w k

lemma pre_length (w : ℕ → Bool) (k : ℕ) : (pre w k).length = k := by simp [pre]

/-- Existence of the level-`k` representative (every finite word is realizable). -/
theorem Pk_exists (w : ℕ → Bool) (k : ℕ) : ∃ r, Pk w k r := by
  obtain ⟨x, h0, h1, h2⟩ := itin_surj k (pre w k) (pre_length w k)
  exact ⟨x, h0, h1, h2⟩

/-- Uniqueness of the level-`k` representative. -/
theorem Pk_unique {w : ℕ → Bool} {k : ℕ} {r s : ℤ} (hr : Pk w k r) (hs : Pk w k s) : r = s := by
  have hd : (2 ^ k : ℤ) ∣ r - s := (itin_eq_iff_dvd k r s).1 (hr.2.2.trans hs.2.2.symm)
  have : r - s = 0 := Int.eq_zero_of_abs_lt_dvd hd (by
    rw [abs_lt]; constructor <;> linarith [hr.1, hr.2.1, hs.1, hs.2.1])
  omega

/-- Compatibility under reduction: the level-`k+1` representative reduces to the level-`k` one. -/
theorem Pk_compat {w : ℕ → Bool} {k : ℕ} {r : ℤ} (h : Pk w (k + 1) r) : Pk w k (r % 2 ^ k) := by
  have hp : (0:ℤ) < 2 ^ k := by positivity
  refine ⟨Int.emod_nonneg _ hp.ne', Int.emod_lt_of_pos _ hp, ?_⟩
  have h1 : itin k (r % 2 ^ k) = itin k r := by
    rw [itin_eq_iff_dvd]
    exact ⟨-(r / 2 ^ k), by rw [Int.emod_def]; ring⟩
  rw [h1]
  have h2 := h.2.2
  rw [itin_succ] at h2
  have h3 : pre w (k + 1) = pre w k ++ [w k] := by simp [pre, List.range_succ]
  rw [h3] at h2
  exact List.append_inj_left' h2 rfl

/-- **Characterization.** `w` is the itinerary of a positive integer `m` iff its canonical
representatives are eventually constant, equal to `m > 0`. (An elementary restatement, not a
solution of anything: it names the object to study.) -/
theorem realizable_iff_stabilizes (w : ℕ → Bool) :
    (∃ m : ℤ, 0 < m ∧ ∃ K : ℕ, ∀ k ≥ K, Pk w k m) ↔ ∃ m : ℤ, 0 < m ∧ ∀ i, par (Tn i m) = w i := by
  constructor
  · rintro ⟨m, hm, K, hK⟩ 
    refine ⟨m, hm, fun i => ?_⟩
    have h := (hK (K + i + 1) (by omega)).2.2
    have := congrArg (fun l => l[i]?) h
    simp only [pre, List.getElem?_map, List.getElem?_range (by omega : i < K + i + 1)] at this
    rw [itin_getElem? _ _ _ (by omega)] at this
    simpa using this
  · rintro ⟨m, hm, h⟩
    refine ⟨m, hm, m.toNat, fun k hk => ⟨hm.le, ?_, ?_⟩⟩
    · have h1 : m < 2 ^ m.toNat := by
        have := Nat.lt_two_pow_self (n := m.toNat)
        have h2 : (m.toNat : ℤ) < ((2 ^ m.toNat : ℕ) : ℤ) := by exact_mod_cast this
        have h3 : (m.toNat : ℤ) = m := Int.toNat_of_nonneg hm.le
        push_cast at h2; omega
      have h4 : (2:ℤ) ^ m.toNat ≤ 2 ^ k := pow_le_pow_right₀ (by norm_num) hk
      omega
    · apply List.ext_getElem?
      intro i
      by_cases hi : i < k
      · rw [itin_getElem? _ _ _ hi]
        simp [pre, List.getElem?_map, List.getElem?_range hi, h i]
      · have h1 : (itin k m)[i]? = none := by
          rw [List.getElem?_eq_none]; rw [itin_length]; omega
        have h2 : (pre w k)[i]? = none := by
          rw [List.getElem?_eq_none]; rw [pre_length]; omega
        rw [h1, h2]

/-- The all-odd word is realized by the 2-adic `-1` (so it has canonical representatives `2^k - 1`)
but by no nonnegative integer: 2-adic realizability is strictly weaker than integer realizability. -/
theorem allodd_not_realized : ¬ ∃ m : ℤ, 0 ≤ m ∧ ∀ i, par (Tn i m) = true := by
  rintro ⟨m, hm, h⟩
  have hT : T (-1) = -1 := by unfold T; norm_num
  have hTn : ∀ i, Tn i (-1) = -1 := by
    intro i; induction i with
    | zero => rfl
    | succ n ih => simp only [Tn, hT]; exact ih
  have hpar : par (-1) = true := by unfold par; norm_num
  have hk : ∀ k : ℕ, (2 ^ k : ℤ) ∣ m + 1 := by
    intro k
    have := (itin_eq_iff_dvd k m (-1)).1 ((itin_eq_iff k m (-1)).2 (fun i _ => by
      rw [h i, hTn, hpar]))
    simpa using this
  have h1 := Int.le_of_dvd (by omega) (hk (m + 1).toNat)
  have h2 : ((m + 1).toNat : ℤ) < ((2 ^ (m + 1).toNat : ℕ) : ℤ) := by
    exact_mod_cast Nat.lt_two_pow_self (n := (m + 1).toNat)
  have h3 : ((m + 1).toNat : ℤ) = m + 1 := Int.toNat_of_nonneg (by omega)
  push_cast at h2; omega


/-! ## The normalized observable `E_n = r_n / 2^n` -/

lemma itin_eq_pre_iff (w : ℕ → Bool) (m : ℤ) (k : ℕ) :
    itin k m = pre w k ↔ ∀ i < k, par (Tn i m) = w i := by
  constructor
  · intro h i hi
    have := congrArg (fun l => l[i]?) h
    simp only [pre, List.getElem?_map, List.getElem?_range hi] at this
    rw [itin_getElem? _ _ _ hi] at this
    simpa using this
  · intro h
    apply List.ext_getElem?
    intro i
    by_cases hi : i < k
    · rw [itin_getElem? _ _ _ hi]
      simp [pre, List.getElem?_map, List.getElem?_range hi, h i hi]
    · have h1 : (itin k m)[i]? = none := by
        rw [List.getElem?_eq_none]; rw [itin_length]; omega
      have h2 : (pre w k)[i]? = none := by
        rw [List.getElem?_eq_none]; rw [pre_length]; omega
      rw [h1, h2]

/-- The canonical representative of `w` at level `n`. -/
noncomputable def rep (w : ℕ → Bool) (n : ℕ) : ℤ := Classical.choose (Pk_exists w n)

lemma rep_spec (w : ℕ → Bool) (n : ℕ) : Pk w n (rep w n) := Classical.choose_spec (Pk_exists w n)

lemma rep_nonneg (w : ℕ → Bool) (n : ℕ) : 0 ≤ rep w n := (rep_spec w n).1
lemma rep_lt (w : ℕ → Bool) (n : ℕ) : rep w n < 2 ^ n := (rep_spec w n).2.1

/-- Reduction: `r_n = r_{n+1} mod 2^n`. -/
lemma rep_eq_succ_mod (w : ℕ → Bool) (n : ℕ) : rep w n = rep w (n + 1) % 2 ^ n :=
  Pk_unique (rep_spec w n) (Pk_compat (rep_spec w (n + 1)))

/-- The binary digit `ε_n = ⌊ r_{n+1} / 2^n ⌋`. -/
noncomputable def eps (w : ℕ → Bool) (n : ℕ) : ℤ := rep w (n + 1) / 2 ^ n

lemma eps_cases (w : ℕ → Bool) (n : ℕ) : eps w n = 0 ∨ eps w n = 1 := by
  have hp : (0:ℤ) < 2 ^ n := by positivity
  have h0 : 0 ≤ eps w n := Int.ediv_nonneg (rep_nonneg w _) hp.le
  have h1 : eps w n < 2 := by
    apply Int.ediv_lt_of_lt_mul hp
    have := rep_lt w (n + 1); rw [pow_succ] at this; linarith
  omega

/-- **Binary increments:** `r_{n+1} = r_n + 2^n ε_n`. -/
theorem rep_succ (w : ℕ → Bool) (n : ℕ) : rep w (n + 1) = rep w n + 2 ^ n * eps w n := by
  have h := Int.emod_add_mul_ediv (rep w (n + 1)) (2 ^ n)
  rw [← rep_eq_succ_mod] at h
  unfold eps; linarith

/-- The normalized observable. -/
noncomputable def E (w : ℕ → Bool) (n : ℕ) : ℝ := (rep w n : ℝ) / 2 ^ n

lemma E_nonneg (w : ℕ → Bool) (n : ℕ) : 0 ≤ E w n := by
  unfold E; have := rep_nonneg w n; positivity

lemma E_lt_one (w : ℕ → Bool) (n : ℕ) : E w n < 1 := by
  unfold E
  rw [div_lt_one (by positivity)]
  exact_mod_cast rep_lt w n

/-- **Exact recurrence:** `E_{n+1} = (E_n + ε_n)/2`. -/
theorem E_succ (w : ℕ → Bool) (n : ℕ) : E w (n + 1) = (E w n + (eps w n : ℝ)) / 2 := by
  unfold E
  have := rep_succ w n
  have h : (rep w (n + 1) : ℝ) = rep w n + 2 ^ n * (eps w n : ℝ) := by exact_mod_cast this
  rw [h, pow_succ]
  field_simp


/-! ### Limits of `E_n` and the trichotomy -/

open Filter Topology in
lemma E_succ_of_eps1 (w : ℕ → Bool) (n : ℕ) (h : eps w n = 1) : E w (n + 1) = (E w n + 1) / 2 := by
  rw [E_succ, h]; simp

open Filter Topology in
lemma E_succ_of_eps0 (w : ℕ → Bool) (n : ℕ) (h : eps w n = 0) : E w (n + 1) = E w n / 2 := by
  rw [E_succ, h]; simp

open Filter Topology in
theorem tendsto_zero_iff (w : ℕ → Bool) :
    Tendsto (E w) atTop (𝓝 0) ↔ ∀ᶠ n in atTop, eps w n = 0 := by
  constructor
  · intro h
    have h1 := h.eventually (gt_mem_nhds (by norm_num : (0:ℝ) < 1 / 2))
    obtain ⟨N, hN⟩ := eventually_atTop.1 h1
    refine eventually_atTop.2 ⟨N, fun n hn => ?_⟩
    have := hN (n + 1) (by omega)
    rcases eps_cases w n with h0 | h1'
    · exact h0
    · have := E_succ_of_eps1 w n h1'
      have := E_nonneg w n
      linarith
  · intro h
    obtain ⟨N, hN⟩ := eventually_atTop.1 h
    have key : ∀ j : ℕ, E w (N + j) = E w N / 2 ^ j := by
      intro j; induction j with
      | zero => simp
      | succ j ih =>
        rw [← add_assoc, E_succ_of_eps0 w _ (hN _ (by omega)), ih, pow_succ]; ring
    have h2 : Tendsto (fun j : ℕ => E w N / 2 ^ j) atTop (𝓝 0) :=
      Tendsto.div_atTop tendsto_const_nhds (tendsto_pow_atTop_atTop_of_one_lt (by norm_num))
    rw [← tendsto_add_atTop_iff_nat N]
    simpa [add_comm, key] using h2

open Filter Topology in
theorem tendsto_one_iff (w : ℕ → Bool) :
    Tendsto (E w) atTop (𝓝 1) ↔ ∀ᶠ n in atTop, eps w n = 1 := by
  constructor
  · intro h
    have h1 := h.eventually (lt_mem_nhds (by norm_num : (1:ℝ) / 2 < 1))
    obtain ⟨N, hN⟩ := eventually_atTop.1 h1
    refine eventually_atTop.2 ⟨N, fun n hn => ?_⟩
    have := hN (n + 1) (by omega)
    rcases eps_cases w n with h0 | h1'
    · have := E_succ_of_eps0 w n h0
      have := E_lt_one w n
      linarith
    · exact h1'
  · intro h
    obtain ⟨N, hN⟩ := eventually_atTop.1 h
    have key : ∀ j : ℕ, 1 - E w (N + j) = (1 - E w N) / 2 ^ j := by
      intro j; induction j with
      | zero => simp
      | succ j ih =>
        rw [← add_assoc, E_succ_of_eps1 w _ (hN _ (by omega)), pow_succ]
        have : 1 - (E w (N + j) + 1) / 2 = (1 - E w (N + j)) / 2 := by ring
        rw [this, ih]; ring
    have h2 : Tendsto (fun j : ℕ => (1 - E w N) / 2 ^ j) atTop (𝓝 0) :=
      Tendsto.div_atTop tendsto_const_nhds (tendsto_pow_atTop_atTop_of_one_lt (by norm_num))
    have h3 : Tendsto (fun j : ℕ => E w (N + j)) atTop (𝓝 1) := by
      have : (fun j : ℕ => E w (N + j)) = fun j => 1 - (1 - E w N) / 2 ^ j := by
        funext j; have := key j; linarith
      rw [this]; simpa using (tendsto_const_nhds (x := (1:ℝ))).sub h2
    rw [← tendsto_add_atTop_iff_nat N]
    simpa [add_comm] using h3

open Filter Topology in
theorem no_limit_iff (w : ℕ → Bool) :
    (¬ ∃ L : ℝ, Tendsto (E w) atTop (𝓝 L)) ↔
      (∃ᶠ n in atTop, eps w n = 0) ∧ (∃ᶠ n in atTop, eps w n = 1) := by
  constructor
  · intro hno
    constructor
    · by_contra h
      rw [not_frequently] at h
      apply hno; refine ⟨1, (tendsto_one_iff w).2 ?_⟩
      filter_upwards [h] with n hn
      rcases eps_cases w n with h0 | h1
      · exact absurd h0 hn
      · exact h1
    · by_contra h
      rw [not_frequently] at h
      apply hno; refine ⟨0, (tendsto_zero_iff w).2 ?_⟩
      filter_upwards [h] with n hn
      rcases eps_cases w n with h0 | h1
      · exact h0
      · exact absurd h1 hn
  · rintro ⟨h0, h1⟩ ⟨L, hL⟩
    have hL1 : Tendsto (fun n => E w (n + 1)) atTop (𝓝 L) :=
      hL.comp (tendsto_add_atTop_nat 1)
    have hg1 : Tendsto (fun n => 2 * E w (n + 1) - E w n - 1) atTop (𝓝 (L - 1)) := by
      have := ((hL1.const_mul 2).sub hL).sub (tendsto_const_nhds (x := (1:ℝ)))
      convert this using 2; ring
    have hg0 : Tendsto (fun n => 2 * E w (n + 1) - E w n) atTop (𝓝 L) := by
      have := (hL1.const_mul 2).sub hL
      convert this using 2; ring
    have e1 : L - 1 ∈ ({0} : Set ℝ) := by
      refine isClosed_singleton.mem_of_frequently_of_tendsto ?_ hg1
      refine h1.mono (fun n hn => ?_)
      have := E_succ_of_eps1 w n hn
      simp only [Set.mem_singleton_iff]; linarith
    have e0 : L ∈ ({0} : Set ℝ) := by
      refine isClosed_singleton.mem_of_frequently_of_tendsto ?_ hg0
      refine h0.mono (fun n hn => ?_)
      have := E_succ_of_eps0 w n hn
      simp only [Set.mem_singleton_iff]; linarith
    simp only [Set.mem_singleton_iff] at e1 e0
    linarith


/-! ### The classification: nonnegative integer, negative integer, noninteger 2-adic point -/

/-- `m` realizes `w`: the itinerary of the integer `m` is `w`. -/
def realized (w : ℕ → Bool) (m : ℤ) : Prop := ∀ i, par (Tn i m) = w i

lemma rep_mod (w : ℕ → Bool) {k n : ℕ} (h : k ≤ n) : rep w k = rep w n % 2 ^ k := by
  induction n, h using Nat.le_induction with
  | base => exact (Int.emod_eq_of_lt (rep_nonneg w k) (rep_lt w k)).symm
  | succ n hn ih =>
    rw [ih, rep_eq_succ_mod w n]
    exact Int.emod_emod_of_dvd _ (pow_dvd_pow 2 hn)

theorem realized_iff_rep (w : ℕ → Bool) (m : ℤ) :
    realized w m ↔ ∀ k, rep w k = m % 2 ^ k := by
  constructor
  · intro h k
    have hp : (0:ℤ) < 2 ^ k := by positivity
    have h1 : itin k (m % 2 ^ k) = pre w k := by
      have : itin k (m % 2 ^ k) = itin k m := by
        rw [itin_eq_iff_dvd]; exact ⟨-(m / 2 ^ k), by rw [Int.emod_def]; ring⟩
      rw [this, itin_eq_pre_iff]; intro i _; exact h i
    exact Pk_unique (rep_spec w k)
      ⟨Int.emod_nonneg _ hp.ne', Int.emod_lt_of_pos _ hp, h1⟩
  · intro h i
    have h1 := (rep_spec w (i + 1)).2.2
    rw [h (i + 1)] at h1
    have h2 : itin (i + 1) m = pre w (i + 1) := by
      rw [← h1, itin_eq_iff_dvd]
      exact ⟨(m / 2 ^ (i + 1)), by rw [Int.emod_def]; ring⟩
    exact (itin_eq_pre_iff w m (i + 1)).1 h2 i (by omega)

/-- **Nonnegative integers.** `E_n → 0` iff `w` is the itinerary of a nonnegative integer. -/
theorem nonneg_iff (w : ℕ → Bool) :
    (∀ᶠ n in Filter.atTop, eps w n = 0) ↔ ∃ m : ℤ, 0 ≤ m ∧ realized w m := by
  constructor
  · intro h
    obtain ⟨N, hN⟩ := Filter.eventually_atTop.1 h
    have hc : ∀ j, rep w (N + j) = rep w N := by
      intro j; induction j with
      | zero => rfl
      | succ j ih => rw [← add_assoc, rep_succ, hN _ (by omega), ih]; simp
    refine ⟨rep w N, rep_nonneg w N, (realized_iff_rep w _).2 fun k => ?_⟩
    by_cases hk : k ≤ N
    · exact rep_mod w hk
    · have := hc (k - N)
      rw [show N + (k - N) = k by omega] at this
      rw [this]
      have h2 : (2:ℤ) ^ N ≤ 2 ^ k := pow_le_pow_right₀ (by norm_num) (by omega)
      exact (Int.emod_eq_of_lt (rep_nonneg w N) (by have := rep_lt w N; omega)).symm
  · rintro ⟨m, hm, hr⟩
    have hr' := (realized_iff_rep w m).1 hr
    refine Filter.eventually_atTop.2 ⟨m.toNat, fun n hn => ?_⟩
    have hlt : ∀ k ≥ m.toNat, m < 2 ^ k := by
      intro k hk
      have h1 := Nat.lt_two_pow_self (n := m.toNat)
      have h2 : (m.toNat : ℤ) < ((2 ^ m.toNat : ℕ) : ℤ) := by exact_mod_cast h1
      have h3 : (m.toNat : ℤ) = m := Int.toNat_of_nonneg hm
      have h4 : (2:ℤ) ^ m.toNat ≤ 2 ^ k := pow_le_pow_right₀ (by norm_num) hk
      push_cast at h2; omega
    have e1 : rep w n = m := by rw [hr' n]; exact Int.emod_eq_of_lt hm (hlt n hn)
    have e2 : rep w (n + 1) = m := by rw [hr' (n + 1)]; exact Int.emod_eq_of_lt hm (hlt _ (by omega))
    have := rep_succ w n
    rw [e1, e2] at this
    have hp : (0:ℤ) < 2 ^ n := by positivity
    have : 2 ^ n * eps w n = 0 := by linarith
    rcases mul_eq_zero.1 this with h | h
    · omega
    · exact h

/-- **Negative integers.** `E_n → 1` iff `w` is the itinerary of a negative integer. -/
theorem neg_iff (w : ℕ → Bool) :
    (∀ᶠ n in Filter.atTop, eps w n = 1) ↔ ∃ m : ℤ, m < 0 ∧ realized w m := by
  constructor
  · intro h
    obtain ⟨N, hN⟩ := Filter.eventually_atTop.1 h
    have hc : ∀ j, rep w (N + j) = rep w N + 2 ^ (N + j) - 2 ^ N := by
      intro j; induction j with
      | zero => simp
      | succ j ih =>
        rw [← add_assoc, rep_succ, hN _ (by omega), ih, pow_succ]; ring
    have hm : rep w N - 2 ^ N < 0 := by have := rep_lt w N; omega
    refine ⟨rep w N - 2 ^ N, hm, (realized_iff_rep w _).2 fun k => ?_⟩
    have h1 : rep w (max k N) = (rep w N - 2 ^ N) + 2 ^ (max k N) := by
      have := hc (max k N - N)
      rw [show N + (max k N - N) = max k N by omega] at this
      linarith
    rw [rep_mod w (le_max_left k N), h1]
    obtain ⟨c, hcd⟩ : (2:ℤ) ^ k ∣ 2 ^ (max k N) := pow_dvd_pow 2 (le_max_left k N)
    rw [hcd]; simp
  · rintro ⟨m, hm, hr⟩
    have hr' := (realized_iff_rep w m).1 hr
    refine Filter.eventually_atTop.2 ⟨(-m).toNat, fun n hn => ?_⟩
    have hlt : ∀ k ≥ (-m).toNat, -m < 2 ^ k := by
      intro k hk
      have h1 := Nat.lt_two_pow_self (n := (-m).toNat)
      have h2 : ((-m).toNat : ℤ) < ((2 ^ (-m).toNat : ℕ) : ℤ) := by exact_mod_cast h1
      have h3 : ((-m).toNat : ℤ) = -m := Int.toNat_of_nonneg (by omega)
      have h4 : (2:ℤ) ^ (-m).toNat ≤ 2 ^ k := pow_le_pow_right₀ (by norm_num) hk
      push_cast at h2; omega
    have key : ∀ k ≥ (-m).toNat, rep w k = m + 2 ^ k := by
      intro k hk
      rw [hr' k]
      have hp : (0:ℤ) < 2 ^ k := by positivity
      have := hlt k hk
      rw [← Int.add_emod_right m (2 ^ k) |>.symm.symm] 
      exact Int.emod_eq_of_lt (by omega) (by omega)
    have e1 := key n hn
    have e2 := key (n + 1) (by omega)
    have := rep_succ w n
    rw [e1, e2, pow_succ] at this
    have hp : (0:ℤ) < 2 ^ n := by positivity
    have : 2 ^ n * eps w n = 2 ^ n := by linarith
    have := mul_left_cancel₀ hp.ne' (by linarith : 2 ^ n * eps w n = 2 ^ n * 1)
    exact this

/-- **Nonintegral 2-adic points.** `E_n` has no limit iff `w` is the itinerary of no integer. -/
theorem noninteger_iff (w : ℕ → Bool) :
    (¬ ∃ L : ℝ, Filter.Tendsto (E w) Filter.atTop (nhds L)) ↔ ¬ ∃ m : ℤ, realized w m := by
  rw [no_limit_iff]
  constructor
  · rintro ⟨h0, h1⟩ ⟨m, hm⟩
    rcases le_or_gt 0 m with hm0 | hm0
    · have := (nonneg_iff w).2 ⟨m, hm0, hm⟩
      obtain ⟨N, hN⟩ := Filter.eventually_atTop.1 this
      obtain ⟨n, hn, hn1⟩ := (Filter.frequently_atTop.1 h1) N
      rw [hN n hn] at hn1; omega
    · have := (neg_iff w).2 ⟨m, hm0, hm⟩
      obtain ⟨N, hN⟩ := Filter.eventually_atTop.1 this
      obtain ⟨n, hn, hn1⟩ := (Filter.frequently_atTop.1 h0) N
      rw [hN n hn] at hn1; omega
  · intro hno
    constructor
    · by_contra h
      rw [Filter.not_frequently] at h
      apply hno
      have h' : ∀ᶠ n in Filter.atTop, eps w n = 1 := by
        filter_upwards [h] with n hn
        rcases eps_cases w n with h0 | h1
        · exact absurd h0 hn
        · exact h1
      obtain ⟨m, _, hm⟩ := (neg_iff w).1 h'
      exact ⟨m, hm⟩
    · by_contra h
      rw [Filter.not_frequently] at h
      apply hno
      have h' : ∀ᶠ n in Filter.atTop, eps w n = 0 := by
        filter_upwards [h] with n hn
        rcases eps_cases w n with h0 | h1
        · exact h0
        · exact absurd h1 hn
      obtain ⟨m, _, hm⟩ := (nonneg_iff w).1 h'
      exact ⟨m, hm⟩

/-! ## Cut-rank: the fibre bound (arithmetic core of the hand proof) -/

lemma off_lt_int (r : ℤ) (k b : ℕ) (hlen : True) (hb : odd (itin k r) = b) :
    off (itin k r) < 2 ^ (k - b) * 3 ^ b := by
  have := off_lt (itin k r)
  rwa [itin_length, hb] at this

/-- **Fibre bound.** Among starts `r ∈ [0, 2^k)` with exactly `b` odd steps, at most `2^(k-b)` land on
the same endpoint `t = T^k r`: their offsets `D = 2^k t - 3^b r` are distinct (`off_injective`), lie in
`[0, 2^(k-b) 3^b)` (`off_lt`), and are all congruent to `2^k t` modulo `3^b`. -/
theorem fibre_bound (k b : ℕ) (t : ℤ) :
    (((Finset.Ico (0:ℤ) (2 ^ k)).filter (fun r => odd (itin k r) = b ∧ Tn k r = t)).card : ℤ)
      ≤ 2 ^ (k - b) := by
  set S := (Finset.Ico (0:ℤ) (2 ^ k)).filter (fun r => odd (itin k r) = b ∧ Tn k r = t) with hS
  set P : ℤ := 3 ^ b with hP
  have hPpos : 0 < P := by positivity
  set c : ℤ := (2 ^ k * t) % P with hc
  have hc0 : 0 ≤ c := Int.emod_nonneg _ hPpos.ne'
  have hc1 : c < P := Int.emod_lt_of_pos _ hPpos
  have hD : ∀ r ∈ S, off (itin k r) = 2 ^ k * t - P * r := by
    intro r hr
    rw [hS, Finset.mem_filter] at hr
    obtain ⟨_, hb, ht⟩ := hr
    have := affine_composition (itin k r) r (follows_itin k r)
    rw [itin_length, hb, ht] at this
    linarith
  have hdvd : ∀ r ∈ S, P ∣ off (itin k r) - c := by
    intro r hr
    rw [hD r hr, hc, Int.emod_def]
    exact ⟨2 ^ k * t / P - r, by ring⟩
  let f : ℤ → ℤ := fun r => (off (itin k r) - c) / P
  have hf : ∀ r ∈ S, off (itin k r) = c + P * f r := by
    intro r hr
    have := Int.mul_ediv_cancel' (hdvd r hr)
    simp only [f]; linarith
  have hlt : ∀ r ∈ S, off (itin k r) < 2 ^ (k - b) * P := by
    intro r hr
    rw [hS, Finset.mem_filter] at hr
    exact off_lt_int r k b trivial hr.2.1
  have hmaps : ∀ r ∈ S, f r ∈ Finset.Ico (0:ℤ) (2 ^ (k - b)) := by
    intro r hr
    have h1 := hf r hr; have h2 := hlt r hr; have h3 := off_nonneg (itin k r)
    rw [Finset.mem_Ico]; constructor
    · by_contra hneg
      have : f r ≤ -1 := by omega
      nlinarith
    · by_contra hge
      have : 2 ^ (k - b) ≤ f r := by omega
      nlinarith
  have hinj : Set.InjOn f (S : Set ℤ) := by
    intro r hr s hs hrs
    have hr' := hr; have hs' := hs
    simp only [Finset.mem_coe] at hr' hs'
    have hDeq : off (itin k r) = off (itin k s) := by
      rw [hf r hr', hf s hs', hrs]
    have hbr := (Finset.mem_filter.1 hr').2.1
    have hbs := (Finset.mem_filter.1 hs').2.1
    have hw : itin k r = itin k s :=
      off_injective _ _ (by rw [itin_length, itin_length]) (by rw [hbr, hbs]) hDeq
    have hd := (itin_eq_iff_dvd k r s).1 hw
    have hr0 := (Finset.mem_Ico.1 (Finset.mem_filter.1 hr').1)
    have hs0 := (Finset.mem_Ico.1 (Finset.mem_filter.1 hs').1)
    have : r - s = 0 := Int.eq_zero_of_abs_lt_dvd hd (by
      rw [abs_lt]; constructor <;> linarith [hr0.1, hr0.2, hs0.1, hs0.2])
    omega
  have h := Finset.card_le_card_of_injOn f hmaps hinj
  rw [Int.card_Ico, sub_zero] at h
  have hpos : (0:ℤ) ≤ 2 ^ (k - b) := by positivity
  have := Int.toNat_of_nonneg hpos
  omega

/-! ## Block total variation: word sums, counting, window bijection -/

/-- Sum of `f` over all words of length `n` (recursive, no `Finset`). -/
def wsum : ℕ → (List Bool → ℝ) → ℝ
  | 0, f => f []
  | n + 1, f => wsum n (fun w => f (false :: w)) + wsum n (fun w => f (true :: w))

/-- All words of length `n`. -/
def words : ℕ → Finset (List Bool)
  | 0 => {[]}
  | n + 1 => (words n).image (List.cons false) ∪ (words n).image (List.cons true)

lemma mem_words : ∀ (n : ℕ) (u : List Bool), u ∈ words n ↔ u.length = n
  | 0, u => by
    constructor
    · intro h; simp [words] at h; subst h; rfl
    · intro h; simp [words]; exact List.length_eq_zero_iff.1 h
  | n + 1, u => by
    constructor
    · intro h
      simp only [words, Finset.mem_union, Finset.mem_image] at h
      rcases h with ⟨w, hw, rfl⟩ | ⟨w, hw, rfl⟩ <;>
        simp [(mem_words n w).1 hw]
    · intro h
      cases u with
      | nil => simp at h
      | cons c w =>
        have hw : w.length = n := by simpa using h
        simp only [words, Finset.mem_union, Finset.mem_image]
        cases c
        · exact Or.inl ⟨w, (mem_words n w).2 hw, rfl⟩
        · exact Or.inr ⟨w, (mem_words n w).2 hw, rfl⟩

lemma wsum_eq_sum : ∀ (n : ℕ) (f : List Bool → ℝ), wsum n f = ∑ w ∈ words n, f w
  | 0, f => by simp [wsum, words]
  | n + 1, f => by
    have hd : Disjoint ((words n).image (List.cons false)) ((words n).image (List.cons true)) := by
      rw [Finset.disjoint_left]
      intro u h1 h2
      simp only [Finset.mem_image] at h1 h2
      obtain ⟨a, _, rfl⟩ := h1
      obtain ⟨b, _, hb⟩ := h2
      simp at hb
    simp only [words]
    rw [Finset.sum_union hd, Finset.sum_image (by intro a _ b _ h; simpa using h),
        Finset.sum_image (by intro a _ b _ h; simpa using h), wsum, wsum_eq_sum n, wsum_eq_sum n]

/-- Words of length `n` with fewer than `a` odd letters. -/
def lowcount (n a : ℕ) : ℝ := wsum n (fun w => if odd w < a then 1 else 0)

lemma lowcount_succ_zero (n : ℕ) : lowcount n 0 = 0 := by
  unfold lowcount
  have : ∀ w : List Bool, (if odd w < 0 then (1:ℝ) else 0) = 0 := fun w => by simp
  simp only [this]
  induction n with
  | zero => simp [wsum]
  | succ n ih => simp [wsum, ih]

lemma pascal_sum (n : ℕ) : ∀ a : ℕ,
    ∑ j ∈ Finset.range (a + 1), (Nat.choose (n + 1) j : ℝ) =
      ∑ j ∈ Finset.range (a + 1), (Nat.choose n j : ℝ) + ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ)
  | 0 => by simp
  | a + 1 => by
    rw [Finset.sum_range_succ _ (a + 1), pascal_sum n a, Finset.sum_range_succ _ (a + 1),
        Finset.sum_range_succ (fun j => (Nat.choose n j : ℝ)) a, Nat.choose_succ_succ]
    push_cast
    ring

theorem lowcount_eq (n a : ℕ) : lowcount n a = ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ) := by
  induction n generalizing a with
  | zero =>
    unfold lowcount
    cases a with
    | zero => simp [wsum, odd]
    | succ a => simp [wsum, odd, Finset.sum_range_succ', Nat.choose_zero_succ]
  | succ n ih =>
    cases a with
    | zero => simp [lowcount_succ_zero]
    | succ a =>
      have h1 : lowcount (n + 1) (a + 1) = lowcount n (a + 1) + lowcount n a := by
        unfold lowcount
        rw [wsum]
        congr 1
        · apply congrArg; funext w; simp [odd]
        · apply congrArg; funext w
          by_cases h : odd w < a
          · have h' : 1 + odd w < a + 1 := by omega
            simp [odd, h, h']
          · have h' : ¬ (1 + odd w < a + 1) := by omega
            simp [odd, h, h']
      rw [h1, ih, ih, pascal_sum]

lemma wsum_add : ∀ (n : ℕ) (f g : List Bool → ℝ), wsum n (fun w => f w + g w) = wsum n f + wsum n g
  | 0, f, g => by simp [wsum]
  | n + 1, f, g => by
    simp only [wsum]
    rw [wsum_add n, wsum_add n]; ring

lemma wsum_mul : ∀ (n : ℕ) (c : ℝ) (f : List Bool → ℝ), wsum n (fun w => c * f w) = c * wsum n f
  | 0, c, f => by simp [wsum]
  | n + 1, c, f => by
    simp only [wsum]
    rw [wsum_mul n, wsum_mul n]; ring

/-- The window bijection: on any `2^n` consecutive integers the itinerary of length `n` is a bijection
onto the words of length `n` (parity-prefix selection). -/
theorem window_sum (N : ℤ) (n : ℕ) (F : List Bool → ℝ) :
    ∑ x ∈ Finset.Ico N (N + 2 ^ n), F (itin n x) = ∑ w ∈ words n, F w := by
  refine Finset.sum_bij (fun x _ => itin n x) ?_ ?_ ?_ ?_
  · intro x _; exact (mem_words n _).2 (itin_length n x)
  · intro x hx y hy hxy
    have hd := (itin_eq_iff_dvd n x y).1 hxy
    have hx' := Finset.mem_Ico.1 hx
    have hy' := Finset.mem_Ico.1 hy
    have : x - y = 0 := Int.eq_zero_of_abs_lt_dvd hd (by
      rw [abs_lt]; constructor <;> linarith [hx'.1, hx'.2, hy'.1, hy'.2])
    omega
  · intro w hw
    obtain ⟨x0, _, _, hx0⟩ := itin_surj n w ((mem_words n w).1 hw)
    have hpos : (0:ℤ) < 2 ^ n := by positivity
    refine ⟨N + (x0 - N) % 2 ^ n, ?_, ?_⟩
    · have h1 := Int.emod_nonneg (x0 - N) hpos.ne'
      have h2 := Int.emod_lt_of_pos (x0 - N) hpos
      exact Finset.mem_Ico.2 ⟨by linarith, by linarith⟩
    · rw [← hx0, itin_eq_iff_dvd]
      refine ⟨-((x0 - N) / 2 ^ n), ?_⟩
      have := Int.emod_add_mul_ediv (x0 - N) (2 ^ n)
      linarith
  · intro x _; rfl

/-! ### The branch maps on `ZMod (3^a)` and the cast of the shortcut map -/

/-- One branch of the halving tower: `A y = h*y`, `B y = h*(3y+1)` with `2*h = 1`
(these are the maps `A`, `B` of `CollatzTower.lean`, with `h = half a`). -/
def stp {a : ℕ} (h : ZMod (3 ^ a)) (c : Bool) (y : ZMod (3 ^ a)) : ZMod (3 ^ a) :=
  if c then h * (3 * y + 1) else h * y

/-- Composition of branch maps along a word (first letter first). -/
def Phi {a : ℕ} (h : ZMod (3 ^ a)) : List Bool → ZMod (3 ^ a) → ZMod (3 ^ a)
  | [], y => y
  | c :: w, y => Phi h w (stp h c y)

lemma cast_T {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1) (x : ℤ) :
    ((T x : ℤ) : ZMod (3 ^ a)) = stp h (par x) (x : ZMod (3 ^ a)) := by
  by_cases hx : x % 2 = 0
  · have hp : par x = false := by unfold par; simp [hx]
    have e := congrArg (Int.cast : ℤ → ZMod (3 ^ a)) (T_even hx)
    push_cast at e
    rw [hp]; simp only [stp, if_false]
    calc ((T x : ℤ) : ZMod (3 ^ a)) = (h * 2) * (T x : ZMod (3 ^ a)) := by
          rw [mul_comm h 2, hh, one_mul]
      _ = h * (x : ZMod (3 ^ a)) := by rw [mul_assoc, e]
  · have hx1 : x % 2 = 1 := by omega
    have hp : par x = true := by unfold par; simp [hx1]
    have e := congrArg (Int.cast : ℤ → ZMod (3 ^ a)) (T_odd hx1)
    push_cast at e
    rw [hp]; simp only [stp, if_true]
    calc ((T x : ℤ) : ZMod (3 ^ a)) = (h * 2) * (T x : ZMod (3 ^ a)) := by
          rw [mul_comm h 2, hh, one_mul]
      _ = h * (3 * (x : ZMod (3 ^ a)) + 1) := by rw [mul_assoc, e]

theorem cast_Tn {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1) :
    ∀ (k : ℕ) (x : ℤ), ((Tn k x : ℤ) : ZMod (3 ^ a)) = Phi h (itin k x) (x : ZMod (3 ^ a))
  | 0, x => by simp [Tn, itin, Phi]
  | k + 1, x => by
    simp only [Tn, itin, Phi]
    rw [cast_Tn h hh k (T x), cast_T h hh x]

theorem Phi_sub {a : ℕ} (h : ZMod (3 ^ a)) :
    ∀ (w : List Bool) (y z : ZMod (3 ^ a)),
      Phi h w y - Phi h w z = h ^ w.length * 3 ^ (odd w) * (y - z)
  | [], y, z => by simp [Phi, odd]
  | c :: w, y, z => by
    simp only [Phi]
    rw [Phi_sub h w]
    cases c <;> simp [stp, odd, pow_succ] <;> ring

lemma three_pow_zero (a : ℕ) {m : ℕ} (hm : a ≤ m) : (3 : ZMod (3 ^ a)) ^ m = 0 := by
  have h0 : (((3 ^ a : ℕ)) : ZMod (3 ^ a)) = 0 := ZMod.natCast_self _
  push_cast at h0
  obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le hm
  rw [pow_add, h0, zero_mul]

theorem Phi_eq_of_odd_ge {a : ℕ} (h : ZMod (3 ^ a)) (w : List Bool) (hw : a ≤ odd w)
    (y z : ZMod (3 ^ a)) : Phi h w y = Phi h w z := by
  have := Phi_sub h w y z
  rw [three_pow_zero a hw] at this
  simp at this
  exact sub_eq_zero.1 this

/-- `n`-fold stationarity: a weight stationary for the fair mixture of `A` and `B` is stationary for the
average over all `2^n` words. -/
theorem stat_iter {a : ℕ} (h : ZMod (3 ^ a)) (π : ZMod (3 ^ a) → ℝ)
    (hπ : ∀ g : ZMod (3 ^ a) → ℝ, ∑ y, π y * ((g (stp h false y) + g (stp h true y)) / 2) = ∑ y, π y * g y) :
    ∀ (n : ℕ) (g : ZMod (3 ^ a) → ℝ),
      ∑ y, π y * g y = (1 / 2 ^ n) * wsum n (fun w => ∑ y, π y * g (Phi h w y))
  | 0, g => by simp [wsum, Phi]
  | n + 1, g => by
    have hH : ∀ w : List Bool,
        (∑ y, π y * g (Phi h (false :: w) y)) + (∑ y, π y * g (Phi h (true :: w) y))
          = 2 * ∑ y, π y * g (Phi h w y) := by
      intro w
      have := hπ (fun y => g (Phi h w y))
      simp only [Phi]
      rw [← this, Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro y _; ring
    have e1 : wsum (n + 1) (fun w => ∑ y, π y * g (Phi h w y))
        = 2 * wsum n (fun w => ∑ y, π y * g (Phi h w y)) := by
      simp only [wsum]
      rw [← wsum_add, ← wsum_mul]
      congr 1; funext w; exact hH w
    rw [e1, stat_iter h π hπ n g]
    field_simp
    ring

/-- **Block total variation, finite form.** For every `[0,1]`-valued test function `g` on `ZMod (3^a)`,
the average of `g` over the shortcut endpoints `T^n x`, `x` in any window of `2^n` consecutive integers,
differs from its average under any stationary weight `π` of the tower chain by at most
`2^{-n} ∑_{j<a} C(n,j)`. Taking `g` an indicator gives the total-variation bound. -/
theorem block_tv {a : ℕ} (h : ZMod (3 ^ a)) (hh : 2 * h = 1) (π : ZMod (3 ^ a) → ℝ)
    (hπ0 : ∀ y, 0 ≤ π y) (hπ1 : ∑ y, π y = 1)
    (hπ : ∀ g : ZMod (3 ^ a) → ℝ, ∑ y, π y * ((g (stp h false y) + g (stp h true y)) / 2) = ∑ y, π y * g y)
    (g : ZMod (3 ^ a) → ℝ) (hg0 : ∀ y, 0 ≤ g y) (hg1 : ∀ y, g y ≤ 1) (N : ℤ) (n : ℕ) :
    |(1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), g (((Tn n x : ℤ)) : ZMod (3 ^ a))
        - ∑ y, π y * g y|
      ≤ (1 / 2 ^ n) * ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ) := by
  set H : List Bool → ℝ := fun w => ∑ y, π y * g (Phi h w y) with hH
  have hπg : ∑ y, π y * g y = (1 / 2 ^ n) * ∑ x ∈ Finset.Ico N (N + 2 ^ n), H (itin n x) := by
    rw [stat_iter h π hπ n g, window_sum, wsum_eq_sum]
  have hcnt : ∑ x ∈ Finset.Ico N (N + 2 ^ n), (if odd (itin n x) < a then (1:ℝ) else 0)
      = ∑ j ∈ Finset.range a, (Nat.choose n j : ℝ) := by
    rw [window_sum N n (fun w => if odd w < a then (1:ℝ) else 0), ← wsum_eq_sum]
    exact lowcount_eq n a
  have hpt : ∀ x : ℤ, |g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x)|
      ≤ if odd (itin n x) < a then (1:ℝ) else 0 := by
    intro x
    have hE : g (((Tn n x : ℤ)) : ZMod (3 ^ a))
        = ∑ y, π y * g (Phi h (itin n x) (x : ZMod (3 ^ a))) := by
      rw [cast_Tn h hh, ← Finset.sum_mul, hπ1, one_mul]
    by_cases hb : odd (itin n x) < a
    · rw [if_pos hb, hE]
      have : ∑ y, π y * g (Phi h (itin n x) (x : ZMod (3 ^ a))) - H (itin n x)
          = ∑ y, π y * (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y)) := by
        simp only [hH, mul_sub, Finset.sum_sub_distrib]
      rw [this]
      calc |∑ y, π y * (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y))|
          ≤ ∑ y, |π y * (g (Phi h (itin n x) (x : ZMod (3 ^ a))) - g (Phi h (itin n x) y))| :=
            Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ y, π y * 1 := by
            apply Finset.sum_le_sum; intro y _
            rw [abs_mul, abs_of_nonneg (hπ0 y)]
            apply mul_le_mul_of_nonneg_left _ (hπ0 y)
            rw [abs_le]; constructor <;> linarith [hg0 (Phi h (itin n x) (x : ZMod (3 ^ a))),
              hg1 (Phi h (itin n x) (x : ZMod (3 ^ a))), hg0 (Phi h (itin n x) y), hg1 (Phi h (itin n x) y)]
        _ = 1 := by simp [hπ1]
    · rw [if_neg hb, hE]
      have : ∑ y, π y * g (Phi h (itin n x) (x : ZMod (3 ^ a))) - H (itin n x) = 0 := by
        simp only [hH, ← Finset.sum_sub_distrib]
        apply Finset.sum_eq_zero; intro y _
        rw [Phi_eq_of_odd_ge h (itin n x) (by omega) (x : ZMod (3 ^ a)) y]; ring
      rw [this]; simp
  rw [hπg, ← mul_sub, abs_mul, ← Finset.sum_sub_distrib]
  have h2n : (0:ℝ) < 1 / 2 ^ n := by positivity
  rw [abs_of_pos h2n]
  apply mul_le_mul_of_nonneg_left _ h2n.le
  rw [← hcnt]
  calc |∑ x ∈ Finset.Ico N (N + 2 ^ n), (g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x))|
      ≤ ∑ x ∈ Finset.Ico N (N + 2 ^ n), |g (((Tn n x : ℤ)) : ZMod (3 ^ a)) - H (itin n x)| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ _ := Finset.sum_le_sum (fun x _ => hpt x)
/-! ## Cut-rank: counting starts, fibre inequality, averaging -/

/-- Starts in `[0,2^k)` with exactly `b` odd steps. -/
noncomputable def starts (k b : ℕ) : Finset ℤ := (Finset.Ico (0:ℤ) (2 ^ k)).filter (fun r => odd (itin k r) = b)

/-- Their distinct endpoints. -/
noncomputable def endpts (k b : ℕ) : Finset ℤ := (starts k b).image (Tn k)

theorem card_starts (k b : ℕ) : (starts k b).card = Nat.choose k b := by
  have h1 : ((starts k b).card : ℝ)
      = ∑ x ∈ Finset.Ico (0:ℤ) (0 + 2 ^ k), (if odd (itin k x) = b then (1:ℝ) else 0) := by
    simp [starts, Finset.sum_boole]
  have h2 : ∑ x ∈ Finset.Ico (0:ℤ) (0 + 2 ^ k), (if odd (itin k x) = b then (1:ℝ) else 0)
      = lowcount k (b + 1) - lowcount k b := by
    rw [window_sum 0 k (fun w => if odd w = b then (1:ℝ) else 0), ← wsum_eq_sum]
    unfold lowcount
    have : (fun w : List Bool => (if odd w = b then (1:ℝ) else 0))
        = fun w => (if odd w < b + 1 then (1:ℝ) else 0) + (-1) * (if odd w < b then (1:ℝ) else 0) := by
      funext w
      by_cases h : odd w < b
      · have h' : odd w < b + 1 := by omega
        have h'' : odd w ≠ b := by omega
        simp [h, h', h'']
      · by_cases h' : odd w = b
        · have : odd w < b + 1 := by omega
          simp [h, h', this]
        · have : ¬ odd w < b + 1 := by omega
          simp [h, h', this]
    rw [this, wsum_add, wsum_mul]; ring
  have h3 : lowcount k (b + 1) - lowcount k b = (Nat.choose k b : ℝ) := by
    rw [lowcount_eq, lowcount_eq, Finset.sum_range_succ]; ring
  exact_mod_cast h1.trans (h2.trans h3)

theorem choose_le_fibre (k b : ℕ) :
    Nat.choose k b ≤ 2 ^ (k - b) * (endpts k b).card := by
  rw [← card_starts k b]
  apply Finset.card_le_mul_card_image
  intro t ht
  have hfb := fibre_bound k b t
  have : ((starts k b).filter (fun r => Tn k r = t)) =
      (Finset.Ico (0:ℤ) (2 ^ k)).filter (fun r => odd (itin k r) = b ∧ Tn k r = t) := by
    ext r; simp [starts, Finset.mem_filter, and_assoc]
  rw [this]
  exact_mod_cast hfb

theorem sum_choose_div (k : ℕ) :
    ∑ b ∈ Finset.range (k + 1), (Nat.choose k b : ℝ) / 2 ^ (k - b) = (3 / 2 : ℝ) ^ k := by
  have h := add_pow (1 : ℝ) (1 / 2) k
  have e : ((1 : ℝ) + 1 / 2) = 3 / 2 := by norm_num
  rw [e] at h
  rw [h]
  apply Finset.sum_congr rfl; intro b _
  simp [div_eq_mul_inv, inv_pow]; ring

/-- Averaging: some odd-step count `b` has at least `(3/2)^k/(k+1)` distinct endpoints. -/
theorem exists_many_endpoints (k : ℕ) :
    ∃ b ≤ k, (3 / 2 : ℝ) ^ k / (k + 1) ≤ (endpts k b).card := by
  by_contra hcon
  push_neg at hcon
  have hlt : ∀ b ∈ Finset.range (k + 1), (Nat.choose k b : ℝ) / 2 ^ (k - b) < (3 / 2 : ℝ) ^ k / (k + 1) := by
    intro b hb
    have hbk : b ≤ k := Nat.lt_succ_iff.1 (Finset.mem_range.1 hb)
    have h1 : (Nat.choose k b : ℝ) ≤ 2 ^ (k - b) * (endpts k b).card := by exact_mod_cast choose_le_fibre k b
    have hp : (0:ℝ) < 2 ^ (k - b) := by positivity
    calc (Nat.choose k b : ℝ) / 2 ^ (k - b) ≤ (endpts k b).card := by
          rw [div_le_iff₀ hp]; linarith
      _ < _ := hcon b hbk
  have hsum := Finset.sum_lt_sum_of_nonempty (Finset.nonempty_range_iff.2 (Nat.succ_ne_zero k)) hlt
  rw [sum_choose_div, Finset.sum_const, Finset.card_range, nsmul_eq_mul] at hsum
  have : ((k + 1 : ℕ) : ℝ) * ((3 / 2 : ℝ) ^ k / (k + 1)) = (3 / 2 : ℝ) ^ k := by
    push_cast; field_simp
  linarith


/-- Summed over all odd-step counts, the distinct endpoints number at least `(3/2)^k` (no pigeonhole loss). -/
theorem sum_endpts_ge (k : ℕ) :
    (3 / 2 : ℝ) ^ k ≤ ∑ b ∈ Finset.range (k + 1), ((endpts k b).card : ℝ) := by
  rw [← sum_choose_div]
  apply Finset.sum_le_sum
  intro b hb
  have h1 : (Nat.choose k b : ℝ) ≤ 2 ^ (k - b) * (endpts k b).card := by
    exact_mod_cast choose_le_fibre k b
  have hp : (0:ℝ) < 2 ^ (k - b) := by positivity
  rw [div_le_iff₀ hp]; linarith

/-! ## Cut-rank: the actual cut matrix and its rank lower bound -/

lemma itin_append : ∀ (k m : ℕ) (x : ℤ), itin (k + m) x = itin k x ++ itin m (Tn k x)
  | 0, m, x => by simp [itin, Tn]
  | k + 1, m, x => by
    have : k + 1 + m = (k + m) + 1 := by omega
    rw [this]
    simp only [itin, Tn]
    rw [itin_append k m (T x)]
    simp

lemma T_nonneg {x : ℤ} (hx : 0 ≤ x) : 0 ≤ T x := by
  unfold T; split_ifs <;> omega

lemma Tn_nonneg : ∀ (k : ℕ) (x : ℤ), 0 ≤ x → 0 ≤ Tn k x
  | 0, x, hx => hx
  | k + 1, x, hx => Tn_nonneg k (T x) (T_nonneg hx)

lemma T_growth {x : ℤ} (hx : 0 ≤ x) : 2 * (T x + 1) ≤ 3 * (x + 1) := by
  by_cases h : x % 2 = 0
  · have := T_even h; omega
  · have := T_odd (by omega : x % 2 = 1); omega

/-- Growth bound: `2^k (T^k x + 1) ≤ 3^k (x+1)`. -/
lemma Tn_growth : ∀ (k : ℕ) (x : ℤ), 0 ≤ x → 2 ^ k * (Tn k x + 1) ≤ 3 ^ k * (x + 1)
  | 0, x, _ => by simp [Tn]
  | k + 1, x, hx => by
    have ih := Tn_growth k (T x) (T_nonneg hx)
    have hg := T_growth hx
    simp only [Tn, pow_succ]
    have h3 : (0:ℤ) ≤ 3 ^ k := by positivity
    calc 2 ^ k * 2 * (Tn k (T x) + 1) = 2 * (2 ^ k * (Tn k (T x) + 1)) := by ring
      _ ≤ 2 * (3 ^ k * (T x + 1)) := by linarith
      _ = 3 ^ k * (2 * (T x + 1)) := by ring
      _ ≤ 3 ^ k * (3 * (x + 1)) := mul_le_mul_of_nonneg_left hg h3
      _ = 3 ^ k * 3 * (x + 1) := by ring

/-- Endpoints of canonical starts are below `3^k`. -/
lemma Tn_lt_three_pow (k : ℕ) {x : ℤ} (hx0 : 0 ≤ x) (hx : x < 2 ^ k) : Tn k x < 3 ^ k := by
  have h := Tn_growth k x hx0
  have hp : (0:ℤ) < 2 ^ k := by positivity
  have h3 : (0:ℤ) < 3 ^ k := by positivity
  by_contra hc
  push_neg at hc
  have : 2 ^ k * (3 ^ k + 1) ≤ 2 ^ k * (Tn k x + 1) := mul_le_mul_of_nonneg_left (by linarith) hp.le
  nlinarith

/-- The cut matrix: rows are (low `k` bits, first `k` parities), columns are (high `m` bits, last `m`
parities); the entry is `1` exactly when the proposed parities are the itinerary of the `(k+m)`-bit input. -/
noncomputable def cutMat (k m : ℕ) :
    Matrix (↥(Finset.Ico (0:ℤ) (2 ^ k)) × ↥(words k)) (↥(Finset.Ico (0:ℤ) (2 ^ m)) × ↥(words m)) ℝ :=
  fun i j => if itin (k + m) ((i.1 : ℤ) + 2 ^ k * (j.1 : ℤ)) = (i.2 : List Bool) ++ (j.2 : List Bool)
    then 1 else 0

/-- **Rank lower bound.** If `3^k ≤ 2^m`, the rank of the cut matrix is at least the number of distinct
endpoints `T^k r`, `0 ≤ r < 2^k`. -/
theorem cut_rank_ge (k m : ℕ) (hm : 3 ^ k ≤ 2 ^ m) :
    ((Finset.Ico (0:ℤ) (2 ^ k)).image (Tn k)).card ≤ (cutMat k m).rank := by
  set E := (Finset.Ico (0:ℤ) (2 ^ k)).image (Tn k) with hE
  have hrep : ∀ t : ↥E, ∃ r : ℤ, r ∈ Finset.Ico (0:ℤ) (2 ^ k) ∧ Tn k r = t.1 := fun t =>
    Finset.mem_image.1 t.2
  choose rep hrepmem hrepT using hrep
  let rowIdx : ↥E → (↥(Finset.Ico (0:ℤ) (2 ^ k)) × ↥(words k)) := fun t =>
    (⟨rep t, hrepmem t⟩, ⟨itin k (rep t), (mem_words k _).2 (itin_length k _)⟩)
  have hbd : ∀ t : ↥E, 0 ≤ t.1 ∧ t.1 < 2 ^ m := by
    intro t
    have hr := Finset.mem_Ico.1 (hrepmem t)
    rw [← hrepT t]
    refine ⟨Tn_nonneg k _ hr.1, lt_of_lt_of_le (Tn_lt_three_pow k hr.1 hr.2) ?_⟩
    exact_mod_cast hm
  let colIdx : ↥E → (↥(Finset.Ico (0:ℤ) (2 ^ m)) × ↥(words m)) := fun t =>
    (⟨0, Finset.mem_Ico.2 ⟨le_refl _, by positivity⟩⟩,
      ⟨itin m t.1, (mem_words m _).2 (itin_length m _)⟩)
  have key : ∀ t t0 : ↥E, cutMat k m (rowIdx t) (colIdx t0) = if t = t0 then 1 else 0 := by
    intro t t0
    simp only [cutMat, rowIdx, colIdx, mul_zero, add_zero]
    rw [itin_append, hrepT t]
    have hiff : (itin k (rep t) ++ itin m t.1 = itin k (rep t) ++ itin m t0.1) ↔ t = t0 := by
      rw [List.append_cancel_left_eq, itin_eq_iff_dvd]
      constructor
      · intro hd
        have b1 := hbd t; have b2 := hbd t0
        have : t.1 - t0.1 = 0 := Int.eq_zero_of_abs_lt_dvd hd (by
          rw [abs_lt]; constructor <;> linarith [b1.1, b1.2, b2.1, b2.2])
        exact Subtype.ext (by omega)
      · rintro rfl; simp
    by_cases h : t = t0
    · simp [hiff.2 h, h]
    · have : ¬ (itin k (rep t) ++ itin m t.1 = itin k (rep t) ++ itin m t0.1) := fun hh => h (hiff.1 hh)
      simp [this, h]
  let v : ↥E → (↥(Finset.Ico (0:ℤ) (2 ^ m)) × ↥(words m) → ℝ) := fun t => cutMat k m (rowIdx t)
  have li : LinearIndependent ℝ v := by
    rw [Fintype.linearIndependent_iff]
    intro g hg t0
    have := congrFun hg (colIdx t0)
    simp only [Pi.zero_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, v, key] at this
    simpa using this
  have hspan : Submodule.span ℝ (Set.range v) ≤ Submodule.span ℝ (Set.range (cutMat k m)) :=
    Submodule.span_mono (by rintro _ ⟨t, rfl⟩; exact ⟨rowIdx t, rfl⟩)
  calc E.card = Fintype.card ↥E := (Fintype.card_coe E).symm
    _ = Module.finrank ℝ (Submodule.span ℝ (Set.range v)) := (finrank_span_eq_card li).symm
    _ ≤ Module.finrank ℝ (Submodule.span ℝ (Set.range (cutMat k m))) := Submodule.finrank_mono hspan
    _ = (cutMat k m).rank := (Matrix.rank_eq_finrank_span_row _).symm

/-- **Cut-rank theorem.** For `2^m ≥ 3^k` the cut matrix has rank at least `(3/2)^k/(k+1)`. -/
theorem cut_rank_bound (k m : ℕ) (hm : 3 ^ k ≤ 2 ^ m) :
    (3 / 2 : ℝ) ^ k / (k + 1) ≤ (cutMat k m).rank := by
  obtain ⟨b, _, hb⟩ := exists_many_endpoints k
  have hsub : endpts k b ⊆ (Finset.Ico (0:ℤ) (2 ^ k)).image (Tn k) :=
    Finset.image_subset_image (Finset.filter_subset _ _)
  have h1 := Finset.card_le_card hsub
  have h2 := cut_rank_ge k m hm
  have : ((endpts k b).card : ℝ) ≤ (cutMat k m).rank := by exact_mod_cast h1.trans h2
  linarith
end ShortcutSelection

#print axioms ShortcutSelection.affine_composition
#print axioms ShortcutSelection.two_pow_dvd_sub_iff
#print axioms ShortcutSelection.off_bound
#print axioms ShortcutSelection.off_injective
#print axioms ShortcutSelection.card_words_le
#print axioms ShortcutSelection.itin_surj
#print axioms ShortcutSelection.Pk_unique
#print axioms ShortcutSelection.Pk_compat
#print axioms ShortcutSelection.realizable_iff_stabilizes
#print axioms ShortcutSelection.allodd_not_realized
#print axioms ShortcutSelection.rep_succ
#print axioms ShortcutSelection.E_succ
#print axioms ShortcutSelection.tendsto_zero_iff
#print axioms ShortcutSelection.tendsto_one_iff
#print axioms ShortcutSelection.no_limit_iff
#print axioms ShortcutSelection.realized_iff_rep
#print axioms ShortcutSelection.nonneg_iff
#print axioms ShortcutSelection.neg_iff
#print axioms ShortcutSelection.noninteger_iff
#print axioms ShortcutSelection.fibre_bound
#print axioms ShortcutSelection.block_tv
#print axioms ShortcutSelection.exists_many_endpoints
#print axioms ShortcutSelection.card_starts
#print axioms ShortcutSelection.cut_rank_ge
#print axioms ShortcutSelection.cut_rank_bound
#print axioms ShortcutSelection.sum_endpts_ge
#print axioms ShortcutSelection.stat_iter
#print axioms ShortcutSelection.window_sum
#print axioms ShortcutSelection.cast_Tn
#print axioms ShortcutSelection.Phi_eq_of_odd_ge
#print axioms ShortcutSelection.lowcount_eq
#print axioms ShortcutSelection.mem_words
#print axioms ShortcutSelection.wsum_eq_sum
