# Euler Illustrated: Completion Report

Late changes (this revision): stale "PENDING / uncertified" wording removed from Ch 1-5, 8, 9, notes N-Q, errata, final verdicts and referee package; Greaves corrections; editorial PDF.

Edition label: **Edition of 6 December 2026, corrected, with figures. Candidate, not peer reviewed.**
This is not a claim that the book, the mathematics or the Lean certification is complete. See "Unresolved" below.

Evidence labels: RUN (script re-executed), EXACT (exact arithmetic), INDEP (independent reconstruction), READ (source or receipt read, not re-run), HAND (derived by hand), UNCHECKED (not done).

## 1. Baseline

The old claim that Ch 10-43 have almost no illustrations is stale and was not reused. Inventory of the current files (73 pages): every numbered chapter 0-43 now has at least one SVG or canvas figure. Before this edition Ch 10, 18, 32, 39 and 43 had none, and the Ch 6 isogeny and Eichler-Shimura items were "(to draw)" placeholders. Canvas-only chapters had no static view. Existing figures and the ivory/ink/teal design were kept.

## 2. Mathematical and prose corrections (each traced to the current page)

| Where | Correction | Check |
|---|---|---|
| Ch 40 | Smallest eigenvalue on the fixed cycle space separated from the smallest nonzero eigenvalue on a weight-dependent image; monic characteristic polynomial x^27 (x-252/5)^8 (x-224/5)^21 with the 56x56 / 5^29 normalisation. The torsion finding (H1 = Z/3 over Z, 0 over Q) was not reopened. | READ receipt gs25/out/exact_opt.out |
| Ch 12 | Valid TV envelope min(1, (1/2) sqrt(N) rho^t) (from the l2 gap and Cauchy-Schwarz) and the legend; default view now runs 20 steps so the TV curve is visible. | RUN: exact TV on the page's 28x28 matrix lies under the envelope at every step shown |
| Ch 20 | Closed-walk (non-backtracking, cyclically reduced) rule for trace excess; triangle and bipartite exceptions; "first differing row = girth" qualified. | INDEP: 3000 random graph pairs |
| Ch 36 | Dimension sum 194 vs 195: trivial representation counted as 1*1, total 195. | EXACT |
| Ch 7 | Large-n coverage credited to the analytic inequality (part B conditional on Lemma S, hence Theorem A and its imports), not to the finite computation; two stale "PENDING" lines replaced. | READ against the page's own 7.2 dependency list |
| Ch 9 | "Unrefereed" is now a review status, not a hypothesis; the Lean node is OPEN only for the link between the two certified results. The E20 withdrawal text was preserved as written (same-model readers only, no specialist). | READ |
| Ch 43 | The group of nonzero Hamilton quaternions is not compact (H^x = R_{>0} x SU(2)); only the norm-one group or the quotient by the positive real center is. | HAND |
| 71 pages + status, index, final verdicts, Ch 9, 10, 43, conclusion, referee package, appendix D | Banner and status text replaced: "L9 uncertified", "certification pending", "L10 awaits a specification" removed; receipts cited. errata_phase3.html was not given the new banner because it carries another session's uncommitted edits. | READ run pages and source |

A corrections table is now in status.html.

## 3. What Lean certifies (receipts read on 6 Dec 2026, nothing re-run)

1. **L10a**, DM3-lab run 47497308143, branch l10a-euler-lean435, commit 7c791ef41eefc5fbac2b08fb67720088b6f656b1, Lean 4.35 / Mathlib 56a00585: 49 of 49 modules, statement guard PASS, `FullLevelEuler.euler_1747_of_fullLevelBound` with axioms propext, Classical.choice, Quot.sound. This is the **conditional** implication FullLevelBound => Euler 1747. The workflow labels its module table "diagnostic (NOT a certification)"; its gate line reads PASS.
2. **L9**, run 47476476241, commit f432f33: `RPCert.singlePrimeRP_certified : SinglePrimeRP` (weight 2, Gamma_0(N), one prime l not dividing N, |a_l| <= 2 sqrt(l)), built on Axiom's Ramanujan-Petersson library at dd91d581. Source read at f432f33; the per-declaration axiom text in the log was not re-read.
3. **Remaining formal obligation**: no Lean statement links `singlePrimeRP_certified` to `FullLevelBound`. The unconditional theorem is not certified.

Failed workflows: after PR #40 merged (commit 4244346) about thirty per-module Euler / Euler Deuring workflows failed within 40 s to 2.5 min. One was inspected in detail (Euler Deuring HurwitzE3, run 47497388553): "Prepare pinned packages" installs Lean v4.35.0 and Mathlib 81a5d257 (a different Mathlib commit from the L10a run) and stops with `Cache/Requests.lean:884:2: Missing cases`, in a Mathlib dependency, before any DM3-lab module compiles. The same workflow passed earlier (run #2, bc05d3a). Classification: blocked before compilation (toolchain/pin mismatch), not evidence against any module, not required for the L10a route. The other workflows were not individually opened and Deuring integration run #25 was classified from the owner's report only; the common cause is inferred, not established. No workflow or Lean file was touched.

