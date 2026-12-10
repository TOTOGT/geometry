# Schubert Phase II: exact literature correspondence (report only)

Status: read-only. No source modified, no commit, no push, no contact. PHAT 100M untouched. The Phase I register is treated as a preliminary inventory, not closure. Robin's six-vertex development has not been inspected.

## 1. Provenance: two baselines, neither supersedes the other

| Baseline | Role in reciprocal verification |
|---|---|
| `thinkthoughts/rlt` @ `ef4a99aa58a9c7a94dca1befa6a72db6a81031de` (Dan; evidence `research/lg-001/evidence/007g`) | Dan's publication and sealed research evidence: namespace `RltLg`, Lean 4.34.1 / Mathlib d13f23b, build and axiom audit PASS, acceptance PENDING. Records its own scope limits: the geometric identification of Theorem 1.1 is "not established by this research". |
| `TOTOGT/schubert-verification` @ `74c942e63247e06987d792012dfb4d828196ead9` (tag `preliminary-review-v9`) | Independent Lean formalization v9 (namespace `DM3LG`, Lean 4.32.0 / Mathlib v4.32.0). Carries the G1 hypothesis explicitly. |

The two corpora use different toolchain pins and different namespaces. Results from one are not evidence for the other. This document audits the G1 interface of the second; the first is relevant only for what it says it does not establish.

## 2. G1: exact Lean statements (v9, read from the frozen clone)

```lean
-- lean/LGCanonical.lean
def IsDescentWord (S0 : Finset (Fin m)) (L : List (Fin m)) : Prop :=
  wordAct L omegaC = signOfSet S0 ∧ (L.length : ℤ) = nu (signOfSet S0)

def AlgCharW : Prop :=
  ∀ (S0 : Finset (Fin m)) (j : ℕ), 1 ≤ j → ∀ L, IsDescentWord S0 L →
    aug (Dword L (eM ((j : ℤ) • omegaC))) = Nat.card (IndPath j S0)

def GeomIdW (H : Finset (Fin m) → ℕ → ℕ) : Prop :=
  ∀ (S0 : Finset (Fin m)) (j : ℕ), 1 ≤ j → ∀ L, IsDescentWord S0 L →
    (H S0 j : ℤ) = aug (Dword L (eM ((j : ℤ) • omegaC)))

-- lean/LGFinal.lean
theorem algCharW_proved {m : ℕ} : AlgCharW (m := m) := algCharW_of_weighted weightedIdConcrete

theorem theorem11a_geom_only {m : ℕ} (H : Finset (Fin m) → ℕ → ℕ) (hG : GeomIdW H)
    (S0 : Finset (Fin m)) {j : ℕ} (hj : 1 ≤ j) :
    H S0 j = Nat.card (MonoParityMap j (Dg S0)) :=
  theorem11a_canonical H algCharW_proved hG S0 hj
```

Formally defined in Lean: `aug` (augmentation `e^mu -> 1` on the integral group algebra of the weight lattice, LGDemazure.lean), `Dword L` (composition of type C Demazure operators, last letter acts first), `omegaC = (1,...,1)`, `signOfSet`, `IndPath`, `MonoParityMap`, `Dg`, and the proved identity `aug(Dword L e^{j omega}) = Nat.card (IndPath j S0)`.

External to Lean: everything that makes `H` mean something. `H` is a bound function variable. Nothing links it to a variety, a line bundle, a field, or a Hilbert function. The corpus's own table (CORRESPONDENCE.md) says the intended reading is `H_kappa(j) = dim H^0(X_kappa, L^j)`; that sentence lives in prose, not in Lean. Also external: the dictionary from `S0` and descent words to Schubert varieties, and the convention `signOfSet` (the Lean comment says it is not proved to match the manuscript labelling).

