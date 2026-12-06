# Greaves 1976 against Euler Illustrated: verification report

Source: G. Greaves, "On the representation of a number in the form x²+y²+p²+q² where p, q are odd primes", Acta Arithmetica XXIX (1976), pp. 257–274 (received 29.7.1974). Your file aa2934GREAVES.pdf, 10 scanned sheets. The scan also carries the end of Inkeri's preceding paper (p. 256) and the first page of Odlyzko's following paper, which I did not use.

Method: I rendered every sheet at 170 dpi, split it into printed pages and read pp. 257–274 (all 18) from the images. Nothing was taken from text extraction. Evidence labels: READ (read in the primary source), HAND (my own check of an equation chain from the printed formulas), NOT CHECKED. I did not re-derive any estimate. Where I say "checked", I mean internal consistency of the printed formulas, not a re-proof. No book file, Lean file or workflow was changed, and nothing was run. All changes to the book are proposals in §6.

---

## 1. What Greaves proves

**Theorem (p. 258).** Suppose N ≢ 0, 1, 5 (mod 8). Let S(N) be the number of pairs of primes p, q with 1 < p ≤ √(N/2), 1 < q ≤ √(N/2) such that N − p² − q² is representable as x² + y². Then

S(N) > A · N / log^{5/2} N · { 1 + O( loglog N / (log N)^{1/10} ) },

with A > 0 given in (6.1): A = D·B·G·Π₀ / √2. Hence every sufficiently large N in these classes is x² + y² + p² + q² with p, q odd primes.

Points to keep exact:

- The mod 8 condition is the necessary condition. Odd p, q give p² + q² ≡ 2 (mod 8), so N must lie in the five classes {2, 3, 4, 6, 7} mod 8, which is exactly N ≢ 0, 1, 5.
- A is explicit. The constant inside the O-term is not. The author says so (p. 258): "the proof assigns an explicit numerical value to the constant A, but not to the constant implied by the O-symbol. This is because Barban's result rests on Siegel's theorem. Thus it is not possible to deduce how large N must be to guarantee representability."
- This is a lower bound on a count of pairs (p, q). It says nothing about the shape of the prime factorisation of any particular summand beyond "N − p² − q² is a sum of two squares".

## 2. Structure of the proof (READ)

Notation: ϖ is a prime. 𝒜 is the sifted set, 𝒫_z = {ϖ < z, ϖ ≡ 3 mod 4}. The sieve dimension is κ = 1/2 for the lower bound and κ = 3 for the upper bound. K is a divisor of 72 and ℛ_K a set of residue classes mod K.

Strategy (pp. 258–259). Take p, q in suitable classes mod 288, so that N − p² − q² = 2^G 3^h · a with a ≡ 1 (mod 4). Let E be the number of these with no prime factor ϖ ≡ 3 mod 4, ϖ < z. Here z = N^{1/(2v)}.

1. The ½-residue sieve gives a positive lower bound for E.
2. When z > N^{1/3}, an element counted by E is either a sum of two squares or of the form m·q₁·q₂ with all primes of m ≢ 3 (4) and ≤ z, and q₁, q₂ primes ≡ 3 (4) with z < q₁ ≤ q₂. This is where the condition a ≡ 1 (4) from (4.2) matters. I checked the parity argument: the number of prime factors ≡ 3 (4), counted with multiplicity, must be even, and with z > N^{1/3} at most two prime factors exceed z. So the count is 0 or 2.
3. Let E′ be the number of "unwanted survivors" of the form m·q₁·q₂ (a sum of two squares can also have this form only if q₁ = q₂, which is harmless for an upper bound). A Selberg κ = 3 upper bound bounds E′ from above.
4. Then S(N) ≥ E − E′. The parameter z is chosen so that E > E′ with margin.
5. The ranges are z > N^{5/12} (1.2), so N^{5/12} < q₁ ≤ q₂ (1.3) and m < N^{1/6} (1.4). The author notes the methods "become ineffective as z approaches N^{1/3}".

