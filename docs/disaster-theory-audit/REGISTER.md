# Disaster Theory — remediation register (item table from 2026-12-05; dependency chains for WP44 and More Than One Basin are in WP44-MTOB-DEPENDENCY-TRACE.md)

Scope: chF-catastrophe, ch-lorenz-chaos, chDis-disaster, ch-disaster-naming, omega/ch-more-than-one-basin (origin/main 198443b, 2026-12-05). Also chMu-lyapunov, because it carries the withdrawn chaos theorem, and book6/wp44, because it is the source MTOB leans on. **Nothing in this register has been rewritten or published.** Evidence labels: SRC = read in the file; KERNEL = a declaration in `Orthogenesis/Disaster/*.lean` whose axiom report is in `tools/verify-audit/2026-09-15/` (I read the axiom reports and the Lean source, and did not re-run `lake build`: UNTESTED here); PATTERN = found by text search, not read for context.

## 0. Correction banner versus correction of the exposition

All four chapters carry the same banner (dated 2026-10-29): *"An audit found the following statements on this page to be false, unsupported or inconsistent. The text below has not yet been rewritten; read it with these in mind."* That is a **banner**. The body text still states the withdrawn claims. The only places where a correction is actually made in the mathematics are the Lean files and the "Verification status" sections (2026-09-15) of chF, chDis and chMu, which correct the *verification claims* (a "sorry-free, AXLE verified" banner that was never earned). Summary by chapter:

| Chapter | Banner | Verification-status section | Body rewritten? |
|---|---|---|---|
| chF-catastrophe | yes (10-29) | yes (09-15), refutes T2, T3 | **No.** Header and §2 still say fold at 1/3; Lean section is corrected |
| chDis-disaster | yes | yes (09-15), refutes D2 | **No.** Disaster Theorem part (i) still states 1/3 |
| ch-lorenz-chaos | yes | none | **No** |
| chMu-lyapunov (added) | yes | yes (09-15), refutes T1 | **No** |
| ch-disaster-naming | none found | none | n/a, no banner; see §3 |
| omega/ch-more-than-one-basin | none | none | n/a, see §4 |

## 1. Withdrawn or false statements

