# Exact 3-primary part of the stationary denominator

**Status:** elementary hand proof, no new Lean verification. A generic finite-sum algebra lemma has been added as a Lean candidate.

Let M=3^a for a>=1, and p a rational stationary law of the fair affine chain on Z/M. Let D>0 be ANY integer common denominator, so n(x)=D p(x) is integral and sum_x n(x)=D. Reduce the integers to the ring R=Z/M. Write h=2^(-1) in R and S=sum_x n(x)*x in R.

Stationarity after scaling by D is the integer equality 2 n(z)=sum of n(x) over the two branch preimages of z (with multiplicity). Multiply each equation by z and sum, then reduce modulo M. Equivalently use the observable x with values in R. The result is

  2 S = sum_x n(x)*(A(x)+B(x))
      = sum_x n(x)*h*(4x+1)
      = 2 S + h D.

The last equality uses 2h=1. Cancelling and multiplying by 2 yields D=0 in R. Thus M divides D as an integer. This applies to the reduced common denominator, not just to the explicit upper bound.

Combine with the preceding hand theorem: the reduced common denominator Dmin divides D_a=2^(2*3^(a-1))-1. LTE gives v3(D_a)=a. Since 3^a divides Dmin, **v3(Dmin)=a exactly**. In particular no factor of 3 can cancel out of D_a at any level. The possible leftover cancellation is entirely prime-to-3.

This also implies N_a(1) is not divisible by 3 for every a>=1: the integer recurrence on the unit cycle shows N_a(2y)=2N_a(y) modulo 3, since C_a=D_a/D_(a-1) is divisible by 3. If N_a(1) were divisible by 3, every unit numerator and every zero nonunit numerator would be divisible by 3, contrary to the exact 3-primary denominator result. We do not prove that N_a(1)=2 mod 3 for all a>=2.

No information about convergence of a single Collatz orbit is implied.

The generic finite-sum lemma in StationaryMassObstruction.lean proves the cancellation algebra in an arbitrary commutative ring if compiled. The passage from integer stationarity to a ZMod-valued observable, and the formal combination with the denominator upper bound, remain to be done.
