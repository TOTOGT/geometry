import json
SV="TOTOGT/schubert-verification@74c942e63247e06987d792012dfb4d828196ead9 (tag preliminary-review-v9)"
RLT="thinkthoughts/rlt@ef4a99aa58a9c7a94dca1befa6a72db6a81031de"
K="Kumar, Borel-Weil-Bott theorem and geometry of Schubert varieties (lecture notes, 24 pp), https://www.cmi.ac.in/~mkummini/rts2023/kumar_notes_03.pdf"
D=[]
def add(**k): D.append(k)
add(id="D1",title="G1: geometric Hilbert-function identity (hypothesis GeomIdW)",
 lean=["lean/LGCanonical.lean:36 GeomIdW","lean/LGCanonical.lean:40 theorem11a_canonical (hG)","lean/LGFinal.lean:8 theorem11a_geom_only (hG, the only hypothesis)","lean/LGNonVacuity.lean:18 geomIdW_satisfiable (consistency only)"],repo=SV,
 statement="For every Lagrangian Schubert index S0, every j>=1 and every descent word L of S0: (H S0 j : Z) = aug(Dword L (eM (j . omegaC))), where H is an arbitrary function standing for the Hilbert function of the Schubert variety in the embedding by L(j omega_m), and aug is the augmentation (dimension) of the Demazure-operator character. H is NOT defined geometrically in Lean; it is a free variable.",
 affects=["theorem11a_geom_only","theorem11a_canonical","manuscript Theorem 1.1(a) in its geometric reading"],
 candidate_literature=[{"cite":"Demazure, Ann. Sci. ENS 7 (1974); Kempf, Ann. Math. 103 (1976) 557-591; Mehta-Ramanathan, Ann. Math. 122 (1985) 27-40; Ramanathan, Invent. Math. 80 (1985) 283-294; Brion-Kumar, Frobenius splitting methods in geometry and representation theory, Birkhauser 2005, Ch. 2-3","inspected":False,"note":"bibliographic data from memory and from the Encyclopedia of Mathematics entry on Kempf vanishing (inspected via fetch agent); no theorem number or page verified in the originals"},
  {"cite":K+": Thm 33 and its proof (H^0(X_w,L(lambda))^* = V_w(lambda), ch V_w(lambda)=D_w(e^lambda)), pp.21-22; Cor 31 (H^i(X_w,L(lambda))=0, i>0, lambda dominant), p.19; Cor 25 (surjectivity of restriction), p.18","inspected":True,"note":"read in full by a fetch agent; page numbers are those printed in the notes; a star operator appears lost in extraction of Thm 33 and must be checked visually on p.21 before quoting"}],
 match="PARTIAL. Source covers semisimple simply connected complex G and all dominant lambda (includes Sp_2m, lambda=j omega_m) so H^0 and Demazure module and character are covered. Still needed to reach the Lean statement: (i) identify the Hilbert function of the projective Schubert variety in the embedding by L(j omega_m) with h^0(X_w,L(j omega_m)) (projective normality/surjectivity of restriction, Cor 25 in the notes, plus Kempf-type vanishing), (ii) identify the Lean S0 and descent word L with the Weyl group element w and a reduced word, with the same weight convention (star/duality), (iii) the Lean aug(Dword) with ch V_w. Not checked against the Lean text at the level of conventions.",
 bridging=["Schubert varieties and line bundles in Lean","H^0 and cohomology vanishing","Demazure module = H^0 dual","reduced-word independence (Kumar Cor 35, p.23)","index dictionary S0 <-> w, omegaC <-> omega_m, duality star"],
 effort="Very large. Mathlib has no flag varieties, Schubert varieties, Borel-Weil, Demazure operators or Frobenius splitting. Honest estimate: multi-year if done from first principles; the unconditional route is not realistic in the current corpus. Not a number to promise.",
 robin="Does not eliminate. Six-vertex/ice partition functions give character-side formulas only (see register D2 and report Section 4).",
 status="UNRESOLVED")