**Does G1 assume the conclusion?** Read from the proofs (not compiled in this audit): since `algCharW_proved` and `card_ind_eq` are proved, for any `H` the hypothesis `GeomIdW H` is equivalent to "for all `S0`, `j >= 1`: `H S0 j = Nat.card (MonoParityMap j (Dg S0))`". Direction (=>) is `theorem11a_geom_only`. Direction (<=) follows by rewriting with `card_ind_eq` and `algCharW_proved`. So, as a statement about an arbitrary `H`, the hypothesis and the conclusion carry the same information. What Lean has verified is that the combinatorial count equals the augmentation of the Demazure character, for the specified weight and words. The theorem that the geometric Hilbert function is that number is not in Lean in any form. Therefore `theorem11a_geom_only` must never be cited as "Theorem 1.1(a) verified": it is Theorem 1.1(a) conditional on a hypothesis that is equivalent to its conclusion for the function `H` of interest.

## 3. Independent numerical test of G1 (evidence, not proof)

`g1_numeric.py` (delivered) does not read or import the Lean corpus. For `Sp_2m`, it builds the Lagrangian Grassmannian in the Plucker embedding in `P(wedge^m V)`, takes random points of each B-orbit `B e^w` (products of root-subgroup exponentials, mod a prime p about 2^31, char far above the degrees), and computes the rank of all degree-j monomials in the Plucker coordinates on those points. That rank is the degree-j Hilbert function of the Schubert variety `X_w` in the Plucker embedding. It compares it with `aug(D_w e^{j omega_m})` computed by a separate implementation of the type C Demazure operators.

Result: all 36 distinct cases agree (m=2, j=1..3, 4 cosets; m=3, j=1..3, 8 cosets). No sample was saturated, so the ranks are the true dimensions with high probability. Examples: top Schubert variety of LG(3,6): 14, 84, 330; of LG(2,4) (quadric threefold): 5, 14, 30. Files: `g1_numeric_results.json` (m=3 j<=3, 32 rows) and `g1_numeric_results_m2j3_m3j2.json` (28 rows); overlap is the m=3 j<=2 rows.

Limits: small m and j only; characteristic p, not 0; it checks the formula and the geometric reading together, but is not a comparison against the Lean implementation, and not a proof for general m, j. It is evidence that G1 is true as intended and that the intended Hilbert function is the Plucker-embedding Hilbert function, which is exactly what a bridge theorem must establish.

## 4. Sources actually read, and how far

| Source | Read | Used for |
|---|---|---|
| Kumar, Borel-Weil-Bott theorem and geometry of Schubert varieties (lecture notes, 24 pp) | in full (extracted text; a star operator in Thm 33 seems lost, check printed p.21) | Thm 33 and proof (H^0(X_w,L(lambda))^* = V_w(lambda); ch = D_w(e^lambda)), pp.21-22; Cor 31 (vanishing, lambda dominant), p.19; Cor 25 (surjective restriction), p.18; Cor 35 (D_w depends on w only), p.23. Complex semisimple simply connected G. |
| Ghorpade-Raghavan, arXiv math/0409338 | Sections 1-3 and start of 4 verbatim (about 40k of 86k characters); Sections 4-6 and bibliography NOT read verbatim | Setting, Thm 3.7 (as attributed), Prop 3.9; arbitrary characteristic fixed in Sec 2 |
| Buciumas-Scrimshaw, arXiv 2101.08907 | abstract, Sec 1-2, start of Sec 3 verbatim (about 40k of 100k); Thm 3.10, 4.3, 4.5, 5.5 via summary only | Definition of Demazure characters (algebraic, via isobaric operators), Thm 2.1, Cor 2.2 |
| Lascoux, arXiv math/0610719 | full text | type A only |
| Brubaker-Schultz, arXiv 1402.2339 | first ~40k of ~108k verbatim | Weyl character formula deformations, types B/C/D |
| Zhong, arXiv 2102.00660 | first ~40k of ~93k verbatim | type C Demazure-Lusztig operators; attributes Demazure characters to Buciumas-Scrimshaw |
| Brion, Lectures on the geometry of flag varieties, arXiv math/0410240 | first ~40k of ~120k verbatim; Thm 2.3.1 only via summary | NOT promoted |
| Lakshmibai-Magyar, arXiv alg-geom/9703020 | abstract only | GL(n) Bott-Samelson; not applicable |
| De Concini, Adv. Math. 34 (1979); Lakshmibai-Musili-Seshadri, Proc. Indian Acad. Sci. A 88 (1979); Demazure 1974; Kempf 1976; Mehta-Ramanathan 1985; Ramanathan 1985; Brion-Kumar 2005; Littelmann 1994/1995/1998; Kashiwara 1993 | NOT accessed | Citations below that rest on them are secondary attribution and are labelled so |

