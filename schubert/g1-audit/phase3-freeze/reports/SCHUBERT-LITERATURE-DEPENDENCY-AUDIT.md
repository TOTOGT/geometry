# Schubert literature dependency audit (report only)

Status: read-only. No source modified, no commit, no push, nothing sent to anyone. Machine-readable register: `dependency-register.json`.

## 0. Scope and one discrepancy you need to decide

The request names `thinkthoughts/rlt` at `ef4a99aa58a9c7a94dca1befa6a72db6a81031de` (evidence `research/lg-001/evidence/007g`) as the frozen Schubert v9 corpus. The project's own freeze register anchors v9 at `TOTOGT/schubert-verification` commit `74c942e63247e06987d792012dfb4d828196ead9` (tag `preliminary-review-v9`). These are two different repositories. I scanned both, read-only, in separate scratch clones, and the register states which repository each entry belongs to. Evidence 007g holds logs and manifests only; its Lean sources are in `research/lg-001/lean` and `supplement`.

## 1. Scan results (static)

No `sorry`, `admit`, `axiom`, `opaque` declarations of mathematical content, `unsafe`, `implemented_by` or `native_decide` in the Lean sources of either repository (ripgrep; hits were audit-tool text and the keyword `noncomputable`). The corpora's own audits report 0 non-standard axioms (v9: 818 declarations; rlt 007g: build and axiom audit PASS, acceptance PENDING). The absence of `sorry` and `axiom` does not mean the main theorem is unconditional: the dependency is carried as a hypothesis in a theorem signature.

## 2. Conditional status of the principal theorems (v9)

- `theorem11a_geom_only` (LGFinal.lean:8): only hypothesis is `hG : GeomIdW H`. Unconditional apart from that. The count side (`algCharW_proved`, LGFinal.lean:6, from `weightedIdConcrete`, LGBridge8.lean:116) is formally verified for weight j·omega_m, j>=1, descent words.
- `theorem11a_canonical` (LGCanonical.lean:40): hypotheses `hA : AlgCharW` and `hG : GeomIdW H`; `hA` is now discharged.
- `theorem11a_of_classical_inputs` (LGConditional.lean:18): legacy, explicit `hLS` plus G1.
- `geomIdW_satisfiable` (LGNonVacuity.lean:18) shows only that the hypothesis is consistent. It is not evidence that G1 holds.

Important precision: in Lean `H` is a free function. `GeomIdW H` asserts `H S0 j = aug (Dword L (eM (j • omegaC)))`. Nothing in Lean links `H` to a Hilbert function of a variety. So the formal theorem is: "if a function H equals the Demazure-operator dimension, it equals the path count." The geometric content lives entirely in the reading of H.

## 3. Register (summary; full fields in JSON)

| ID | Dependency | Where | Label |
|---|---|---|---|
| D1 | G1 geometric Hilbert-function identity | LGCanonical.lean:36, :40; LGFinal.lean:8 | UNRESOLVED |
| D2 | LS/weighted character identity | LGWeightId.lean:66; LGBridge8.lean:116 | FORMALLY VERIFIED |
| D3 | Matsumoto / reduced-word independence | MATSUMOTO-ATTEMPT.md; LGCanonical.lean:20 | UNRESOLVED |
| D4 | root list, ell = Coxeter length, Bruhat covers | LGTypeC.lean:149; LGFidelity.lean | LITERATURE MATCH PARTIAL |
| D5 | labelling and indexing conventions | CORRESPONDENCE.md; LGLSEquiv.lean:23 | UNRESOLVED |
| D6 | Theorems 1.1(b),(c), 1.3-1.5, Lemma 2.2, Lemma 3.1(a) | not formalized | UNRESOLVED |
| D7 | Standard monomial theory route to G1 | proposed | POTENTIALLY ELIMINABLE |
| D8 | six-vertex character formulas | literature | UNRESOLVED |
| D9 | rlt side: geometric identification, Prop 4.3, Thm 1.4 | RESEARCH-STATUS.md | UNRESOLVED |
| D10 | toolchain pins (4.32.0 vs 4.34.1), IdealRows licence | manifests | UNRESOLVED |

No entry is labelled LITERATURE MATCH VERIFIED. That label requires comparing the Lean statement with the printed theorem, hypotheses and conventions. I did not do that comparison at the convention level for any entry, and I say so rather than upgrade a label.

## 4. G1: does the combinatorial route establish the geometric identity?

What G1 needs: H(S0,j), the Hilbert function of the Schubert variety in the embedding by L(j·omega_m), equals dim of the Demazure module V_w(j·omega_m) = a·D_w(e^{j·omega_m}) evaluated at 1. That is two geometric facts: the Demazure-module identification of H^0(X_w, L), and the higher-cohomology vanishing (with projective normality) that turns the graded coordinate ring into those sections.