add(id="D2",title="LS/weighted character identity AlgCharW (formerly hypothesis hLS)",
 lean=["lean/LGCanonical.lean:32 AlgCharW","lean/LGWeightId.lean:66 WeightedIdConcrete","lean/LGBridge8.lean:116 weightedIdConcrete","lean/LGFinal.lean:6 algCharW_proved","lean/LGConditional.lean:18 theorem11a_of_classical_inputs (legacy hLS)"],repo=SV,
 statement="aug(Dword L (eM(j omega_m))) = Nat.card (MonoParityMap j (Dg S0)) for descent words of S0, j>=1; proved via a weighted identity over LS-type paths.",
 affects=["theorem11a_geom_only"],
 candidate_literature=[{"cite":"Littelmann, Invent. Math. 116 (1994); Ann. Math. 142 (1995); Kashiwara, Duke Math. J. 71 (1993)","inspected":False,"note":"not needed for the Lean proof; not read by this audit; the corpus REPORT-FOR-DAN also records these as not fully read"}],
 match="NOT REQUIRED: discharged in Lean without citing literature. Whether the Lean statement equals the LS-path formula in the literature is not claimed.",
 bridging=[],effort="done (for lambda=j omega_m, canonical descent word)",robin="Already combinatorial; Robin's route may give an independent proof/cross-check.",
 status="FORMALLY VERIFIED")
add(id="D3",title="Reduced-word independence / Matsumoto for general w in W(C_m)",
 lean=["MATSUMOTO-ATTEMPT.md (obstruction record)","lean/LGCanonical.lean:20 IsDescentWord","lean/LGCoxeter.lean:210 IsMinRep"],repo=SV,
 statement="Dword L depends only on the group element, for any reduced word; Matsumoto's theorem for W(C_m).",
 affects=["any use of GeomIdW beyond canonical descent words","GeomIdW quantifies over all descent words so it hides this requirement inside hG"],
 candidate_literature=[{"cite":K+": Cor 35, p.23 (D_w depends only on xi(w))","inspected":True,"note":"statement matches in spirit; relies on geometry"}, {"cite":"Matsumoto 1964; Bourbaki Lie IV-VI","inspected":False,"note":"from memory"}],
 match="PARTIAL",bridging=["braid relations of type-C Demazure operators (finite, rank 2) plus Matsumoto"],effort="Medium. Evidence m<=4 only in corpus; Mathlib lacks faithfulness of the signed-permutation representation used for the exchange condition.",
 robin="Possibly eliminable: if only canonical descent words are used and the combinatorial side is word-independent by construction.",status="UNRESOLVED")
add(id="D4",title="Positive roots of C_m, ell = Coxeter length of minimal coset representative, Bruhat covers as reflection moves",
 lean=["lean/LGTypeC.lean:149 ell","lean/LGFidelity.lean (castWt_signOfSet, nu_signOfSet, ell_ofSet_eq_nu:54, pair_msRoot, rootVec_msRoot:74)","lean/LGDescent.lean:21 nu"],repo=SV,
 statement="Root list for C_m is transcribed (doc comment); ell mu counts positive roots with negative pairing and is equated with nu on sign sets (proved in LGFidelity); identification with the Coxeter length of the minimal coset representative is the classical fact.",
 affects=["statement fidelity of manuscript Lemma 3.1 and dimension formulas"],
 candidate_literature=[{"cite":"Bourbaki, Groupes et algebres de Lie, Ch. VI Planche III; Humphreys, Reflection groups and Coxeter groups","inspected":False,"note":"from memory"}],
 match="NOT CHECKED",bridging=["Coxeter length = number of inversions for signed permutations"],effort="Small to medium",robin="Not relevant.",status="LITERATURE MATCH PARTIAL")
