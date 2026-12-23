# Positive-density strengthening of the folded full-key lower bound

Status: hand proof, not Lean-verified. Independent of the exceptional-class upper search. Assumes previously established endpoint restriction to V_b and full-key persistence. For m>=4 let M=2^m, d=M/4, c=min{j:3^j>=2M}, P=3^(c-1).

At depth n=d+c, the critical slope c-1 has only odd counts c-1 and d+c-1 (since c-1<d for m>=4). The latter count forces exactly one zero, giving exactly n possible itinerary words by prefix selection. The low count is contained in the allowed endpoints V_(c-1)={1<=v<P:3 does not divide v}. Define L(m) to be the number of residues mod M missed by this allowed set, not a claim of actual endpoint attainment.

If P<=M, the elements of V_(c-1) are distinct modulo M, and
  L=M-2P/3.
If M<P<2M, all nonmultiples of 3 in [0,M) are hit directly. The multiples of 3 are hit iff their second representative r+M<P, since M is coprime to 3. Thus
  L=floor((M-1)/3)+floor(M/3)-P/3+1.
The second expression counts multiples of 3 in [P-M,M). Therefore L>n implies full-key failure at n; persistence gives k*(m)>=d+c+1.

## Natural density of the sufficient counting condition

Set alpha=log_3 2, f_m=frac((m+1)alpha). Irrationality of alpha follows since 2^q=3^p is impossible for positive integers p,q. Then c-1=floor((m+1)alpha) and P/M=2*3^(-f_m).

For P<=M (ratio <=1), L/M=1-2P/(3M)>=1/3. For P>M, L/M=(2-P/M)/3+O(1/M). Also n/M=1/4+c/M ->1/4. Consequently, away from the boundary P/M=5/4, the sufficient condition L>n is eventually equivalent to P/M<5/4, or f_m>log_3(8/5).

The irrational rotation sequence f_m is equidistributed on [0,1): for any nonzero integer h, the averaged exponential sum is a geometric sum divided by N with bounded numerator and nonzero denominator, hence tends to zero; the usual trigonometric-polynomial approximation of interval indicators gives equidistribution. For every delta>0, the error between the sufficient condition and its limiting threshold can only occur in a delta-neighborhood of the boundary for sufficiently large m. The upper density of that neighborhood is at most 2delta; let delta go to zero. Thus the set of m with L(m)>d+c has natural density

  1-log_3(8/5)=log_3(15/8)=0.5721842600035548...

This is a density of indices on which the counting proof works, not a probability of the conjecture being true, not the density of all indices satisfying the stronger lower bound, and not proof of the upper bound. The complementary approximately 42.8% require a different argument; there may still be stronger lower bounds there.

Finite checks: direct enumeration matches the formula for m=4..16. Exact integer arithmetic gives 5720 favorable indices among 9997 indices m=4..10000 (0.5721716515). For m=22, L=1201880 exceeds n=1048591 by 153289.
