# Explicit finite-start cutoff for the r* survival theorem

Status: elementary hand proof and exact finite-window checks. No Lean verification. Companion to prime-rstar-survival.md.

For a length-j word with b expanding symbols at positions i_0<...<i_(b-1), write

    p^j T^j(x)=q^b x+D,
    D=sum_{ell=0}^{b-1} c_{i_ell} p^{i_ell} q^{b-1-ell},
    1<=c_{i_ell}<=p-1.

Since i_ell<=j-b+ell, geometric summation gives

    0<=D<=U(j,b)=(p-1)*p^(j-b)*(q^b-p^b)/(q-p).

This is an integer (including b=0, for which D=0). If q^b<p^j, then every start x>floor(U(j,b)/(p^j-q^b)) strictly descends at step j. If q^b>=p^j, no positive start following that word descends at step j.

Set C_n=max of 0 and floor(U(j,b)/(p^j-q^b)) over 1<=j<=n, 1<=b<=j, q^b<p^j. For every positive start x>C_n, survival to n is equivalent to the coefficient condition for every prefix q^b>=p^j. Thus in ANY p^n consecutive starts above C_n, the actual number surviving is exactly the weighted DP count from prime-rstar-survival.md. For arbitrary interval length N, the absolute discrepancy of the empirical survival fraction from D_n is bounded by min(1,(C_n+(p^n-1))/N), because only at most C_n low starts and fewer than p^n leftover positions after partition into full windows can affect the count. This is a finite-size statement, not a uniform-in-n asymptotic bound as N grows with n.

## Peaks and valleys

The discrete arithmetic drift landscape lambda(p,q), for adjacent primes, is signed relative to the neutral rstar boundary. The exact critical gap is p^(p/(p-1))-p, not log p; the latter is only the leading approximation. In particular 43->47 has gap 4 > log(43) but is on the contraction side because its exact critical gap is 4.02843879. Consecutive-prime gaps create alternating positive peaks and negative valleys, not a single monotonic transition with increasing p. The survival theorem makes these sign changes correspond to changes in the ensemble finite-stopping regime. It does not show individual trajectory convergence or divergence, and geometric equivalence with TO rstar remains open.

The exact script verifies actual survival at every start in one full representative window above C_n for each listed small horizon, and computes cutoff bit lengths through n=500. The bound may be conservative.