add(id="D5",title="Labelling and indexing conventions (part q <-> coordinate m-q, short nodes i+1<m, long node m-1, t=m-i, IndPath encoding)",
 lean=["CORRESPONDENCE.md v9 section","lean/LGLSEquiv.lean:23 IndPath","lean/LGLSEquiv.lean:36 Dg","lean/LGPathBijection.lean:308 MonoParityMap","lean/LGCharacter.lean:18 signOfSet"],repo=SV,
 statement="Conventions fixed by the corpus; correspondence with the manuscript statements is documented but not machine-checked.",
 affects=["every claim that a Lean count equals the manuscript count"],
 candidate_literature=[],match="Convention dictionary only; unverified by independent reader",bridging=["reviewer check against the manuscript"],effort="Small (review)",robin="Robin's convention check is the natural reciprocal review.",status="UNRESOLVED")
add(id="D6",title="Theorems 1.1(b),(c), 1.3-1.5; Lemma 2.2 germ argument; Lemma 3.1(a) dim X_mu = ell(w_mu)",
 lean=["not formalized (FREEZE-STATUS.md, CORRESPONDENCE.md)","lean/LGPoly (alternative finite-difference proof replaces germ argument)"],repo=SV,
 statement="Out of the verified scope; geometric content about tangent cones, multiplicities, dimension of Schubert varieties.",
 affects=["manuscript claims beyond 1.1(a)"],
 candidate_literature=[{"cite":"Ghorpade-Raghavan, Hilbert functions of points on Schubert varieties in the symplectic Grassmannian, arXiv:math/0409338, Thm 2.1, Cor 2.2 (point-local tangent cone Hilbert function and multiplicity)","inspected":True,"note":"abstract and Sec 1-3 read verbatim by fetch agent, Sec 4-6 only via summary; journal volume/pages not confirmed (DOI 10.1090/S0002-9947-06-04037-2)"}],
 match="PARTIAL at best: Theorem 2.1 is point-local (tangent cone at e^v), not the global projective Hilbert function",bridging=["tangent cone and Grobner arguments"],effort="Large",robin="Combinatorial approach is the natural route for 1.3-1.5 counts.",status="UNRESOLVED")
add(id="D7",title="Standard monomial theory as alternative route to G1",
 lean=["none; candidate interface field StandardMonomialBasis"],repo="(proposed)",
 statement="Standard (w-dominated) monomials form a basis of the Plucker coordinate ring of X(w) in the symplectic Grassmannian; if the grading matches L(j omega_m), Hilbert function = count of standard monomials.",
 affects=["G1 (D1) if accepted"],
 candidate_literature=[{"cite":"De Concini 1979 (Adv. Math. 34), Lakshmibai-Musili-Seshadri; as cited in Ghorpade-Raghavan Thm 3.7 (arXiv:math/0409338)","inspected":True,"note":"only the statement as quoted in Ghorpade-Raghavan Thm 3.7, read verbatim by a fetch agent; primary sources not read"}],
 match="PARTIAL, and must be verified: Thm 3.7 concerns the Plucker embedding of M_d(V); relation to L(j omega_m) on the Lagrangian Grassmannian, and a bijection of standard monomials to the Lean MonoParityMap, are NOT established here.",
 bridging=["Plucker embedding vs L(omega_m)","bijection w-dominated standard monomials <-> strictly isotone parity-constrained maps"],effort="Large but purely combinatorial on the right side; the left side still needs the geometric theorem as a hypothesis.",robin="Most promising combinatorial attack: it converts G1 into a count identity but the SMT basis theorem itself remains a cited geometric theorem.",status="POTENTIALLY ELIMINABLE")
