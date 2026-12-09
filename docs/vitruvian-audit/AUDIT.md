# Vitruvian Approximation, Observation 5.3 — audit (revision 2)

Paper: "The Vitruvian Approximation", Zenodo 10.5281/zenodo.19984522 (PDF md5 a780ed4d3cc1f7e841e08197f55909f8). The published record is untouched. Labels: **CERT** = computed with interval arithmetic or exact integers/rationals (script `obs53_exact.py`, output `obs53_exact.out`); **SRC** = read in the paper; **LIT-2nd** = read only in a secondary source (not in the book itself); **UNVERIFIED** = not opened; **HAND** = by hand.

## 1. What was published (SRC)
Definition 5.1: C(p/q) = |p/q − π|·(log p + log q). Observation 5.3, labelled "Classical Result [KHI1964, HW2008]": the minimizers of C over ℚ with bounded denominator are precisely the convergents of π. Lemma B restates it ("q ≤ N"). §7 lists it as "Conjectured". The Lean block ends `theorem G_rat_selects_CF_convergents : True := by trivial`.

## 2. Domain and objective, made precise
The paper states neither. Three facts decide what can be asked:
1. **The degenerate zero (CERT/HAND).** log p + log q = 0 only for p = q = 1, and then C(1/1) = |1 − π|·0 = 0 exactly. Over all positive rationals the global minimum of C is therefore 1/1 for every N, which is not an approximation to π. 1/1 *does* belong to the domain "ℚ, positive, denominator ≤ N" as published; it does not belong to a domain of approximants of π such as [3,4). Every result below excludes it or restricts to [3,4), and says which.
2. **Lowest terms.** For (kp, kq) the value p/q is the same but log(kp)+log(kq) is larger, so a non-reduced representation is never a minimiser. I use reduced fractions; this changes no conclusion.
3. **Which statement.** "Minimizers over q ≤ N" can mean (R1) for each N the minimiser is a convergent; (R2) the set of all such minimisers equals the set of convergents; (R3) every convergent is a minimiser for some N. R1 and R2 are false; R3 holds on the tested range and is not proved.

## 3. Counterexample versus global minimality (CERT)
π enclosed by 60-digit intervals; logs by interval arithmetic; the continued fraction of π is [3; 7, 15, 1, 292, 1, 1, 1, 2, 1, 3, 1] certified from the enclosure.
- **A counterexample needs only one comparison.** C(311/99) ∈ 1.844908×10⁻³ and C(22/7) ∈ 6.369173×10⁻³; intervals are disjoint (width ≪ 10⁻⁵⁰). 22/7 is the best convergent with q ≤ 100, so 311/99 beats every convergent of denominator ≤ 100. Likewise C(103638/32989) = 3.278926×10⁻⁸ < C(355/113) = 2.827569×10⁻⁶. Both are exact statements about explicit rationals, independent of any search.
- **Global minimality is a separate, larger claim.** N = 100, all reduced p/q with 1 ≤ p ≤ 4q and p/q ≠ 1/1 (no window): 311/99 is certified strictly smallest. N = 33101: certified strictly smallest among reduced p/q with p within [qπ−3, qπ+4] (a window, **not** a proof over all p: I did not write the estimate that excludes p outside the window, so global minimality there is checked but not proved). The refutation does not rely on the window.
- Both minimisers are intermediate fractions (exact): 311/99 = (3+14·22)/(1+14·7); 103638/32989 = (333+291·355)/(106+291·113).

## 4. The classical theorem (literature)
- **UNVERIFIED against the books.** I did not obtain Khinchin's *Continued Fractions* or Hardy–Wright Ch. X §10.15. The Hardy–Wright file I could reach is a partial copy ending in Chapter III.
- **LIT-2nd.** Wikipedia's "Diophantine approximation" states, citing Khinchin (1997, pp. 21, 24), Lang (1995, p. 9) and Cassels (1957, pp. 2, 5–8): for best approximation of the *second* kind (minimising |qα − p|) the best approximations are the convergents; for the *first* kind (minimising |α − p/q|) "one has to consider also the semiconvergents". Sikorav (arXiv:1807.06284) uses the same two notions, with the second kind unweighted: ‖qα‖. No source I read weights by log(pq).
- **Consequence.** The classical statement concerns |qα − p| (or, for the first kind, |α − p/q|, where semiconvergents also appear). C is neither, so Observation 5.3 cannot be inferred from it, and the certified counterexamples (both semiconvergents) are consistent with the first-kind literature. The paper's citation does not support the statement as written. Whether the cited sources contain any statement about log-weighted costs is UNVERIFIED (I found none).

## 5. The Lean declaration
`theorem G_rat_selects_CF_convergents : True := by trivial` proves `True`. It references no definition of the file, contains no `sorry` (the "honest sorry" exists only in a comment and in the prose), and a kernel axiom report on it would list no `sorryAx`. It is a placeholder and not a certificate of any mathematical statement. Theorems 3.4 and 3.5 in the same block are genuine statements about `G_rat`; not run here (UNTESTED).

## 6. What is not claimed
No replacement for Observation 5.3 is proposed. Conjecture 5.4 is neither supported nor refuted by anything here; only its Lemma-B target is shown to be false as stated. Observation 4.2 and the dm³ conditions are not audited (see the Disaster Theory register).
