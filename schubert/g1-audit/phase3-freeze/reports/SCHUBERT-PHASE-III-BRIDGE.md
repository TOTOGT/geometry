# Schubert Phase III: minimal geometric bridge (report only)

Status: no frozen repository modified (`git status` clean in both clones, `SHA256SUMS` of v9 verified before and after), no commit, no push, no contact. All Lean work was done on a byte-identical copy in a disposable directory. PHAT 100M kept independent (see Section 7 for the one disclosure).

## A. The central audit finding, machine-checked

Disposable environment: Lean 4.32.0 (commit 8c9756b2), Mathlib rev `81a5d257c8e410db227a6665ed08f64fea08e997` (v4.32.0, from the leanprover-community cache), the 52 v9 modules in the order of the frozen `build.sh` (each source `cmp`-identical to the frozen clone; `IdealRows.lean` from `third-party-unchanged/`), then one new file. All 54 compile steps returned rc=0; there are warnings (unused simp arguments) in the frozen modules, none in the new file (empty transcript). Files: `phase3/lean/`.

Exact statement compiled (`LGEquivG1.lean`, sha256 `f05a8f6c...f5f`):

```lean
theorem geomIdW_iff_count (H : Finset (Fin m) → ℕ → ℕ) :
    GeomIdW H ↔ ∀ (S0 : Finset (Fin m)) (j : ℕ), 1 ≤ j →
      H S0 j = Nat.card (MonoParityMap j (Dg S0)) := by
  constructor
  · intro hG S0 j hj
    exact theorem11a_geom_only H hG S0 hj
  · intro h S0 j hj L hL
    have h1 : H S0 j = Nat.card (IndPath j S0) := by
      rw [h S0 j hj, card_ind_eq hj]
    rw [algCharW_proved S0 j hj L hL]
    exact_mod_cast h1

theorem geomIdW_unique {H H'} (h : GeomIdW H) (h' : GeomIdW H') :
    ∀ S0 j, 1 ≤ j → H S0 j = H' S0 j
```

Axiom report (compiler output, `LGEquivAxioms.txt`): both theorems depend on `[propext, Classical.choice, Quot.sound]` only. Dependency closure inside the project (the tool of the frozen `LGTargets.lean`): `geomIdW_iff_count`: 1105 constants (961 theorems, 134 definitions); `geomIdW_unique`: 1106. For comparison `theorem11a_geom_only` has 1104. The closure lists every module of the 52-module chain through `LGFinal`/`LGNonVacuity`; no `sorry`, no extra axiom. Inputs used: `theorem11a_geom_only` (forward), `card_ind_eq` and `algCharW_proved` (backward).

Consequence, now compiled and not only read: for every `H`, `GeomIdW H` says exactly that `H S0 j` equals the Lagrangian-Schubert count for all `S0` and `j >= 1`, and it determines `H` uniquely on `j >= 1`. G1 is therefore, as a Lean hypothesis, a restatement of the conclusion for the function of interest. All geometric content is in the external claim that the true Hilbert function is that function. The verified content of v9 is the identity of the Demazure-operator dimension with the count, not any statement about varieties.

## B. Numerical evidence reconciled and audited

### B1. The 32 versus 36 discrepancy

The two earlier result files overlap, and the "32" counted duplicates. `g1_numeric_results.json` has 32 rows but only 24 distinct (m=3, all j<=3): the m=3, j=3 block (8 rows) was executed twice in that run. `g1_numeric_results_m2j3_m3j2.json` has 28 distinct rows (m=2, j<=3: 12; m=3, j<=2: 16). The union of distinct cases is 12 (m=2) + 24 (m=3) = 36. The interim "32" was a row count, the final "36" the distinct case count. Neither was a statistics error: every row in both files matched.

### B2. Extended run and complete case table