## 5. Literature correspondence matrix

Labels: FV formally verified; LMV literature match verified; LMP literature match partial; UNR unresolved; ELIM potentially eliminable.

| Item | Published statement (source, where read) | Lean G1 (what must match) | Mismatch or open point | Label |
|---|---|---|---|---|
| Sections as dual Demazure module | Kumar Thm 33 proof: `H^0(X_w, L(lambda))^*` is the Demazure module `V_w(lambda)`; `ch V_w(lambda) = D_w(e^lambda)`; complex simply connected semisimple G, dominant lambda | `H S0 j = aug(Dword L e^{j omega})`; `aug` of the Demazure character is `dim V_w` | (a) dual vs not: dimension unaffected; (b) star operator and sign convention in Thm 33 to check on printed p.21; (c) Kumar's `X_w` lives in G/B | LMP |
| G/B vs G/P | not stated in the read text | `S0` indexes minimal coset representatives in `W/W_P`; weight `j omega_m` trivial on P | needs: `pi_* O_{X_w^{G/B}} = O_{X_{wP}}` so `H^0` agree for lambda trivial on `P`-Levi part; source not read | UNR |
| Vanishing | Kumar Cor 31 (H^i(X_w,L(lambda))=0, i>0) | not used by Lean | needed only to pass from Euler characteristic/character to dimension of sections; in Lean the identity is `dim`, not `chi` | LMP |
| Hilbert function definition | Corpus prose: `H_kappa(j) = dim H^0(X_kappa, L^j)`; GR Sec 3: degree-r forms of the homogeneous coordinate ring in the Plucker embedding | `H` is abstract | equality of the two requires projective normality of `X_w` in the Plucker embedding for `L(j omega_m)`; Kumar Cor 25 (surjectivity of restriction) gives it for the embedding by `L(omega)` if G/P is embedded by the full `V(omega_m)`; but the Plucker embedding of LG is into `P(wedge^m V)`, the sub-embedding by `V(omega_m)` must be identified; not read in a source | UNR (numerically consistent) |
| Standard monomial basis | GR Thm 3.7, attributed to De Concini and Lakshmibai-Musili-Seshadri: w-dominated standard monomials of degree r form a basis of degree-r forms of the coordinate ring of `X(w)` in the Plucker embedding of `M_d(V)` | Not in Lean. Would give `H S0 j` = number of w-dominated standard monomials of degree j | secondary attribution: De Concini [6, Thm 2.4, Lemma 3.5] not accessed; indexing `I(d)`, `X(w)`, Borel convention (footnote: De Concini uses the lower triangular Borel, reversing domination); GR notes (Example 3.5, footnote 4) that `p_theta = p_theta#` relations do not span all linear relations and that a claim in their reference [22] is incorrect | LMP |
| Standard monomials to Lean count | not found | needs bijection between w-dominated standard monomials of degree j and `MonoParityMap j (Dg S0)` (or `IndPath j S0`) | combinatorial; not established here | UNR |
| Characteristic | Kumar: complex. GR Sec 2: arbitrary characteristic, but Thm 3.7 does not restate it. Lean: none | the Lean count is an integer; no field | Statement over C is what the sources support; char p needs Frobenius splitting (Mehta-Ramanathan, Ramanathan: not read) | LMP |
| Type C Demazure characters via lattice models | Buciumas-Scrimshaw Sec 2: Demazure characters defined as `pi_w z^lambda` (isobaric operators); partition functions equal them (Thm 3.10, 4.3 by summary only) | RHS of G1 | purely algebraic; no geometric identification in the text read, so it cannot discharge G1; at most gives an independent proof of `AlgCharW` for general lambda | LMP for the algebra; does not bear on G1 |
| Lascoux | type A Schubert polynomials only | n/a | no type C | UNR |
| Brubaker-Schultz | Weyl character deformations, B/C/D | n/a | deformed functions are not Demazure characters in the read text | UNR |
| Zhong | type C Demazure-Lusztig operators | n/a | operators, not characters | UNR |
| Word independence | Kumar Cor 35 (geometric proof) | Lean proved it for reduced words of minimal coset representatives (`weighted_reduced_words_agree`) | none needed beyond Lean for the weights used | FV (Lean side) |
| Weighted/LS identity | not required | `weightedIdConcrete`, `algCharW_proved` | none | FV |