### The ten lemmas

| Lemma | Content (as printed) | Hypotheses | Depends on |
|---|---|---|---|
| 1 (p. 260) | Lower bound for Π(𝒜, 𝒫_z), the number of members of 𝒜 divisible by no ϖ < z in 𝒫. There is f(u) > 0 for u > 1, with a matching upper bound in which f is replaced by F. f and F are given by the Rosser–Iwaniec delay-differential system with F(u) = 2C/√u on (0, 1], f(u) = 0 on [0, 1], C = √(e^{γ₀}/π). In particular √u f(u) = C∫₁^u dt/√(t²−t) for 1 ≤ u ≤ 2. | (A1), (A2), (A3) with κ = ½. Not proved in the paper: it is quoted from Rosser (unpublished) as set out in Iwaniec [7]. | External: Rosser sieve / Iwaniec 1972 |
| 2 (p. 261) | The case of Lemma 1 actually used, for 𝒫_z the primes ≡ 3 (4). Π(𝒜, 𝒫_z) > X/√(log X^α) · D · { Π (1−γ/ϖ)/(1−1/ϖ) } · { ∫₁^u dt/√(t²−t) + O(L/(log X)^{1/10}) } for z = X^{α/u}, 1 ≤ u ≤ 2. D is the constant in (2.4). The upper bound has 2 in place of the integral. | Lemma 1; Mertens-type products for primes ≡ 3 (4) | Lemma 1; Landau's count of integers with no prime factor ≡ 3 (4) |
| 3 (p. 261) | Σ γ(m)/m over m ≤ z with prime factors outside the class 3 (4) equals 4D√(log z) · Π{…} + O(log^{1/4} z). | γ multiplicative with Σ \|γ(ϖ^{μ+1}) − γ(ϖ^μ)\|/ϖ^{μ(1−δ)} = O(1). | Landau's asymptotic for numbers with no prime factor ≡ 3 (4) (Lemma 2 remark), partial summation |
| 4 (p. 262) | Selberg upper bound for κ = 3: Π(𝒜, 𝒫_z) < X F₃(α log X/log z) · Π(1 − γ/ϖ) · {1 + O(L/log z)}, with F₃(u) = 3! e^{3γ₀}/u³. | (A1) and the left sides of (A2), (A3) with κ = 3. | External: Selberg's upper bound sieve |
| 5 (p. 266) | Bounds for the exponential sums S(g, h; K, n, l) = Σ_{u,v} e((gu+hv)/Knl) over solutions of u² + v² ≡ N. (i) ≪ ϖ δ_ϖ(g) δ_ϖ(h) + √ϖ if ϖ ∤ 2N. (ii) the analogous bound if ϖ \| N, ϖ ≠ 2. (iii) a "trivial" bound for prime powers. The proof uses "well known properties of Gauss and Kloosterman sums" and a quadratic Gauss-type sum bounded by √ϖ. | Multiplicativity (3.24) of S over prime powers | Standard Gauss / Kloosterman evaluation; Weil quoted at the start of Case II (p. 265) |
| 6 (p. 267) | Averaged bounds, for n = m·q₁ with q₁ a "large" prime and L < q₁: Σ₁ = Σ_{l ≤ L} μ²(l)/l \|S\| ≪ K m L^{1/2} (AL)^ε and Σ₂ = Σ_{l ≤ L} μ²(l) \|S\| ≪ K m L^{3/2} (AL)^ε, where A = 2mN(g, h)(g² + h²). The author flags: "it will be crucial that the bounds obtained do not depend on q₁". | g² + h² ≠ 0 | Lemma 5 (iii) |
| 7 (p. 267) | For 𝒜_n with n = m q₁, m < Z^{1/3}, Z^{5/6} < q₁, N = 2Z²: (A1) holds for 𝒜_n with α = 1/3. | Lemma 6; Weil/Davenport exponential-sum bound Σ e(gr/Knl) ≪ min{Z, Knl/\|g\|}; ρ(n) ≠ 0 | Lemma 6 (and 5), the ρ, ξ, σ multiplicative functions of §3 |
| 8 (p. 270) | The lower bound for E. For z = X^{α/u}, α = ½, 1 < u < 2, X = B li²(√(N/2)): Π(𝒜, 𝒫_z) > X/√(log X^α) · D Π₀ { ∫₁^u dt/√(t²−t) + O(loglog X/(log X)^{1/10}) }. In terms of N (4.13) this is E > (1/√2) D B Π₀ N/(log N)^{5/2} {∫₁^v dt/√(t²−t) + O(…)}. Π₀ = Π_{ϖ ≡ 3 (4)} (1 − τ(ϖ)/ϖ)/(1 − 1/ϖ) > 0. | (A1) with α = ½ from Case I of §3 (Barban); (A2), (A3) from (4.4), (4.9), (4.10) | Lemma 2 plus (A1)–(A3) for the set (4.1) |
| 9 (p. 272) | Upper bound for P(m, q₁), the number of pairs (p, q) for which the member a of 𝒜 has the form m q₁ q₂ with q₂ > q₁ prime: P(m, q₁) < 2⁶3⁴ B ρ(mq₁)/(mq₁) (φ(K)/K)² N/log³ N { Π (1 − σ/ϖ)/(1 − 1/ϖ)³ }{1 + O(loglog N/log N)}. | q₁ prime, q₁ > N^{5/12}; the sets 𝒜_n of (5.1); property (A1) with α = 1/3 | Lemma 4 (κ = 3), Lemma 7 for (A1) |
| 10 (p. 273) | The bound for E′. For N^{5/12} < z < N^{1/2}: E′ < C D Π₀ N/log³ N · log^{1/2}(N/z²) · log(log N/(2 log z)) · {1 + O(loglog N/log N)}, with C = 2^{10} 3⁴ B (φ(K)/K)². | Conditions (i), (ii) on survivors above | Lemma 9 summed over m, q₁; Lemma 3 for Σ(y) (5.8); H = 2⁴ (5.9); ρ(q₁) = O(1) from (3.10) (Jacobsthal) |