`g1_numeric_v2.py` was run for the 8 primes 7, 13, 101, 1009, 65537, 998244353, 1000000007, 2147483629 and seeds 1, 2, 3 (m=2 j<=3, m=3 j<=3, 36 cases per run, 24 runs), plus m=4, j<=2 (32 new cases) at p=65537 and p=1000000007 (seed 11). Totals: 68 distinct cases, 928 case evaluations, 0 mismatches, 0 saturated samples. Full table: `phase3/numeric/case-table.md` (68 rows: m, coset sign vector, length, geometric orbit dimension, j, `aug(D_w e^{j omega})`, the set of ranks observed over runs, run count). Per-run JSON: `g1v2_p*_s*.json`.

New independent checks added in v2: (i) the geometric dimension of each Schubert variety, computed as the rank of the tangent map `n^+ -> wedge^m V` at the T-fixed point, equals the Demazure word length in all 68 cases; (ii) sampled group elements satisfy `g^T J g = J` (checked on the first points of each case, all pass).

### B3. Audit of `g1_numeric.py`

- Parametrization. Basis `f_1..f_{2m}` with weights `eps_1..eps_m, -eps_m..-eps_1`, antidiagonal signed form `J`. `B` = upper triangular, so `span(f_1..f_m)` is the B-fixed point of weight `omega`. T-fixed point for sign vector `mu`: span of `f_i` if `mu_i = +1`, else `f_{2m+1-i}`. The Schubert variety is the closure of `B e^w`; `B e^w = U e^w` because T fixes the point. Verified by (i) and (ii) above; the Lie algebra `n^+` is obtained by solving `X^T J + J X = 0` on strictly upper entries (dimension m^2, as for C_m).
- Orbit coverage. Points are `exp(sum t_k X_k) e^w` with independent uniform `t_k in F_p`. `exp` is a bijection `n^+ -> U` in characteristic `p > 2m`, so these are uniform points of the open cell `U e^w`, a Zariski-dense subset of `X_w`. Boundary Schubert cells are never sampled; this is intended, since the rank on a dense subset equals the degree-j piece of the coordinate ring of the closure.
- Plucker convention. Coordinates are all `m x m` minors of the `2m x m` matrix whose columns are the basis of the subspace; the ambient projective space is `P(wedge^m V)` of dimension `C(2m,m)-1`. The Hilbert function of the image is the same as in the sub-embedding by `V(omega_m)` because the latter is a linear subspace of the former.
- Characteristic. Primes from 7 to 2^31 all agree, including p=7 and p=13 where the sample sizes are comparable to the field. No characteristic effect was observed. p=7 is excluded for m=4 (needs `p > 2m`).
- Rank and sampling. Rank is computed exactly mod p by Gaussian elimination. Sample size is `exp + 60` points (capped by the monomial count plus 60). In all 928 evaluations the rank is strictly below the sample size. Interpretation: rank is always a lower bound for `h_{X_w}(j)` over `F_p` (evaluations at points of `X_w` that are linearly independent show the corresponding polynomials are independent modulo the ideal). If `h` were larger than `exp`, the 60 extra generic points would, except with probability about `(degree/p)^60` by Schwartz-Zippel, have increased the rank beyond `exp`. That is an upper-bound heuristic, not a certificate.
- Independence of the two sides. The Demazure side uses a coset BFS and the string formula for `D_i`, which was compared by reading to the Lean `Dm` definition (`range (c+1)` sum for `c >= 0`, negative string for `c <= -2`, zero for `c = -1`) and to `alphaC`/`cC` (long root `2 eps_m`, coroot functional): the formulas are identical. The two sides share only the coset label `mu`; the geometric side does not use word lengths except in check (i). They share the same type C weight convention, so this is not independence from conventions.
- Certified versus sampled. Not a certified Hilbert-function computation. A certified computation would compute a Groebner basis of the saturated ideal of `X_w` for each case, or give a spanning set together with an independent independence proof; the lower bound here is mathematically rigorous (modulo unverified arithmetic), the upper bound is probabilistic. It is evidence that G1 holds for `m <= 4` and the `j` tested (and that the Plucker-embedding Hilbert function is what G1 means), not a proof.

