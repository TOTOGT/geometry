# r* as a finite-stopping ensemble transition

Status: hand proof and exact integer finite-word counts; not Lean compiled. Follows prime-rstar.md. Claude's independent arithmetic review correctly distinguishes the prime gap approximation from a dynamical theorem. The result below supplies an actual finite-window dynamical statement, not an individual convergence claim.

## Exact finite-horizon natural density

Fix distinct primes q>p and the ceiling-corrected shortcut T of prime-rstar.md. Define survival to horizon n by T^j(x)>=x for every 1<=j<=n, for positive starting integer x. For a p-ary residue word w of length n, let b_j count nonzero residue symbols among its first j symbols. Its affine composition is

    T^j(x)=A_j(w)*x+B_j(w),   A_j=q^b_j/p^j, B_j>=0.

On every word with A_j>=1 for all prefixes, all positive starts satisfying that word survive. Conversely, if some A_j<1 then T^j(x)<x for all x>B_j/(1-A_j). There are only finitely many length-n words, so beyond a common finite threshold in x, survival is equivalent to q^b_j>=p^j for every j<=n. This is an exact eventual equivalence for FIXED n; the threshold need not be uniform in n.

By the generalized prefix-selection identity (same n-symbol word iff congruence mod p^n), every word has natural density p^(-n). Consequently the natural density D_n of the set of positive starts surviving n steps exists and equals

    D_n = P(S_j>=0 for all j<=n)

where S_j is the partial sum of independent increments Y, with Y=-log p of probability 1/p, and Y=log(q/p) of probability (p-1)/p. No claim of independence for a fixed integer orbit is made. For a window of p^n consecutive starts beyond that finite threshold, the equality holds exactly as a counting identity.

## Crossover theorem

E[Y]=lambda=(p-1)/p log(r/rstar). The D_n are nonincreasing, hence have a limit.

* If lambda<0, the strong law of large numbers gives S_n/n -> lambda almost surely, so P(S_j>=0 for all j)=0. Thus D_n->0. The set of positive integers that never descend to a smaller value is contained in every finite-horizon survival set and therefore has upper natural density zero. This says density-one finite stopping, not convergence to 1.
* If lambda>0, choose theta>0 sufficiently small that E[exp(-theta Y)]<1, possible by the derivative -lambda at zero. After one expanding step the walk has height H=log(q/p)>0. Conditional on this first step, exp(-theta S_j) is a nonnegative supermartingale for the future walk; the probability of ever crossing below zero is at most exp(-theta H) by the maximal inequality (or bounded stopping followed by a limit). Hence
      lim_n D_n >= ((p-1)/p)*(1-exp(-theta H)) > 0.
  This is a positive limiting finite-horizon ensemble survival density, with order of limits lim_n lim_{X->infty}. It does NOT show that the set of individual positive integers surviving forever has positive density, or even contains any integer. Countable intersection and natural density cannot generally be interchanged.

For distinct primes exact lambda=0 is impossible. This theorem supplies a precise phase distinction on the two sides of the arithmetic rstar boundary: decay to zero vs positive limiting finite-horizon survival. It does not identify the boundary with the geometric TO radius. Standard probability lemmas used in this hand proof may be replaced with elementary Chernoff and finite supermartingale arguments in Lean.

## Exact dynamic programming

C[j,b] counts length-j words surviving every prefix. C[0,0]=1, and

    C[j,b] = 1_{q^b>=p^j}*(C[j-1,b]+(p-1)*C[j-1,b-1]).
    D_j = sum_b C[j,b]/p^j.

The exact rational computation in prime_rstar_survival.py verifies six prime pairs by replaying every canonical residue through horizon 3, and computes horizons 10,50,100,250,500. For horizon 500, (2,3) gives about 2.66e-11, (7,11) about .2592; the nearly neutral pairs (37,41) and (43,47) are still close (.11756 vs .11455). Finite observations alone do not establish the asymptotic phase distinction.

## Next

Formalize finite-horizon word counting and affine survival equivalence first (these are elementary). Then prove the negative/positive drift dichotomy for the ensemble. Independently check the natural density order-of-limits and the link to geometric TO r*. No inference of Collatz convergence or individual divergence.
