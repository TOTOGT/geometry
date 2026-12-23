# Arithmetic crossover r* for a generalized prime shortcut

Status: new TO research hypothesis and proved elementary coefficient identities (hand proof); finite computational checks. Not Lean-verified. No Collatz convergence claim. The user proposed replacing 2 and 3 by other primes and identifying the resulting equilibrium crossover with r*.

## Model and control parameter

For distinct primes p,q (q>p), define the natural ceiling-corrected generalization on positive integers:

    T_{p,q}(x) = x/p                 if p divides x
               = ceil(q*x/p)         otherwise.

This is one modeling choice, not the unique possible generalized Collatz map. It recovers the shortcut at p=2,q=3. On a residue j mod p, p*T(x)=a_j*x+c_j with a_0=1,c_0=0 and a_j=q,c_j=(-q*j) mod p for j!=0. The latter correction is strictly positive.

For two integers in the same residue, p(T(x)-T(y))=a_j(x-y) with gcd(a_j,p)=1. Inductively the first n residues agree iff p^n divides x-y: the forward direction uses the common first symbol followed by the induction hypothesis; the reverse direction gives common first symbol and p^(n-1) divisibility of the image difference. The p^n canonical starts thus realize all p^n words exactly once, proving the uniform finite-word ensemble law without assuming independent parities of an individual orbit.

Let r=q/p be the expanding branch multiplier. The ensemble mean log of the multiplicative coefficient is

    lambda(p,q)=(p-1)/p * log(q) - log(p)
               =(p-1)/p * log(r/rstar(p)),
    rstar(p)=p^(1/(p-1)).
    qstar(p)=p*rstar(p)=p^(p/(p-1)).

For the arithmetic rstar, lambda<0 below, >0 above, =0 on the continuous boundary. If q and p are distinct primes, exact equality is impossible: q^(p-1)=p^p contradicts unique factorization. Thus discrete prime pairs can approach the boundary on either side but cannot lie on it. The critical gap qstar-p=log(p)+O((log p)^2/p) follows by Taylor expansion of exp(log(p)/(p-1)). Nearby consecutive primes can therefore move alternately across the boundary, not necessarily cross once monotonically.

## Geometry versus trajectories

The additive correction matters for small x: on an expanding branch the actual log increment is log(q/p)+log(1+c_j/(q*x)), so the ensemble coefficient drift is not an individual trajectory theorem. For a positive cycle of length L and b expanding branches, the affine composition gives p^L*x=q^b*x+D with D>0, hence q^b<p^L and b/L<log(p)/log(q). There must be at least one expanding branch (pure division cannot cycle at a positive value). This is a rigorous necessary cycle constraint, not a classification.

Observed positive nominal drift can coexist with short positive cycles. In the script's diagnostic from x=1, (7,11) exhibits a cycle of length 4 despite lambda>0, and (37,41) a cycle of length 20 despite lambda>0. A step limit is not evidence of divergence. The closest-to-neutral examples among the scanned adjacent primes are (43,47) on the contraction side, lambda approximately -0.000590830, and (37,41) on the expansion side, lambda approximately +0.002287341. Exact signs use integer powers, not floating-point comparisons.

## TO interpretation and next steps

The formula is a candidate arithmetic realization of the TO r* crossover: the neutral boundary of the multiplicative ensemble. Its identification with any previously defined geometric critical radius requires an explicit dictionary and is not proved. Investigate whether phase geometry, orbit-conditioned branch frequencies, finite-window TV and tensor rank reveal a transition across this boundary. Begin by formalizing the generalized selection identity and exact drift sign; preserve the distinction between ensemble law, individual cycles and convergence. This model does not assume nor establish that larger primes alone improve individual-trajectory resolution.