## C. Can standard monomial theory supply a basis already counted by the formalized machinery?

What exists in Lean: `weightedIdConcrete` identifies `Dword L (e^{j omega})` with a weighted generating function of a specific family; `algCharW_proved` gives `aug(Dword) = Nat.card (IndPath j S0)`; `card_ind_eq` gives `Nat.card IndPath = Nat.card MonoParityMap`.

Three candidate external bases, and whether a new bijection with `MonoParityMap` is needed:

1. SMT indexed by Lakshmibai-Seshadri paths (Littelmann). If a published theorem states: a basis of `H^0(X_w, L_lambda)` is indexed by LS paths of shape `lambda` with initial direction at most `w`, then `dim H^0 = #LS(lambda, <= w)`. Lean's `IndPath j S0` is, per the corpus, an independent definition of exactly that set, so no new bijection and no Demazure operators are needed: the chain is `H = #IndPath` (external) then `card_ind_eq`. The only Lean-side work is a definition comparison between Littelmann's LS paths and `IndPath` (and the index dictionary). Evidence in hand: the introduction of Littelmann's Cambridge paper (verbatim) says the basis of `H^0(G/B, L_lambda)` is indexed by LS paths, is compatible with restriction to Schubert varieties, and has the standard monomial property, and that the work is over an algebraically closed field with characteristic-free proofs; the statements that give the Schubert-variety basis (Theorem 5, Theorem 6, Section 7) were seen only through a model summary of the unread remainder, and the JAMS 1998 abstract page was read, not the paper. So this route is plausible and unverified, and cannot be promoted.
2. SMT indexed by De Concini symplectic standard tableaux (Ghorpade-Raghavan Thm 3.7, attributed). The existing machinery does not make a bijection redundant. The weighted identity ties the Demazure character to the `IndPath` family only. A set of standard monomials has a T-weight multiset, but to equate its cardinality with `aug(D_w e^{j omega})` one needs either a weight-preserving bijection to `IndPath`, or a proof that its weight generating function satisfies the Demazure recursion. Both are new combinatorics. Equating the weight multiset with the Demazure character without that is the geometric theorem again. So this route needs the new bridge the brief asked me not to assume, and it also rests on De Concini and Lakshmibai-Musili-Seshadri, which I could not access.
3. The geometric Demazure route (Kumar). Dimension of `H^0(X_w, L(lambda))` equals `dim V_w(lambda)` with character `D_w(e^lambda)`. The Lean `D_dd` (`(1 - e^{-alpha}) D f = f - e^{-alpha} s f`) is the denominator-free form of Kumar's displayed `D_{s_i}(e^mu)` (p.21 of the notes as extracted). Already formalized: word independence on reduced words of minimal coset representatives; everything algebraic. Lean-side obligations are definitional only (index dictionary, weight `omega = (1,...,1)`, root datum labelling).

Comparison. Route 3 has the smallest Lean-side obligations, and the key statements (Thm 33, Cor 25, Cor 31, Cor 35) were actually read, in lecture-note form. Route 1 would give the leanest bridge if its source statement is confirmed, but needs a definition match with an LS-path definition not yet compared. Route 2 is the most expensive and is the least verified. Recommendation: Route 3 as the primary literature backing of Path A, Route 1 as a cross-check once the primary text is read, Route 2 deprioritized.

## D. Minimal external theorem specification

### D1. Published mathematical result (what must be cited and read in the primary text)

Theorem GB. Let `k = C`, `G = Sp_{2m}(C)` (simply connected), `B` the Borel subgroup of upper triangular elements for the form with `<f_i, f_{2m+1-i}> = +-1`, `P` the maximal parabolic containing `B` associated to the long simple root (stabilizer of the Lagrangian `span(f_1..f_m)`), `omega = omega_m = eps_1 + ... + eps_m`, and `L` the line bundle on `G/P` with `H^0(G/P, L)` the irreducible module of highest weight `omega` up to duality. For `w` the minimal representative of a coset in `W/W_P` and `X_w` the closure of `B w P/P`, for every `j >= 0`:

dim `H^0(X_w, L^j)` = dim `V_w(j omega)` = the sum of the coefficients of `D_{i_1} ... D_{i_k}(e^{j omega})` for any reduced word `w = s_{i_1} ... s_{i_k}`, where `D_i(e^mu) = (e^mu - e^{s_i mu - alpha_i}) / (1 - e^{-alpha_i})`.

Optional (needed only to read `H_kappa(j)` as a Hilbert polynomial for all `j >= 1`): `H^i(X_w, L^j) = 0` for `i > 0`, so `h^0 = chi`.

Sources: Kumar lecture notes Thm 33 and proof (pp.21-22), Cor 35 (p.23), Cor 25 (p.18), Cor 31 (p.19); lecture notes only. Primary text to read before promotion: Brion-Kumar (Birkhauser 2005) chapter 3 and Demazure (Ann. Sci. ENS 7, 1974) and Kempf (Ann. Math. 103, 1976); not accessed here. Characteristic: `C` is what the read source supports; characteristic `p` needs Frobenius-splitting results (Mehta-Ramanathan 1985; Ramanathan 1985), not read, and is out of scope for the spec.

Hypotheses and conventions that must be pinned in the citation: (a) Kumar's `X_w` lives in `G/B`; for `G/P` one needs `pi_*` of the structure sheaf of `X_w^B` equals that of `X_{wP}^P` for `w` a minimal representative (the notes list rational singularities as Cor 27, p.19, which may supply it; not checked). (b) The star/duality operator in Thm 33 (an operator seems lost in text extraction); dimensions are unaffected by duality. (c) `H` is the dimension of sections, as the corpus prose defines `H_kappa(j)`. Reading it instead as the Plucker coordinate-ring Hilbert function additionally needs projective normality of `X_w` for the embedding by `L(omega)` (Brion's Cor 2.3.3 reads, by summary only, for regular dominant weights); numerical evidence (Section B) supports equality for `m <= 4`, but it is not a proof.

### D2. Lean bridging obligations (separate from D1)

- L1 (already proved): reduced words of the minimal representative of the coset with `w omega = signOfSet S0` are exactly descent words used in `GeomIdW` (`isDescentWord_of_reduced`, `weighted_all_reduced_minrep`).
- L2 (check, definitional): `alphaC`, `cC` realize the root datum C_m with `alpha_i = eps_i - eps_{i+1}` (i < m) and `alpha_m = 2 eps_m`; `omegaC = (1,...,1)`; the Lean `D` equals the isobaric Demazure operator (the denominator-free identity `D_dd`).
- L3 (convention): the dictionary `S0 -> signOfSet S0 -> coset -> X_w`, and the identification of the manuscript's `kappa` with `S0` (the Lean comment states it is not proved to match the manuscript).
- L4 (interface): a named predicate `IsSchubertHilbert H` stating "H is dim H^0(X_{S0}, L^j)" and one external field `gb : IsSchubertHilbert H -> GeomIdW H`, with citation metadata. No Lean theorem about varieties is claimed.

## E. Revised dependency graph

```
Theorem 1.1(a)  H(S0,j) = Nat.card (MonoParityMap j (Dg S0))
 |
 +-- theorem11a_geom_only  [Lean, FV; compiled; <=> its hypothesis, geomIdW_iff_count, FV]
 |     |
 |     +-- GeomIdW H  (G1)  [EXTERNAL; equivalent to the conclusion for the H of interest]
 |     |     |
 |     |     +-- IsSchubertHilbert H : H(S0,j) = dim H^0(X_{S0}, L^j)   [interpretation, external, L3,L4]
 |     |     +-- Theorem GB  [published; Route 3: Kumar Thm 33 (+Cor 25,35,[27]) ; read in lecture notes; primary text unread]
 |     |     |      or Route 1: Littelmann SMT by LS paths  [unverified; if confirmed, bypasses Demazure operators]
 |     |     |      or Route 2: De Concini SMT via GR Thm 3.7 [secondary; needs new bijection, not covered by existing machinery]
 |     |     +-- B2: G/B vs G/P descent of sections  [UNRESOLVED; maybe Kumar Cor 27, unchecked]
 |     |
 |     +-- algCharW_proved  [Lean, FV]  <- weightedIdConcrete [FV] ; card_ind_eq [FV]
 |
 +-- Numerical evidence (not part of the dependency chain): 68 cases, m<=4, Plucker Hilbert function = aug(D_w e^{j omega}); lower bound rigorous, upper bound probabilistic
```