| # | Chapter | Original statement | Counterexample / defect | Corrected statement, where established | Lean declaration | Publication status |
|---|---|---|---|---|---|---|
| 1 | chF §4 T2; chDis D2 (same statement, same tactic) | `deriv (fun x => x^3 + (1/3)x) 0 = 0` (critical point at a=1/3) | derivative is 3x²+a; at a=1/3, x=0 it is 1/3 | critical set of x³+ax is non-empty iff a ≤ 0, so the fold is at a=0 | KERNEL: `published_T2_is_false` (CatastropheF.lean:53), `published_D2_is_false` (DisasterTheory.lean:94), `fold_exactly_at_zero` (:73), `fold_at_zero_parameter`, `no_critical_point_at_eps0` | Refuted in kernel; banner only; prose in both chapters still says 1/3 |
| 2 | chF T3 | unique critical point for a>0 | for a>0, 3x²+a>0 everywhere: none exists; the statement asserts an object its own hypothesis excludes | `no_critical_point_of_pos` | KERNEL: `published_T3_is_false` (:59) | as above |
| 3 | chF T4 | `∃ f, f x = x⁴+ax²+bx` (rfl under ∃) | vacuous; says nothing about the cusp | none claimed | `cusp_unfolds_fold_as_published` kept as a labelled vacuous statement | marked in Lean; chapter prose not rewritten |
| 4 | chF T5–T7, chDis other entries | structural names ("bijection between catastrophes and operators", "codimension", "completeness of unfolding") | conclusions are arithmetic on numerals, e.g. `(7:ℕ)=7 := rfl` | none; the structural claims are open obligations | `seven_eq_seven`, `a_series_codim_increases`, `tau_is_fold_free` (docstrings reduced to what they state) | listed as open in the Lean OPEN block |
| 5 | chMu §4 T1 | `∀ t ≥ 0, δ₀·exp(μt) < δ₀` for μ<0 | false at t=0 (δ₀<δ₀) | strict for t>0; non-strict for t≥0 | KERNEL: `published_T1_is_false` (ChaosMu.lean:41), `lyapunov_strict_for_positive_time`, `lyapunov_nonstrict_from_zero` | refuted in kernel; chapter prose not rewritten |
| 6 | chDis Disaster Theorem (i) | F-operator realises the Whitney A₁ fold with singularity parameter ε₀=1/3 | consequence of #1; the fold of x³+ax is at a=0; also "Whitney vs Thom" mis-attribution (x³+ax is Thom's fold; Morse point is non-degenerate critical point) | not established. The fold parameter 1/3 is a *claim of the framework*, not a theorem | none (item 1 of the Lean OPEN list: Disaster Theorem "not formalised") | banner only |
| 7 | chDis (n-bonacci clause), chMu Proof 5, chEta | contraction "rate e^-2 per step" on the n-bonacci ladder | gaps 2−c_n shrink by a ratio tending to **1/2**, not 1/φ² and not e^-2 | none | none (`nbonacci_literals_increasing` compares five decimals only; open item 3) | banner only |
| 8 | chDis Cor. 1 and §4; chMu Proof 2; ch-lorenz §7 | "Reeb divergence −2" / "contact geometry with a contractive Reeb flow" | a Reeb flow preserves its contact volume (divergence 0); dissipation needs a contact Hamiltonian depending on z. The Lorenz flow (divergence −13.667) is not Reeb | none | none | banner only |
| 9 | ch-lorenz §3 | Anosov flows are Reeb flows (Etnyre–Ghrist); Lorenz attractor lives in a contact manifold | cited paper is about Reeb and Beltrami fields; Lorenz flow has equilibria so is not Anosov; claim unsupported | none | none | banner only |
| 10 | ch-lorenz §4 | Lorenz bifurcation values are n-bonacci constants | pitchfork at ρ=1 and Hopf at ρ≈24.737 are not | none | none | banner only |
| 11 | ch-lorenz §6 | `lyapunov_exponent_G` | declared as an **axiom** (assumes the conclusion); later `sorry` is a separate gap; (AXLE `dm3CriticalityPrinciple_extended.lean`, not re-checked) | none | none | banner only |
| 12 | chF, chDis | catastrophe labels A₁…A₄ for fold…butterfly | shifted by one: fold=A₂, cusp=A₃, swallowtail=A₄, butterfly=A₅; A₁ is a Morse point | relabelled in the banner | n/a | banner only |
| 13 | chDis | butterfly catastrophe has 5 stable states | at most 3 | banner | n/a | banner only |
| 14 | chDis §6 | Banking Butterfly preprint formalises the connection to finance | the preprint does not mention catastrophe, cusp or butterfly catastrophe | banner | n/a | banner only |
| 15 | chDis | Greek etymology of "disaster" | unverified (Thom's term is "catastrophe") | banner | n/a | banner only. Note ch-disaster-naming (below) addresses this |
| 16 | chDis | map of seven catastrophes to seven operators/constants | not defined; four are operators, three are constants | banner | `seven_eq_seven` is not it | Lean OPEN item 2 |
| 17 | chF | Euler buckling is a fold; plasmapause "thinner than 100 km" | buckling is a pitchfork (cusp when imperfect); the plasmapause figure is unsourced | banner | n/a | banner only |
| 18 | chF footer | TripleChamber theorems establish the physical claims | `lam_triple`, `bessel_ratio = 7.016/3.832`, `κ₁₂ := ε₀` are true statements about definitions; the "all of ℝ" version is false, true for κ ≥ 0; bracketing "proves the fold was passed at ε₀=1/3" is not what `bessel_ratio_in_tribonacci_interval` shows (a decimal lies in an interval) | `Orthogenesis/Resonance/TripleChamber.lean`: `published_T1_is_false`, `triple_chamber_strictAntiOn_nonneg` | KERNEL (not read by me) | a "Correction — 2026-09-26" note is in the chapter; □ removed from one proof |
| 19 | chMu | Proof 7: τ_cardiac/τ_refractory ≈ e² (Goldberger) | no source found | banner | n/a | banner only |

What is **true and established** in the kernel (and nothing more): the derivative of x³+ax is 3x²+a; the fold is at a=0; no critical point exists for a>0; −2<0; exp(−2)<1; 1/3<2; the strict-decay statement for t>0. None of these is the Disaster Theorem. The five open obligations in the DisasterTheory.lean OPEN block are: the Disaster Theorem (all four parts); the Thom↔dm³ bijection; the n-bonacci cascade (only n=3 pinned, 1.83928<η<1.83929); μ_max=−2 as a Lyapunov exponent; the contact-geometric unification.

## 2. Dependents

Text search over origin/main for the withdrawn claims (PATTERN, not read for context; each hit needs a human read before being called dependent):

- **Fold at ε₀=1/3** (22 files): ch-recurrence-ladder, chapters-pi-phi-mu-eta-delta-sigma-omega, book7/{ch-feynman, ch-faraday, wp58-galactic-fold}, chCajueiro, impa-working-paper, book6/{index, wp66-the-wall-already-standing, wp44-catastrophe-manifold, wp61-root-language-sweep, wp45-dividing-unity, ch-aperiodic-multiplying-media}, poa_research, ch-schumann-dual, courses/dm3-courses-101-102-103, book8/{ch8-cosmological, ch13-holology, ch2-event-horizon}, ch-seismic, book4/chIV-orthogonality, chMu-lyapunov.
- **e^-2 per step on the ladder** (18 files): ch-recurrence-ladder, book7/{ch-ramanujan, ch-strogatz, ch-ada}, ch04-markets, ch14-axle, book6/wp122, courses/sessao2-teorema-bacia, chEps-gronwall, omega/ch-refining-fire, chPrev-prevention, chEta-tribonacci, chMu-lyapunov, three docs files.
- **Reeb divergence −2** (1 file besides chDis): chMu-lyapunov. **Lorenz in a contact manifold** (2): living-book, book4/attractors.
- **Shifted catastrophe labels** (73 files; many are likely uses of "fold A₁" in prose): list in the working output; not enumerated here.
- Pages that link to the four chapters (≈60, from `grep`): ch-poincare-einstein, ch-turing-morphogenesis, ch-flame, chPI-rh, ch9-phi, ch-mandelbrot-fractals, series-hub, living-book, course pages dm3-102-w01…w16, omega/{ch-vilomah, ch-accounting, ch-witnesses, ch-the-wager, omega-point-index}, and others. Linking is not dependence.

**Book 6 WP44** (`book6/wp44-catastrophe-manifold.html`, "Updated 2026-08-16") states, in its own voice: "Singularity at ε₀ = 1/3", "The n-bonacci ladder φ→η→Δ→Σ→Ω→τ is the chaos exit sequence", "τ = 2 is the globally attracting fold-free attractor", "μ_max = −2 everywhere in the basin". These are withdrawn or open items #6, #7 and the Lean OPEN list. WP44 has no correction banner that I found.

## 3. ch-disaster-naming

No banner and no withdrawn statement found in the 1,761 words I read for the strings 1/3, e^-2, Reeb, A₁, Lorenz. It argues for the name; it does not rely on the theorems. I did not do a full read for the etymology claim (#15). Status: **not shown to depend on withdrawn results; not fully audited.**

## 4. omega/ch-more-than-one-basin

What the chapter says: the three early-warning signatures are labelled [VERIFIED] as phenomena in the dynamical-systems literature; the lead time is [OPEN]; a window of positive Lyapunov exponent is [MODEL]; the exit from the window is a determined sequence of catastrophe-boundary crossings fixed by the topology of the manifold, via ADE and the McKay correspondence, labelled **[OPEN]**, "builds nothing on it". It contains none of 1/3, e^-2, Reeb, μ_max, A₁. It cites WP44 by name.

Assessment: the chapter's own claims are labelled at the level the evidence supports. Its [OPEN] paragraph describes the road-back conjecture, whose only source is WP44, which asserts items #6 and #7 as settled. So the conjecture is not *supported* by the withdrawn statements, and it is not *independent* of them: it is the continuation of the same framework. **I cannot call the chapter finished. The repository records it as open, and I agree.** The closing sentence "disaster theory tells you … where the fold is" (in the same paragraph) uses the fold-location idea, which the banner chapters withdraw (#1, #6): that sentence needs a rewrite when the chapter is remediated. Not touched here.

## 5. Proposed remediation order (for approval; none performed)
1. Rewrite chF §2/header and chDis part (i): fold at a=0; state 1/3 as a framework parameter, labelled model.
2. Replace the n-bonacci "e^-2 per step" clause with the proven ratio-1/2 behaviour, or delete it.
3. Remove the "Reeb divergence −2" statements; say where dissipation comes from.
4. Mark ch-lorenz §3, §4, §6 as withdrawn or rewrite; remove the contact-manifold claim.
5. Fix chMu T1 to t>0 in the body.
6. Add a banner or rewrite WP44's four assertions; then re-read More Than One Basin.
7. Re-run `lake build Orthogenesis` and re-check the axiom reports (UNTESTED by me).
