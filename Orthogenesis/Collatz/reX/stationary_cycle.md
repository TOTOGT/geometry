# Exact stationary-law lift by doubling cycles

**Status:** general hand derivation; exact Python replay at a=1,...,9. Not a new Lean theorem. Source: the public fair affine chain and geometry's existing `NamedPiLawBridge.piLaw_marginal` (actual namespace ShortcutSelection), `piLaw_stp_stationary`, `piLaw_zero_mod_three`, and spectral uniqueness. The finite check by Claude at 06d451552a3b9ae584832f26492cac194e67a9a8 is independently hash-verified.

Let M=3^a, m=3^(a-1), a>=1, and p_a the stationary law. A(y)=y/2 and B(y)=(3y+1)/2 modulo M. Since the reduction of p_a modulo m is p_(a-1), the pushforward under B is q_a(y)=p_(a-1)((2y-1)/3 mod m) when 2y-1 is divisible by 3, and zero otherwise. This follows from the three preimages of B over each admissible image (or the single residue at level zero). A is a permutation; therefore
    2 p_a(y) = p_a(2y mod M) + q_a(y).
For a doubling cycle of length d, iterate the identity:
    p_a(y) = [sum_{j=0}^{d-1} 2^(d-1-j) q_a(2^j y mod M)]/(2^d-1).
The reverse recurrence p_a(2y)=2p_a(y)-q_a(y) computes remaining entries in the same cycle without repeating the weighted sum.

Multiples of 3 have zero mass by the existing stationary-support theorem. The unit orbit has length d=2*3^(a-1); elementary proof: v3(2^(2*3^r)-1)=r+1 by LTE, so order_3^a(2)=2*3^(a-1) (order divides the Euler totient, and reduction mod 3 requires even exponent). Consequently this cycle covers all units. q_a is nonnegative and has positive total mass on that orbit, so each unit has positive mass. This gives an exact description of the support, not merely a zero-mass obstruction.

The Python implementation starts at p0=[1], stores a common integer denominator, constructs each unit cycle, computes one weighted sum, advances via the recurrence, independently checks all stationary equations and the projection to the previous level, and reduces the common denominator. Arithmetic-operation count is O(3^a) per level (big-integer bit costs not constant). No dense linear algebra or floating arithmetic enters the tests. Decimal c_a values are display only.

The tests through a=9 show unique maximum at -1, c9 approximately 1.458667837222, and reduced common denominator exactly 2^(2*3^(a-1))-1 for those levels. Neither the general denominator identity nor the global maximizer claim is proved by these tests. No private enclosure facts used; no Collatz convergence claim.

Next: formalize the cycle identity over the real stationary law and transport the existing marginal theorem to q_a; investigate whether a denominator formula or maximizer comparison admits a structural proof.
