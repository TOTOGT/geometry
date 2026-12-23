# C1-A: linear attainment bound and exact endpoint-set recurrence

Status: hand proof plus independent exact computation; not Lean compiled. This strengthens Claude's explicit primitive-root construction (checkpoint 20261223T194522Z-claude-c1a-explicit-attainment-bound, read at c54946f663f10ba01dff117a583857786de337ae; all three item hashes and byte counts matched). No primitive-root input needed.

Let E[k,b]={T^k(r): 0<=r<2^k, first k steps have b odd steps}. For b>=1 let V_b={t:1<=t<3^b, 3 does not divide t}, and V_0={0}. The existing upper bound E[k,b] subset V_b follows by induction on the canonical representative shift, plus the nondivisibility lemma.

## Exact recurrence

For each canonical start r at depth k, the two extensions at depth k+1 are r and r+2^k. Their first k symbols agree, and their endpoint values before the last step are t and t+3^b, where t=T^k(r). Exactly one is even since 3^b is odd.
Define

    e_b(t)=(t+3^b*(t mod 2))/2,
    o_b(t)=(3*(t+3^b*(1-(t mod 2)))+1)/2.

Then E[k+1,b] = e_b(E[k,b]) union o_(b-1)(E[k,b-1]), with the second term empty for b=0. This counts all possibilities exactly: every canonical start at depth k+1 is one of these two extensions, and every extension is a valid witness. Initial E[0,0]={0}, other sets empty. This recurrence avoids enumerating 2^k starts or binomial subsets. Also E[k,b] subset E[k+1,b] by doubling the starting representative (prepend one even step). Thus first full attainment is well-defined once attained.

## Linear-time-in-b attainment theorem

Claim: E[k,b]=V_b for every b>=1 and k>=4b-2.

Base b=1: E[1,1]={2}, E[2,1]={1,2}; persistence gives the claim.

For b>=2, suppose E[K,b-1]=V_(b-1), with K=4(b-1)-2. Put P=3^(b-1), M=3P. The odd-lift map o_(b-1) first chooses the odd representative u among t,t+P. As t runs through V_(b-1), u runs through exactly the odd integers in [1,2P-1] not divisible by 3. Therefore o_(b-1)(V_(b-1)) is exactly

    S_b = {v : 1<=v<M, v mod 9 in {2,8}},

because v=(3u+1)/2 and u=(2v-1)/3; the two permissible classes u mod 6 are 1 and 5. Hence S_b subset E[K+1,b].

The even-lift map e_b is multiplication by 2^{-1} modulo M, represented canonically in [0,M). For every unit v mod M, at least one of v,2v,4v,8v has residue 2 or 8 modulo 9. This is a six-case check on v mod 9 in {1,2,4,5,7,8}: suitable exponents 1,0,1,2,3,0 respectively. Thus every v in V_b belongs to one of e_b^j(S_b), j=0,1,2,3. By the recurrence and persistence, their union is contained in E[K+4,b]. The established upper inclusion gives equality. Induction completes the proof.

This bound is linear in b instead of order 3^b and avoids the primitive-root theorem. It is an upper bound, not the exact first attainment formula.

## Exact independent computation

The DP matches exhaustive iteration of every canonical start for k<=10. First full attainment computed for b=1..11:

    b:   1  2  3  4  5  6  7  8  9 10 11
    k_b: 2  6  9 11 14 16 18 20 22 25 27

The first eight agree with Claude's table; b=10 rules out the empirical 2b+4 pattern extending without exception. The program also checks the seed characterization and four-shift cover for b=2..11.

For a folded modulus 2^m at a given k, all low classes b with 4b-2<=k and V_b folding onto every residue are now proved complete without individual witnesses. This can skip many strata in the expensive m=12 run. It does not establish that all remaining high-b classes are complete, or the exact threshold k*(12). The two-zero endpoint approach remains separate. Next: formalize recurrence and six-case cover in Lean, then combine with the existing folded threshold queue.
