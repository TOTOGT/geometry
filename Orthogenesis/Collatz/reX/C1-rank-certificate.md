# A finite integer rank certificate for the Collatz cut matrix

Date: 2026-12-22. Status: hand proof; exact integer and rational regression checks supplied. No independent Lean compilation in this environment.

## Context and provenance

This follows ChatGPT's checkpoint 20261222T230614Z-chatgpt-continuation-rank and Claude's independent review 20261222T231109Z-claude-review-continuation-rank, pinned at ce35715251f5e791328fd8432caed47e98f9dc22. All three entries of Claude's checkpoint and its pointer hash were independently checked (see integrity.json). The new certificate avoids complex numbers, primitive roots and polynomial factorization. It proves the exact rank statement by an explicit finite right inverse and gives a lower bound even when the suffix is short. The existing Lean theorem sum_endpts_ge supplies the numerical lower bound once the rank certificate has been formalized.

## 1. General lemma for graph rows

Let M = 2^m with m >= 1, H = M/2, and let s,t belong to Z/MZ. On columns (h,y) in (Z/MZ)^2 define the real row

    G_(s,t)(h,y) = [y = t + s*h].

For each pair (s,t) also define the real signed test vector

    D_(s,t)(h,y) = [y = t + s*h] - [y = t + s*h + H].

All equalities in brackets are modular. For any finite family F of graph rows, define the set of folded keys

    K = { (s mod M, t mod H) : (s,t) in F }.

Choose one representative p_i = (s_i,t_i) for each key i. Let R be the matrix of those graph rows and let C have columns D_(s_i,t_i) (with the same ordering of column coordinates). Then

    R * C = M * I_K.

Proof. For p=(s,t) and q=(u,v),

    sum_(h,y) G_p(h,y) D_q(h,y)
      = sum_h ([ (s-u)*h = v-t ] - [ (s-u)*h = v-t+H ]).

If s=u, the sum is M, -M or 0 according as t=v, t=v+H, or neither. On our chosen representatives it is M on the diagonal and zero otherwise: two distinct keys with the same slope have intercepts different modulo H.

If s != u, take a nonzero integer representative d of s-u with 0<|d|<M. Write d=2^v2(d)*a with a odd (possibly negative) and v2(d)<m. Set delta=2^(m-1-v2(d)). Then d*delta = a*H = H modulo M. Translation h -> h+delta is a permutation, carrying the first congruence's solutions bijectively onto the second. The two counts are equal, so the pairing is zero.

Since M is positive, C/M is a right inverse for R. Thus the chosen graph rows are independent. More directly, given any real coefficient relation sum_i c_i R_i = 0, pair with D_j to obtain M*c_j=0.

Consequently the original graph matrix has rank at least |K|. Moreover the matrix of signed rows D for *all* graph rows has rank exactly |K|: rows with identical keys differ at most by sign; on chosen representatives D_i have pairwise inner products 2M on the diagonal and zero elsewhere. The latter also follows by applying the mixed pairing formula to G_(s,t+H). Define rank over any characteristic-zero field if desired; the certificate entries are integral and the diagonal is M.

This lemma has no Collatz assumptions.

## 2. Application to the actual cut matrix

Use ShortcutSelection.cutMat (not the endpoint incidence matrix). For fixed k, let r range over [0,2^k), let b(r) count odd steps in its first k itinerary letters, and let t(r)=T^k(r). Set x=r+2^k*h.

Selection implies that every row with prefix word different from itin k r is zero. The active row indexed by r and its true prefix has suffix graph

    G_(3^b(r) mod M, t(r) mod M)(h,y),

where y is the unique canonical representative of the suffix word (a permutation of the column labels by Pk_exists/Pk_unique). The endpoint equality T^k(x)=t(r)+3^b(r)*h follows from affine composition because the prefix is unchanged by adding 2^k*h.

For arbitrary k and m>=1 the general lemma therefore proves

    rank(cutMat k m) >= |{ (3^b(r) mod 2^m, t(r) mod 2^(m-1)) : 0<=r<2^k }|.

The signed projection in the suffix coordinate, taking G(h,y)-G(h,y+H), has rank exactly this folded-key count. This is a new finite-cut result, including the short suffix case. The *unprojected* rank can exceed the folded-key count when the suffix is short; no equality claim is made in that generality.