The author remarks that the value of C in Lemma 10 "is not important" and that Brun's method would suffice for it, so Selberg is a convenience.

### Dependency graph (reading from the printed cross-references)

```
Rosser/Iwaniec ½-sieve (Iwaniec [7]) ──► Lemma 1 ──► Lemma 2 ──┐
Landau, Mertens products ──────────────────────────────────────┤
Landau ──► Lemma 3 ────────────────────────────────────────────┤
                                                                ├──► Lemma 8 (E, lower bound)
Case I of §3:  (A1) with α = ½  ◄── Barban mean value [1],[3] ──┤        needs (A2),(A3) from §4
               (Siegel's theorem inside Barban)                  │        (4.4), (4.9), (4.10)
                                                                 │
Gauss/Kloosterman sums, Weil ─► Lemma 5 ─► Lemma 6 ─► Lemma 7 ──┼──► (A1), α = 1/3, for 𝒜_n
Selberg κ = 3 ────────► Lemma 4 ─────────────────────────────────┤
                                                                 └──► Lemma 9 (P(m, q₁)) ─► Lemma 10 (E′)
                                    Lemma 3 (Σ(y) = H D √log y) ──────────┘
Lemma 8 and Lemma 10 ─► §6: S(N) ≥ E − E′, choice of v ∈ [1, 6/5), A = D B G Π₀/√2 > 0
```

## 3. The six items you asked about