## 4. Illustrations added or completed

- Ch 6: Figure 6.3 (supersingular curve, l+1 subgroups, single vertex in characteristic 2) and Figure 6.4 (Frobenius / Verschiebung components, diamond factor, exceptional {1, chi} vs nonexceptional spectrum, "self-adjointness alone does not give the relation"). Both are explicitly conditional schematics: loop multiplicities and the identification with Y_r are not asserted.
- Ch 10: what the two kernel-checked results cover and the one missing link. Ch 43: the Route D chain with the outstanding applicability step marked. Ch 18: map of Part V. Ch 32: observed jet speed against the model's stationary-wave speed (log axis, data from the page). Ch 39: girth vs face count vs beta_1 for the twelve cases of the table.
- Static (JavaScript off) snapshots of the default view for 17 canvas figures: appendix E, Ch 0, 1 (two), 11, 12, 13, 15, 16, 19, 21, 23, 24, 25, 30, 31, 40, 42. The snapshots are PNG renders of the actual canvases.
- Print stylesheet on all pages: light theme, status banners printed, evidence sections (`details`) open on print, controls hidden. A `beforeprint` handler also opens `details` in browsers.
- Layout fixes at 375 px: Ch 2 and Ch 26 widgets, long identifiers in the banner (Ch 10, index).

## 5. Checks performed

- All 72 pages loaded at 375 px with JavaScript on and off: horizontal overflow measured, page errors collected (none). Five pages overflowed (Ch 2, Ch 10, Ch 26, index, errata_phase3); the first four were fixed and re-measured at 375 px. errata_phase3.html still overflows at 375 px (other uncommitted edits in that file) and was not changed.
- The new figures were rendered at 1280 px and 375 px, JavaScript on and off, and the screenshots were inspected; labels that collided (Figure 6.3 and 6.4 text, Ch 39 points) were corrected.
- Internal links and anchors across all pages: 0 broken anchors; relative links to ../book4, ../book6, ../book7 and ../portfolio all exist. External links: the two DM3-lab run pages were opened in a browser; LICENSE-CONTENT, grossi-ops.github.io and creativecommons.org were not fetched.
- Euler_Illustrated.pdf (editorial print edition, 411 pages): title page, author's name, preface, contents, reading guide and notation as front matter; running chapter titles and page numbers; no copyright page, colophon, licence footer, corporate branding, AI attribution or commercial text (text search for these terms returns nothing); verification status gathered in one section ("Formal Verification Status") instead of banners at chapter starts; bibliography, errata, verification register and mathematical attribution kept. Repository licence files and the interactive website are untouched. Earlier version described below: 461 pages from the 72 pages in nav order plus a cover page. Automated check for blank or near-blank pages and a text search for each new figure; the cover, the front matter, the Ch 6, 10, 39 and 43 figure pages and a contact sheet of the first eight pages were inspected visually. **Not every one of the 461 pages was inspected.** Known layout flaws in the PDF: page 92 has an orphaned heading (9.2) and page 100 is nearly blank, both from the existing page-break rules of Ch 9.

## 6. Unresolved

- Mathematics: FullLevelBound is still an explicit hypothesis; Theorem A is conditional on its imports and unrefereed; Route D has not been read by a specialist; E20 stays OPEN in the register with the same-model withdrawal noted; the formal link from SinglePrimeRP to FullLevelBound is not written.
- Citations: Greaves 1976 (Acta Arith. 29, 257-274) has now been read in full from the author's scan and its 15 referencing pages corrected (report: receipts/greaves_1976_verification_report.md; READ, estimates not re-derived; the Chapter 6 claim that it is "the same arithmetic problem" was overstated and is rewritten). The other citations (Deligne-Rapoport, Katz-Mazur, Weil I locators) are not verified against primary sources and remain INVOKED-through-CL as the pages say. UNCHECKED.
- Figures: Ch 29, 33, 34 have no static snapshot, because those files carry another session's uncommitted edits that I did not stage; note_fm_sieves has none either. Several older canvas figures have no axis labels (for example Ch 33 and Ch 40); I did not redraw them. Only the figures added in this edition carry a "Reading the figure / Scope" caption; older figures keep their existing captions. Appendices A-D and the conclusion have no figures.
- Prose layers (question, intuition, statement, evidence and limits) were not restructured chapter by chapter; only the passages named above were rewritten. UNCHECKED.
- The Deuring/other per-module workflow failures: root cause inferred from one sample.
- Items in the working tree that are not mine and were not staged: appC, ch29, ch32 (other hunks), ch33, ch34, errata_phase3, receipts/gs27_scripts.tgz.

## 7. Commits (branch main, local)

9046a58d, 233257c4, f7c564c8, 9dc8706b, 75e5f280, and the later commit adding the stale-status sweep, the Greaves corrections, the editorial PDF and this report (local; the push is blocked from this environment). Earlier local commit e6c62cbd on branch euler-bridge (bridge doc and UNTESTED Lean skeleton) is not on main.