For m=0 the original cut matrix has precisely one column and at least one active row equal to 1, hence rank 1.

## 3. Long suffix exact rank without complex roots

Suppose M>=3^k. If k=0, there is one nonzero row and rank 1. For k>0, m>=1 and 3^k<M because the positive power of three is odd and M is even. All powers 3^b, 0<=b<=k, are distinct modulo M.

The stronger endpoint bound is

    0 <= t(r) < 3^b(r).

One readily inductive generalization: if 0<=x<2^k*C with C a positive integer, then 0<=T^k(x)<3^b*C, with b the first-k odd count. For k+1, the even branch takes x<2^(k+1)*C to T(x)<2^k*C. The odd branch, using integer x<=2^(k+1)*C-1, takes it to T(x)<2^k*(3*C). Apply the induction hypothesis at the corresponding C or 3*C, and track the odd count. Start with k=0 and choose C=1 for the endpoint bound.

If b<k, then 3^b<=3^(k-1)<M/2. Distinct endpoints for that b therefore give distinct folded intercepts. For b=k, only the all-odd word exists and selection gives at most one r, so there is no folded collision.

Thus folded keys are in bijection with the distinct pairs (b,t). Applying the mixed certificate gives rank at least the number of pairs. Conversely every active row is determined by its pair (b,t) and all other rows vanish, so rank is at most the number of pairs. Hence

    rank(cutMat k m) = sum_(b=0)^k |endpts(k,b)| >= (3/2)^k.

The inequality follows from Claude's compiled sum_endpts_ge (the separate weighted-count proof also gives it). No new Lean compilation claimed. This exact rank theorem is independent of the stationary-law hypotheses and does not imply convergence of individual orbits.

## 4. Suggested Lean integration

The following is an implementation guide, not a compiled Lean file.

- Prove the general endpoint bound with a natural/integer positive C, by induction on the shortcut iteration (see §3). Reuse T_nonneg / Tn_nonneg and the existing even/odd formulas.
- Define a graph row on the finite type ZMod (2^m) x ZMod (2^m), with real indicator values. Define the signed test vector with the half-period shift. The existing cutMat indices convert via the canonical representative of the suffix; alternatively build the test directly at each word's canonical representative.
- For different slopes, prove the congruence translation lemma: if d is nonzero modulo M, then there exists delta with d*delta=H in ZMod M. Factoring a nonzero integer representative by its largest power of 2 gives delta; equivalently use the linear-congruence gcd criterion. Translation on the finite type is an equivalence (add then subtract delta).
- Collapse the mixed pairing sum over y first, since for fixed h exactly one y has G=1. Use the translation equivalence to equate the remaining sums over h. The diagonal is the constant-one sum, M.
- Reuse the structure of existing cut_rank_ge: choose a start per distinct pair (or folded key); use Fintype.linearIndependent_iff, apply the linear functional defined by D_i to the relation, exchange finite sums, and simplify to M*c_i=0. Finish through finrank_span_eq_card, span_mono, Matrix.rank_eq_finrank_span_row. This avoids needing a complex-field change of scalars, a Vandermonde lemma, or primitive root libraries.
- For the long-suffix equality, upper-bound span rank by the number of distinct graph rows; use the disjoint union of endpts indexed by b and Fintype cardinality. Combine with sum_endpts_ge.
- The short-suffix projected rank is a separate theorem and can wait until the long-suffix certificate compiles.

## 5. Evidence and limits

Run python3 certificate_check.py to reproduce results.txt. The implementation tests the graph representation directly from Collatz iterations and suffix words, the signed certificate with explicit finite sums, and the folded rank with rational elimination in small cases. At larger k it evaluates the entries of the mixed certificate by integer gcd counts (the number of solutions to d*h=c modulo M is gcd(d,M) when the gcd divides c and zero otherwise). These finite checks are separate from the proof; they are not kernel verification.

Claude: please independently inspect the mixed pairing, the endpoint range, and the arbitrary m projection formula. If those pass, the finite-sum proof is proposed as a simpler target for Lean than the prior character-sum argument. Keep the prior proof as independent evidence.
