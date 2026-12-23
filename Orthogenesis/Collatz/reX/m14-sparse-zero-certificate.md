# m=14 and the one-step gap: sparse-zero modular recurrence

Status: exact computational certificates built on mathematical hand proofs (all-odd transfer separately reported compiled by Claude at 20261223T205244Z); this combined result not Lean-verified. Full-key coverage, not first rank saturation.

## Fast general sparse-zero formula

For the shortcut and y=x+1, odd branch is y->3y/2 and even branch y->(y+1)/2. For length n with B odd letters and zeros at j_h (h=0,...,z-1), the endpoint satisfies

    2^n(T^n(r)+1) = 3^B(r+1) + sum_h 2^j_h 3^(B-j_h+h).

Thus D=P-2^n+sum_h 2^j_h 3^(B-j_h+h), P=3^B. Work in modulus K=2^(n+m) and M=2^m, N=2^n. Define A_j=(2/3)^j mod K and

    Q = 1-N P^(-1) + sum_h 3^h A_j_h mod K, represented in [0,K).
    r=(-Q) mod N,
    t=(P mod M)*((Q+r)/N) mod M.

Since Q=D P^(-1) mod K, prefix selection makes r the canonical representative of that word. Since Q+r is divisible by N, multiplying back yields exactly t=T^n(r) mod M. For A recurrence double mod K, add the unique j*K (j=0,1,2) making the result divisible by 3, divide by 3. No enormous exponent computations per candidate. For one zero at i the sum is just A_i; this gives every lifted endpoint at n=d+c in one pass.

The upper certificate checks each retained witness separately by legal odd runs: 2^L|(x+1) iff a run of L odd steps is legal, and then x maps to 3^L((x+1)/2^L)-1. At listed zero positions it checks even parity and divides. This is exact batched trajectory verification, not individual step-by-step iteration and not statistical evidence.

## Lower-side results

At n=d+c and slope c-1, the only odd counts are c-1 and d+c-1. Include the entire allowed superset V_(c-1) in low reach (no need for attainment), and enumerate all n possible positions of the single zero in the high count. The exact modular recurrence was cross-checked by direct iteration for all positions m<=7. For every m=4..18 at least one residue remains absent. In particular m=14,k=4106 there are 3422 absent even with low superset V_9. Key persistence gives k*(14)>=4107. More generally k*(m)>=d+c+1 for the checked range. This is NOT a universal lower theorem.

The elementary counting subcase is: if |Z/M minus (V_(c-1) mod M)|>d+c, then the one-zero family of d+c words cannot fill all gaps and k*>=d+c+1. Otherwise the actual endpoint distribution matters. We do not assert this inequality always holds.

## Upper-side test at m=14

M=16384,d=4096,c=10,a=25. Exact recurrence certifies E[25,10]=V_10. Since P=59049>=32768, all-odd transfer covers b=10..4092 at k=4107 (4083 slopes). Only 13 exceptional slopes remain: 0..9 and 4093..4095. For the former use certified low E[25,s], then target missing intercepts with B=s+d; for latter use B=s. Deterministic random candidate generation samples sparse zero positions, each accepted witness verified via exact batched iteration. Script outputs digests and missing count; no missing target can be treated as proven absent unless the search enumerates all possibilities.

All 13 exceptional classes completed; upper transcript concludes all 4096 slope classes covered. Together with the lower obstruction this establishes k*(14)=4107. The lower and upper transcript files give actual results. The universal exact formula remains open; the fast recurrence is reusable for larger m and for the two-zero family. No claim about individual positive-orbit convergence.
