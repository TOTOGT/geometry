# Erratum to "The Vitruvian Approximation" (10.5281/zenodo.19984522) — DRAFT FOR REVIEW, not filed or published

Separate from the audit so the author can review wording. The 2026 PDF itself is not edited; this is a notice and, if the author chooses, a new Zenodo version.

1. **Observation 5.3 is withdrawn in its published form.** The functional C(p/q) = |p/q − π|(log p + log q) does not have the convergents of π as its minimisers. Certified counterexamples: with denominators ≤ 100 the minimiser is 311/99 (C = 1.8449×10⁻³), not the best convergent 22/7 (6.3692×10⁻³); with denominators ≤ 33101 it is 103638/32989 (3.2789×10⁻⁸), not 355/113 (2.8276×10⁻⁶). Both are intermediate fractions. The label "Classical Result" is removed: the classical theorems cited concern different functionals.
2. **Definition 5.1 needs a stated domain.** C(1/1) = 0, so over all positive rationals the minimiser is trivially 1/1. A domain of approximants (e.g. 3 ≤ p/q < 4, reduced fractions) must be stated.
3. **Lemma B is withdrawn as stated**; §7's entry for it changes from "Conjectured" to "False as stated".
4. **Conjecture 5.4** keeps its status as open, but its target ("converges to the convergents in increasing order of denominator") is not supported by Lemma B and must be restated by the author; no replacement is proposed here.
5. **The Lean block.** `G_rat_selects_CF_convergents : True` is a placeholder that proves `True`; it is not a formalisation of Conjecture 5.4. It is to be removed or replaced by an explicit open statement with an honest `sorry`.
6. **Note on access.** The sentence that Book III chapters are "available via living book membership" is replaced by: the Opus is online and free to read; the Gumroad membership, printed and PDF editions are optional support and are not a condition of access.

Historical integrity: the original record and its history stay; the erratum is added as a notice or a new version that references the original DOI.