add(id="D8",title="Six-vertex / ice-model character formulas (Lascoux; Brubaker-Schultz; Zhong; Buciumas-Scrimshaw)",
 lean=["none"],repo="(literature)",
 statement="Lattice-model partition functions equal Schubert polynomials (type A) or deformations of Weyl characters; symplectic Demazure characters are said by Zhong's introduction to be represented by Buciumas-Scrimshaw partition functions.",
 affects=["right-hand side of G1 only"],
 candidate_literature=[{"cite":"Lascoux, SIGMA 3 (2007) 029, arXiv:math/0610719: Thm 1 (Sec 4)","inspected":True,"note":"type A Schubert polynomials only; full text read"},
  {"cite":"Brubaker-Schultz, arXiv:1402.2339: Main Theorem, Thm 4.5, Prop 4.6, Prop 5.2, Thm 6.3","inspected":True,"note":"first ~40k of ~108k chars verbatim; types B, C, D deformations of the Weyl character formula; deformed partition functions are not Demazure characters; later sections via summary"},
  {"cite":"Zhong, arXiv:2102.00660 Thm 2.1-2.3 (verbatim), 3.x (summary only)","inspected":True,"note":"type C Demazure-Lusztig operators; attributes symplectic Demazure characters/atoms to Buciumas-Scrimshaw [24]"},
  {"cite":"Buciumas-Scrimshaw; Hamel-King J. Algebraic Combin. 16 (2002); Ivanov, Symplectic ice","inspected":False,"note":"not read"}],
 match="NO statement found of a type-C Demazure character for lambda=j omega_m of a Lagrangian Schubert variety proved by a six-vertex model, in the portions read. Buciumas-Scrimshaw is the one lead and is unread.",
 bridging=["lattice model to Demazure operator identification for the specific weights and Weyl elements"],effort="Unknown",robin="Replaces the character side of G1 with a partition function; does not touch the geometric side.",status="UNRESOLVED")
add(id="D9",title="Dan-side (thinkthoughts/rlt) acceptance status and geometric identification",
 lean=["research/lg-001/RESEARCH-STATUS.md","research/lg-001/STATEMENT-AUDIT.md","research/lg-001/evidence/007g/fresh/status.txt (build and axiom audit PASS; acceptance PENDING)","research/lg-001/lean: namespace RltLg (Statements007E etc.)"],repo=RLT,
 statement="Theorem 1.1 geometric identification: not established by this research; Proposition 4.3 not formalized; Theorem 1.4 not independently established; agreement with finite counts does not establish the Hilbert polynomial identification.",
 affects=["any claim that rlt lg-001 verifies the manuscript geometrically"],
 candidate_literature=[],match="n/a",bridging=[],effort="see D1",robin="Same as D1.",status="UNRESOLVED")
add(id="D10",title="Toolchain, provenance and licence items",
 lean=["rlt evidence 007g: Lean 4.34.1, Mathlib d13f23b; v9: Lean 4.32.0, Mathlib v4.32.0","research IdealRows.lean (Dan's file, sha256 3302b961...3c68, redistribution permission pending)"],repo=SV+" ; "+RLT,
 statement="Two corpora pin different toolchains; pinned replay of 007g not performed here; third-party file redistribution permission pending.",
 affects=["reproducibility claims"],candidate_literature=[],match="n/a",bridging=[],effort="Small",robin="n/a",status="UNRESOLVED")
json.dump({"audit":"Schubert literature dependency audit","scope":{"v9_corpus":SV,"user_registered":RLT,"note":"The request names thinkthoughts/rlt@ef4a99aa and evidence 007g as the frozen v9 corpus; the project freeze register anchors v9 at TOTOGT/schubert-verification@74c942e. Both were scanned read-only; no sources modified, no commits, nothing sent."},
 "scan_results":{"sorry":0,"admit":0,"axiom":0,"opaque_custom":0,"unsafe_native_decide_implemented_by":0,"method":"ripgrep over Lean sources of both repos; hits were only audit-tool text and the noncomputable keyword; not a substitute for #print axioms, which was recorded in the corpus audits (v9: 0 non-standard axioms over 818 declarations; rlt 007g PASS)"},
 "classification_labels":["FORMALLY VERIFIED","LITERATURE MATCH VERIFIED","LITERATURE MATCH PARTIAL","UNRESOLVED","POTENTIALLY ELIMINABLE"],
 "dependencies":D},open("dependency-register.json","w"),indent=1,ensure_ascii=False)