Conclusion for item 4 of the brief: among the sources read, no published statement discharges G1 directly. Kumar Thm 33 with Cor 25 and Cor 31 gets most of the way for complex G; it needs bridging results B2 (G/B to G/P), B1 (Hilbert function versus sections and embedding), B3 (indexing), plus a check of the Thm 33 statement against the printed page. The standard monomial route (GR Thm 3.7 via De Concini and LMS) gives the Hilbert function directly as a count in the Plucker embedding, but depends on two sources not accessed and a bijection B5 that is not established.

## 6. Does the combinatorial route establish the geometric identity?

Re-stated with the Phase II reading. Six-vertex and lattice-model results (Lascoux, Brubaker-Schultz, Zhong, Buciumas-Scrimshaw) produce character-side identities: partition function = Weyl or Demazure character, defined via isobaric operators. None in the portions read relates these characters to cohomology of line bundles on Schubert varieties. So they replace the right-hand side of G1 (already formal) with another expression; they cannot discharge G1. A route that does touch the geometry is standard monomial theory, because its theorem is a statement about the coordinate ring of `X_w`. That would reduce G1 to: (i) cited SMT basis theorem, (ii) bijection B5, which is combinatorial and in Robin's domain.

## 7. Minimal geometric bridge specification

Single external statement, abbreviated GB, over `k = C`, `G = Sp_2m`, `P` the maximal parabolic of `omega_m`, `L` the ample generator of `Pic(G/P)`:

For every coset `wW_P` with minimal representative `w` and every `j >= 1`: the degree-j piece of the homogeneous coordinate ring of `X_w` in the Plucker embedding of `LG(m,2m)` in `P(wedge^m V)` has dimension `aug(D_w e^{j omega_m})`, where `D_w` is the Demazure operator of any reduced word of `w` and `aug` is the sum of coefficients.

GB is assembled from: Kumar Thm 33 and Cor 25, 31 (read), plus B1, B2, B3. Alternative assembly via standard monomials: De Concini and LMS (not accessed) plus B5. GB is exactly what the manuscript needs and what Lean does not state.

Bridging results needed, each independent of Lean:

- B1 Hilbert function of the Plucker-embedded `X_w` equals `h^0(X_w, L^j)`.
- B2 `H^0(X_w^{G/B}, L(j omega_m)) = H^0(X_{wP}^{G/P}, L(j omega_m))`.
- B3 index dictionary: `S0` and `signOfSet` to minimal coset representative; weight `omega_m = (1,...,1)` in the epsilon basis; Borel and sign conventions.
- B4 field: complex (or characteristic 0); other fields out of scope unless Frobenius splitting is cited.
- B5 (SMT route only) standard monomials to `MonoParityMap` bijection.

## 8. Two closure pathways

### Path A: literature-backed mathematical verification (NOT unconditional Lean verification)

Dependency graph:

```
Theorem 1.1(a) [manuscript]
  = theorem11a_geom_only [Lean, FV given GB]
      <- algCharW_proved [Lean, FV]
      <- GB [external, cited]
            <- Kumar Thm 33, Cor 25, Cor 31 (+ book-level source Brion-Kumar, Demazure, Kempf) [read: lecture notes only]
            <- B1, B2, B3 [to be checked in primary sources]
            or <- De Concini, LMS (SMT) + B5
```

Acceptance criteria: (1) each of GB, B1, B2, B3, B4 is tied to an exact theorem, edition and page that the reviewer has read in the primary source (book or paper, not notes); (2) the Lean hypothesis is replaced by the explicit interface in Section 9 with the citation and inspection status in each field docstring; (3) the statement of Theorem 1.1(a) in all outputs reads "conditional on GB", never "verified"; (4) the index dictionary and `signOfSet` convention are checked by an independent reader against the manuscript; (5) numerical evidence (Section 3) extended and repeated with the Lean-computed side for m <= 4.

Estimated effort (my estimate, low confidence): reading and verifying primary sources and writing the bridge text, 30 to 80 hours of specialist time; extending the numeric test, 5 to 15 hours; the interface and docs, 10 to 20 hours. With the SMT route add the combinatorial bijection B5 formalized in Lean, plausibly 100 to 300 hours, because the standard monomial combinatorics has to be matched with `MonoParityMap`.

Remaining uncertainties: whether Kumar Thm 33 as printed has the star convention that matches ours; whether De Concini's standard monomial basis for the symplectic case, with its caveats (GR Example 3.5 and footnote 4), is stated for the Plucker embedding in the form needed; characteristic.

### Path B: fully formalized Lean verification without G1 as hypothesis

Dependency graph:

```
Theorem 1.1(a) -> define X_w, L, H^0 in Lean
   <- Schubert varieties of Sp_2m/P [not in Mathlib]
   <- line bundle L(omega_m), global sections, coordinate ring in Plucker embedding [partly in Mathlib: projective schemes, Proj; no flag varieties]
   <- Demazure module identification and vanishing (Kumar Thm 33, Cor 31) or SMT basis theorem (De Concini)
   <- Frobenius splitting or Kawamata-Viehweg (vanishing) [not in Mathlib]
   <- algCharW_proved [done]
```

Acceptance: a Lean theorem with no hypothesis named G1 whose statement defines the Hilbert function through Mathlib's algebraic geometry for an explicit variety, and `#print axioms` standard only.

Estimated effort: not a project the current infrastructure can bound. My estimate is thousands of hours of specialist Lean work and a research-level dependency on Mathlib growth; the figure is unreliable. I did not produce a 200 to 400 hour estimate in Phase I; if that number circulates, its source is not this audit.

Remaining uncertainties: Mathlib's current coverage of the needed algebraic geometry (not re-surveyed in Phase II), and whether a restricted route (only the coordinate-ring statement, via explicit equations for small m) is acceptable as partial closure. For fixed small m, an explicit finite check by computer algebra is possible, but it is evidence per m, not the theorem.

## 9. Revised `LiteratureDependencies` interface (proposal, not compiled)

Goal: the geometric meaning of `H` is carried by a named predicate rather than by a free variable, and every external assumption is one field with citation metadata.

