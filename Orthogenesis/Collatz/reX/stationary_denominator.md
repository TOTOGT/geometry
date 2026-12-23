# Stationary tower denominator: divisibility and exact cancellation criterion

**Status:** general hand proof, exact computational replay through level 10. The companion `StationaryCycle.lean` is a candidate for two generic recurrence lemmas, pending separate geometry kernel replay; it does not formalize the denominator theorem. No private enclosure hypotheses or Collatz convergence are assumed.

Let d_a=2*3^(a-1), D_a=2^d_a-1 for a>=1, and D_0=1. Let p_a denote the unique stationary probability of the fair affine chain modulo 3^a. We use the existing public marginal consistency and zero mass on multiples of 3. The previous cycle note proves that for any unit y,

  D_a p_a(y) = sum_{j=0}^{d_a-1} 2^(d_a-1-j) q_a(2^j y),

where q_a is the pushforward by B, given by p_(a-1)((2y-1)/3 modulo 3^(a-1)) if 2y=1 mod 3, otherwise zero. Arguments in q are reduced modulo 3^a. The doubling order is d_a. The equality follows by iterating 2p_a(y)=p_a(2y)+q_a(y).

## Theorem (hand proof): D_a p_a(y) is an integer for every a>=1 and y.

Base a=1: p_0=1, so q_1 is integer-valued, and the displayed identity applies. Nonunits have zero mass.

Inductive step a>=2. Put d=d_(a-1), D=D_(a-1), so d_a=3d. By induction Q(z)=D q_a(z) is integral. The numerator S(y)=sum_{j<3d} 2^(3d-1-j) Q(2^j y) satisfies D_a p_a(y)=S(y)/D. We show S(y)=0 mod D.

Since 2^d=1 mod D, group the sum by j modulo d:
  S(y) = sum_{j<d} 2^(d-1-j) [sum_{r=0}^2 Q(2^(j+rd) y)] (mod D).

For fixed j, the three unit residues modulo 3^a in brackets are precisely all three lifts of 2^j y mod 3^(a-1): the order modulo 3^a is 3d, while modulo 3^(a-1) it is d. If 2(2^j y)-1 is not divisible by 3 they contribute zero. Otherwise subtract 1 and divide 2z-1 by 3: the three parent arguments are precisely the three lifts modulo 3^(a-1) of (2*2^j y-1)/3 modulo 3^(a-2). Marginal consistency gives sum_r q_a(2^(j+rd)y)=q_(a-1)(2^j y mod 3^(a-1)). Therefore the right side of the congruence equals
  D * sum_{j<d} 2^(d-1-j) q_(a-1)(2^j y mod 3^(a-1))
  = D * D * p_(a-1)(y mod 3^(a-1)).
By induction the final number is an integer multiple of D. Hence D divides S, completing the proof.

This proves that the common denominator in lowest terms **divides** D_a, not that it equals D_a.

## Exact cancellation criterion

Write N_a(y)=D_a p_a(y) and C_a=D_a/D_(a-1). The stationary equation becomes
  N_a(2y)=2N_a(y)-C_a N_(a-1)((2y-1)/3)
on admissible y, with the second term zero otherwise. Suppose the previous common denominator is exactly D_(a-1). Let g=gcd(D_a, all N_a(y)). The projection sums are C_a N_(a-1)(z), so g divides every such product and D_a=C_a D_(a-1). Since gcd(D_(a-1), all N_(a-1))=1, Bezout gives g | C_a. Conversely any divisor of gcd(C_a,N_a(1)) divides all the N_a on the unit cycle, by the recurrence modulo C_a; it divides the zero nonunit numerators too. Thus
  g = gcd(C_a,N_a(1)).
This reduces the exact-denominator conjecture inductively to one integer gcd per level. It is not a proof that this gcd is always one.

## Exact tests
`stationary_denominator.py` maintains the proven denominator upper bound rather than a product of denominators, checks the divisibility of S by D before division, then uses the integer cycle recurrence. Every stationarity equation, marginal equation, nonnegativity, mass and full unit support is checked. Through a=10 (59049 residues), the cancellation factor is 1, the maximum occurs uniquely at -1, and N_a(1) mod 3=2 for 2<=a<=10. These last statements are finite observations, not general theorems.

Next: formalize the modular grouping and three-lift identity; seek a structural nonvanishing proof of gcd(C_a,N_a(1))=1 or a counterexample. For sharpness and folded rank, Claude has a separate lane.