Inspected sources for that (Kumar's lecture notes, read in full by a fetch agent): Theorem 33 and its proof (H^0(X_w,L(lambda))^* is V_w(lambda); ch V_w(lambda) = D_w(e^lambda)), pp.21-22; Corollary 31 (vanishing for dominant lambda), p.19; Corollary 25 (surjectivity of restriction), p.18; Corollary 35 (word independence), p.23. These are for complex semisimple simply connected G and all dominant lambda, which covers Sp_2m and j·omega_m. A star operator seems lost in text extraction of Theorem 33; check printed p.21 before quoting. The primary sources (Demazure 1974, Kempf 1976, Mehta-Ramanathan 1985, Ramanathan 1985, Brion-Kumar 2005) were NOT inspected; the Encyclopedia of Mathematics entry confirms Kempf's statement and gives those references.

What the combinatorial route supplies, from what was actually read:

- Lascoux (arXiv math/0610719): type A Schubert polynomials as six-vertex partition functions. No type C, no Demazure characters of type C.
- Brubaker-Schultz (arXiv 1402.2339): deformations of the Weyl character formula in types B, C, D by six-vertex models; deformed partition functions are not highest-weight characters; Demazure characters not stated (about 40k of 108k characters verbatim).
- Zhong (arXiv 2102.00660): type C stochastic ice; recursions related to Demazure-Lusztig operators of type C; the introduction attributes partition functions representing symplectic Demazure characters and atoms to Buciumas-Scrimshaw, which I did not read.
- Ghorpade-Raghavan (arXiv math/0409338): Theorem 2.1 is a Hilbert function formula for the tangent cone at a point (point-local, combinatorial). Theorem 3.7, quoted there from De Concini and Lakshmibai-Musili-Seshadri, gives a standard-monomial basis for the Plucker coordinate ring and for X(w). The journal reference (volume and pages) is not confirmed.

Verdict, labelled as my reading of the portions inspected: a six-vertex or other character-side route can at best supply another expression for the right-hand side, dim V_w(j·omega_m), i.e. it replaces one character identity (Demazure operators, already tied to the path count in D2) with another (a lattice-model partition function). It does not by itself identify that quantity with the Hilbert function of the Schubert variety, because that identification is the geometric theorem. The only combinatorial-looking route that touches the geometric side is standard monomial theory (D7): a theorem that a monomial set is a basis of the coordinate ring of X_w. It would turn G1 into "Hilbert function = number of standard monomials of degree j", leaving the standard-monomial basis theorem as the cited geometric hypothesis, and would need (i) the Plucker line bundle on the Lagrangian Grassmannian matched to L(omega_m), and (ii) a bijection from w-dominated standard monomials to `MonoParityMap`. Neither is established here.

I have not seen Robin's own formalization or notes. Item (10) in every register entry is therefore an inference from the published literature, not a statement about his work.

## 5. Proposed `LiteratureDependencies` interface (proposal only; not compiled)

```lean
namespace DM3LG

/-- Geometric Hilbert function of the Schubert variety indexed by S0 in the embedding by L(j omega_m).
    Abstract field so the interface says exactly what is assumed. -/
structure GeometricInputs (m : ℕ) where
  H : Finset (Fin m) → ℕ → ℕ
  /-- G1: Demazure module identification and cohomology vanishing, as one explicit hypothesis. -/
  g1 : GeomIdW H

structure ClassicalFacts (m : ℕ) where
  /-- word independence of Demazure operators for type C_m -/
  matsumoto : Prop
  matsumoto_holds : matsumoto
  positiveRootsC : Prop
  ellIsCoxeterLength : Prop
  labellingConvention : Prop

structure LiteratureDependencies (m : ℕ) where
  geom : GeometricInputs m
  classical : ClassicalFacts m

theorem theorem11a_under_literature {m : ℕ} (D : LiteratureDependencies m)
    ... : D.geom.H S0 j = Nat.card (MonoParityMap j (Dg S0)) :=
  theorem11a_geom_only D.geom.H D.geom.g1 ...
end DM3LG
```

Each field carries a docstring giving the citation, the inspection status and the label from the register. The point is that one instance variable lists every external assumption and the final statement cannot be cited without it. `GeomIdW` is already essentially this; the proposal makes the other classical facts visible in the same place. Names and exact types need compiling against the frozen corpus, which this audit did not do (no source modification allowed).

## 6. Prioritized list for Robin and Dan (draft, not sent)

1. G1 (D1): decide the scope sentence. Until a geometric theorem is a named hypothesis in the interface, say "conditional on G1" everywhere Theorem 1.1(a) is cited.
2. Is the standard-monomial route (D7) workable for lambda = j·omega_m on the Lagrangian Grassmannian? A bijection check against `MonoParityMap` for small m is cheap and decisive.
3. Read Buciumas-Scrimshaw: does it give type C Demazure characters for this weight and these Weyl elements (D8)? That would give an independent, combinatorial check of the right-hand side.
4. Convention dictionary review (D5): an independent reader checks labelling, coordinate re-indexing and IndPath against the manuscript.
5. Reduced-word independence (D3): rank-2 braid relations are finite; decide whether canonical descent words suffice.
6. rlt side (D9) and toolchain/licence items (D10): align pins and settle IdealRows redistribution.

## 7. What was not read or not done

Primary sources for Demazure, Kempf, Mehta-Ramanathan, Ramanathan, Brion-Kumar, Littelmann, Kashiwara, De Concini, Lakshmibai-Seshadri, Kreiman, Ikeda-Naruse, Billey-Haiman, Knutson-Miller, Hamel-King, Ivanov, Buciumas-Scrimshaw: not read. Brubaker-Schultz and Zhong were read in part only. The manuscript PDF was not re-read in this pass. No `#print axioms` was re-run; I relied on the corpora's recorded audits. No Lean compilation of the proposed interface. Theorem numbers and pages in the register are only those printed in the inspected sources.