```lean
namespace DM3LG

structure DepMeta where
  citation : String        -- exact theorem, edition, page as read
  inspected : Bool         -- true only if the primary text was read by a human reviewer
  label : String           -- FV | LMV | LMP | UNR | ELIM

/-- Parameter, not axiom: names "H is the Hilbert function of the Schubert variety X_{S0}
    in the Plucker embedding of LG(m,2m) over C".  No Lean content; the predicate is the audit handle. -/
structure GeometricBridge (m : ℕ) (IsSchubertHilbert : (Finset (Fin m) → ℕ → ℕ) → Prop) where
  gb : ∀ H, IsSchubertHilbert H → GeomIdW H
  gb_meta : DepMeta                    -- Kumar Thm 33, Cor 25, Cor 31 (lecture notes) / Brion-Kumar (unread)
  b1_hilbert_vs_sections : DepMeta     -- projective normality, Plucker vs L(omega_m)
  b2_gb_to_gp : DepMeta
  b3_index_dictionary : DepMeta        -- S0, signOfSet, omegaC, Borel convention
  b4_field : DepMeta                   -- k = C

structure ClassicalFacts (m : ℕ) where
  positiveRootsC : DepMeta
  ellIsCoxeterLength : DepMeta
  bruhatCoverEncoding : DepMeta
  labellingConvention : DepMeta

theorem theorem11a_under_dependencies {m : ℕ}
    {IsSchubertHilbert : (Finset (Fin m) → ℕ → ℕ) → Prop}
    (B : GeometricBridge m IsSchubertHilbert)
    (H : Finset (Fin m) → ℕ → ℕ) (hH : IsSchubertHilbert H)
    (S0 : Finset (Fin m)) {j : ℕ} (hj : 1 ≤ j) :
    H S0 j = Nat.card (MonoParityMap j (Dg S0)) :=
  theorem11a_geom_only H (B.gb H hH) S0 hj
end DM3LG
```

Alternatives for the SMT route: add a field `smt : ∀ H, IsSchubertHilbert H → ∀ S0 j, H S0 j = Nat.card (StandardMonomials S0 j)` and a Lean bijection `StandardMonomials S0 j ≃ MonoParityMap j (Dg S0)`, leaving only the cited basis theorem external. Names, types, and `Nat.card` finiteness side conditions must be compiled against the frozen corpus in a separate working copy before use; this audit did not.

## 10. Concise technical note for Robin and Dan (draft; not sent)

1. No literal `sorry`, `admit` or custom axiom in either corpus. The v9 formalization still has one outstanding mathematical hypothesis for Theorem 1.1(a): `GeomIdW` (G1).
2. Formally verified: `aug(D_w e^{j omega_m}) = Nat.card (IndPath j S0)` (`algCharW_proved`) for all descent words and j >= 1.
3. In Lean, `H` is a free function. Given item 2, `GeomIdW H` is equivalent to the conclusion for `H`. The geometric reading of `H` is external. Please treat "conditional on G1" as the correct status.
4. Independent numerical evidence (m=2, m=3, j<=3, 36 cases): the Plucker-embedded Hilbert functions of all Lagrangian Schubert varieties equal `aug(D_w e^{j omega_m})`. Script attached; it does not use the Lean corpus.
5. Literature: Kumar's lecture notes (Thm 33, Cor 25, Cor 31) give the Demazure-module and vanishing route over C; Ghorpade-Raghavan Thm 3.7 (attributing De Concini and LMS) gives a standard monomial basis for the Plucker coordinate ring of `X(w)`. Neither has been verified against primary sources by us; De Concini and LMS were not accessed. Six-vertex and lattice-model papers (Lascoux, Brubaker-Schultz, Zhong, Buciumas-Scrimshaw) are character-side only in the portions read.
6. Questions for Robin: does the six-vertex development reach type C Demazure characters for `lambda = j omega_m`? Can it supply the bijection between standard monomials and `MonoParityMap` (B5)? Which commit holds it?
7. Proposed next step: do not start a large formalization. First settle GB with primary-source reading by a specialist (B1 to B4), then decide between Path A (conditional, explicit interface) and an SMT-based reduction with a Lean bijection.

## 11. Not done, not claimed

Manuscript PDF not re-read in Phase II. No Lean compilation of the equivalence claim in Section 2 or of the interface in Section 9. No comparison of Lean's computed `aug` values against the Python side. Primary sources listed as not accessed in Section 4 remain unread. Theorem numbers appear only where the sources read print them; page numbers are those of the Kumar notes as extracted. Robin's work not inspected. No statement here establishes unconditional Theorem 1.1(a).