**1. The half-dimensional sieve.** Greaves sifts N − p² − q² by the primes ≡ 3 (4) below z. These are about half of all primes, so the sifting set has dimension κ = ½ in the "½-residue sieve" sense. The paper is explicit that this sieve gives a *lower* bound for numbers that are sums of two squares and lie in a sequence, while "the 1-residue sieve has not yet been successfully used to establish the existence of primes in any sequence at all". The method is Rosser's unpublished ½-residue sieve, taken from Iwaniec's 1972 account (his Acta Arith. 21 paper, pp. 203–234), not a sieve developed here. Lemma 1 is quoted, not proved. READ.

**2. Barban's mean-value theorem.** It enters in Case I (p. 264), through the author's earlier Bull. London Math. Soc. 6 (1974) paper [5]. The inequality used is Σ_{l ≤ Y/log^β Y} μ²(l) |η₁(X, l)| ≤ li²Y/(log Y)^δ. It controls the error term in the prime number theorem for arithmetic progressions, squared and averaged over the modulus, and yields (A1) with α = ½. It rests on Barban 1963 and Davenport–Halberstam 1966 (the paper says Barban's theorem was "re-discovered shortly afterwards" by them). READ.

**3. Siegel's theorem and the ineffective threshold.** Stated on p. 258: Barban's result rests on Siegel's theorem, so the constant in the O-term cannot be made explicit and no threshold for N can be deduced. I did not find any other source of ineffectivity: Lemma 7 and the Kloosterman estimates are effective, and the sieve lemmas carry explicit shapes. READ. So the "ineffective for large n" label the book uses is correct for Greaves, and it has a precise cause.

**4. The Kloosterman-sum estimates.** Case II of §3 (pp. 264–268) controls the exponential sum along the circle u² + v² ≡ N (mod Kn l) needed for (A1) on the sets 𝒜_n. The text says "We quote results on the Kloosterman sum due to Weil, although earlier estimates due to Davenport [2] would also be more than sufficient". Lemma 5 gives the √ϖ-type saving, Lemma 6 averages over l with a bound independent of q₁, and Lemma 7 combines them to get (A1) with α = 1/3 under m < Z^{1/3}, Z^{5/6} < q₁. I read the statements and the proof outline; I did not re-derive the Gauss-sum evaluations in Lemma 5. This is the only place where something of Weil type enters, and it is a one-variable exponential-sum bound.

**5. The lower bound E and the upper bound E′.** E is Lemma 8 (4.13)–(4.14) and E′ is Lemma 10. I checked that the bookkeeping fits: Lemma 10's N/log³N · log^{1/2}(N/z²) · log(log N/(2 log z)) with z = N^{1/(2v)} becomes N/(log N)^{5/2} · √(1 − 1/v) · log v, which is what §6 prints. I also checked that z > N^{5/12} corresponds to v < 6/5 and that Z^{5/6} ≈ N^{5/12} and m < Z^{1/3} ≈ N^{1/6}, so (1.2)–(1.4) are consistent with Lemma 7's hypotheses. The ranges are the printed ones; the author says the method fails as z approaches N^{1/3}, which is why z is held above N^{5/12}.

**6. The final positivity argument (§6, p. 274).** From the two bounds, S(N) ≥ E − E′ > (D B Π₀/√2)(N/(log N)^{5/2}) · g(v), where g(v) = ∫₁^v dt/√(t²−t) − (C√2/B) log v √(1 − 1/v). Choosing v in [1, 6/5) to maximise g gives a maximum G > 0, because for v > 1 the integral is 2√(v−1) + O((v−1)^{3/2}) while the subtracted term is O((v−1)^{3/2}) (log v ≈ v − 1 and √(1−1/v) ≈ √(v−1)). So A = D B G Π₀/√2, and A > 0 follows from D > 0 (2.4), B > 0 (4.6), Π₀ > 0 (4.12) and G > 0. The positivity of Π₀ in turn rests on τ(ϖ) < ϖ (4.4), established by hand in §4 for ϖ > 3 using 5² − 1² = 24 and 7² − 1² = 48, and for ϖ = 3 by the class of N mod 3. "The author notes A can be enlarged": he points to the remark at the end of §3, i.e. a better exponent than α = 1/3 in Lemma 7. READ, HAND for the bookkeeping.

## 4. Greaves's representation theorem versus Euler's 1747 theorem

| | Greaves 1976 | Euler 1747 (as in the book) |
|---|---|---|
| Statement | N = x² + y² + p² + q², p, q odd primes, for all large N in five classes mod 8 | n ≡ 2 (mod 4) is a + b with all prime factors of a and of b ≡ 1 (mod 4) |
| Quantity counted | pairs of primes (p, q) with N − p² − q² a sum of two squares | decompositions of n into two summands of a restricted shape |
| Constraint on the summands | N − p² − q² only needs to be a sum of two squares (prime factors ≡ 3 (4) allowed to even powers) | every prime factor of each summand ≡ 1 (4), a much sparser set (density ≍ 1/√log) |
| Effectivity | ineffective constant (Siegel through Barban) | the book's classical route is effective once Theorem A is granted: n ≥ 64⁴ analytic, n < 64⁴ finite |
| Mechanism | ½-residue lower sieve + κ = 3 upper sieve, levels from Barban and Weil/Kloosterman | the book: Hurwitz quaternions, the supersingular Hecke graph Y_r in characteristic 2, spectral bound |

So Greaves's theorem is not Euler's theorem and does not imply it as printed. The paper does not mention Euler's problem or numbers with all prime factors ≡ 1 (4). Whether and how D–E 2019 derive Euler's statement for large n from Greaves's argument or result is a claim of D–E, which I did not re-read in this pass. The book attributes the derivation to D–E and I leave it that way.

## 5. What is shared with HHKK and what is not

I compared with the book's own account of HHKK and Theorem A; I did not re-read HHKK itself in this pass.

Shared (structural, not a shared invariant):

- Both are sieves attached to sums of squares, with the primes ≡ 3 (mod 4) as the obstruction. In Greaves they are the sifting set; the survivors are controlled by the parity of their count (a ≡ 1 (4)). That is the same arithmetic reason Euler's problem is about primes ≡ 1 (4).
- Both separate an analytic range from a hard tail where the sieve loses control and handle the tail by a separate count (Greaves's E′; HHKK's large-prime part).
- Both need equidistribution of a quadratic form's values in residue classes to moduli that reach a power of the size of the input: Barban-type averages plus exponential sums in Greaves, the Hecke-graph spectral bound in the book's route.

Different (as far as I can tell from the primary source and the book):

- Greaves treats a two-parameter family N − p² − q² with p, q *prime*, and needs only a positive count of survivors. The book's sieve acts on r₂-type sums along the progression n − p²t.
- Greaves needs only that distribution holds on average over the modulus l ≤ Z/log^β Z (Barban). The book's spectral argument gives a pointwise bound for each p up to about √n, with explicit constants.
- The inputs differ in kind: Siegel/Barban plus Weil-type one-variable exponential sums in Greaves; Jacquet–Langlands, Deligne's Ramanujan–Petersson bound and Codogni–Lido on a supersingular isogeny graph in the book.
- Effectivity: Greaves is inherently ineffective. The book's route is explicit, conditional on its imports.

Nothing in the paper licenses the statement that Greaves's sieve argument replaces the HHKK spectral argument. His estimate is an average over l; the book's Proposition P needs a pointwise-in-p bound. I make no claim beyond that comparison.

## 6. Greaves in the book: each reference checked, proposed corrections

I found Greaves in 15 of the 72 pages. Nothing was changed. Proposed wording only.

| Where | What it says now | Verified against the paper | Proposed change |
|---|---|---|---|
| appA (bibliography table, A.5), index.html bibliography | 1976 paper: read "no"; "no local copy"; listed as invoked by D–E 2019; A.5 "What was not read" names "Greaves 1976" | The citation (title, Acta Arith. 29, 257–274) is exact | Mark as READ in full (pp. 257–274, scan, page images), with the date and the caveat that the proofs were read at the level of statements and bookkeeping, not re-derived |
| appA, index.html, Ch 9 table row ("ineffective for large n by Dietmann–Elsholtz 2019 using Greaves 1976") | attributes the large-n result to D–E using Greaves | Greaves's own theorem is x² + y² + p² + q². Ineffectivity is confirmed and its cause identified (Siegel via Barban) | Keep the attribution to D–E. Add that Greaves's theorem is a different statement and that the derivation of Euler's statement is D–E's, not re-checked here |
| ch6 §5.4, "Controlling r₂ on average along the progression n − p²t is the same arithmetic problem as Greaves 1976 (x²+y²+p²+q²), which D–E 2019 use ineffectively" | claims the same problem | **Overstated.** Greaves counts pairs of primes p, q with N − p² − q² a sum of two squares via a ½-dimensional lower sieve and an averaged Barban-type level. He does not bound r₂ along n − p²t. The relation is "same family of questions (sums of two squares along quadratic progressions in primes)", not "same problem" | Replace by: "related in subject (sums of two squares along n − p² − q²) but treated there by a ½-dimensional sieve with a level of distribution from Barban's theorem, hence ineffectively; Greaves does not bound r₂ along n − p²t" |
| note_quadric §7 ("What the 1976 theorem states, its method and whether it is effective are therefore unknown to me"; "our sum Σp r₂(n − p²N) is of the same type as the representation count with a prime p") | says contents unknown, and calls our sum "of the same type" | Contents now known (§1–2 above). Greaves explicitly says the x² + y² + p problem (1.1) needs Bombieri's theorem and that adapting Hooley's method to his problem "is likely to involve serious difficulties", so he treats a different problem | Rewrite §7 from the paper: statement, method, ineffectivity, and the distinction from 1.1 and from our sum |
| note_dietmann_elsholtz (open question on weaker input than Ramanujan–Petersson: "goes through Greaves's theorem (Iwaniec's half-dimensional sieve)…") | method named | The sieve is Rosser's ½-residue sieve as set out in Iwaniec [7]; the level of distribution is Barban's mean-value theorem with Weil/Davenport exponential-sum bounds | Name them exactly. The open question stays open. Note that the paper's level of distribution is on average over the modulus, which is a weaker kind of input than the pointwise bound the book would need |
| note_sieve, note_spectral, note_automorphic, note_ramified, note_power_free ("not obtained"; "download did not open"; "save it to Downloads") | statements that the 1976 file is unavailable | Now stale | Change to read, as above. The Greaves 1992 paper and the 2001 monograph stay "not read" |
| note_power_free, "Two different Greaves papers … must not be confused" | distinguishes 1976 from 1992 | Correct. Nothing in the 1976 paper concerns power-free values of binary forms | Keep. The table row for 1976 changes from "not obtained" to "read" |
| note_l_local, note_m_cm, note_n_spectral, note_o_ramified (open-obligation lists: "Greaves 1976 … remain open") | an open item | The file is now read | Remove the item from those lists or change to "read; see report" |
| ch1 ("Not read by us: … Greaves …") | listed as unread | Now read | Update to read for the 1976 paper |

## 7. Limits of this report

- I read the 1976 paper in full but did not re-derive its estimates. The checks in §3 are of the printed formula chain.
- The scan is legible, but some exponents are in small print. The ones I rely on (5/12, 1/6, 1/3, 5/6, 6/5, 1/10, 5/2) agree with each other across independent places in the paper, so a misread would show up as an inconsistency.
- D–E 2019, the book's HHKK account, and Iwaniec 1972 were not re-read for this report.
- The comparison in §5 is of statements and inputs only. It is not a proof that the two methods cannot be combined.

## 8. What I need from you

Approval, per your instruction, before I change any file. The proposals in §6 are text corrections only and would not touch Lean, L9, L10, workflows, or licensing.