Labels after Phase III: `geomIdW_iff_count`: FORMALLY VERIFIED. G1 / Theorem GB: UNRESOLVED (literature match partial, Route 3). IsSchubertHilbert interpretation: UNRESOLVED. Route 1: UNRESOLVED (source unverified). Route 2: LITERATURE MATCH PARTIAL (secondary) plus UNRESOLVED bijection. Nothing is LITERATURE MATCH VERIFIED.

## F. Revised interface (updated from Phase II; not compiled in the frozen corpus)

The bridge field now takes the strongest form that the compiled equivalence allows:

```lean
structure GeometricBridge (m : ℕ) (IsSchubertHilbert : (Finset (Fin m) → ℕ → ℕ) → Prop) where
  gb : ∀ H, IsSchubertHilbert H → GeomIdW H          -- Theorem GB (cited)
  meta_gb : DepMeta ; meta_B2 : DepMeta ; meta_dictionary : DepMeta
/-- Derived, compiled: any such H equals the count; so an auditor can state the bridge as either form. -/
theorem bridge_count (B : GeometricBridge m P) (hH : P H) : ∀ S0 j, 1 ≤ j → H S0 j = Nat.card (MonoParityMap j (Dg S0)) :=
  (geomIdW_iff_count H).1 (B.gb H hH)
```

`geomIdW_iff_count` is available only in the disposable copy; adopting it means adding `LGEquivG1.lean` (unchanged text) to a new release, which this audit did not do.

## G. Closure pathways and what changes

Path A (literature-backed, explicitly conditional): unchanged in shape; the external statement is now Theorem GB (Section D), Route 3 primary. Remaining work: read Brion-Kumar and Demazure/Kempf in primary text; settle B2; check the star convention on printed page 21; pin the dictionary L3 with an independent reader; keep the numeric evidence as a regression check. Estimate (low confidence): 30 to 80 specialist hours, as before.

Path B (formal, without G1): unchanged. Not started; not estimated beyond "far above multi-hundred hours".

No major implementation route is selected. Wait for Robin's development: the only Robin-dependent open question that changes the choice is whether his combinatorial route delivers an LS-path or standard-monomial basis of a degree-j section space (Route 1 or 2), which would shift the bridge from Demazure theory to SMT.

## H. Not done, not claimed

No primary text of Demazure, Kempf, Brion-Kumar, De Concini, Lakshmibai-Musili-Seshadri, Littelmann's papers (the JAMS article itself was not read), Mehta-Ramanathan, Ramanathan. Littelmann's Cambridge paper and Brion-Lakshmibai were read only in part, rest by summary. The manuscript PDF was not re-read. The compiled equivalence is about the frozen Lean statement; it says nothing about whether G1 is true of varieties. The numeric evidence covers `m <= 4` and `j <= 3` (`m <= 3`) or `j <= 2` (`m = 4`). Unconditional Theorem 1.1(a) remains unclaimed.

## 7. Disclosure about PHAT (kept independent)

The sandbox restarted once during Phase III (uptime reset), which killed the PHAT S3 `reuse` verification stage. I relaunched exactly the remaining commands of `pipeline_s3.sh` (verify then closure bench for `reuse`) without any protocol change. The Lean compile and numeric sweep ran at `nice 19`; they share the two cores and the page cache with that verification (correctness stage, not a latency measurement). The planned clean cold-closure rerun of S3 `new10` is still pending and will be done after the Schubert jobs, so no cold-latency figure is affected.
