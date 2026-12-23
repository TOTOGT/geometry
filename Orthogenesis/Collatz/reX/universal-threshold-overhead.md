# Universal full-key threshold overhead is Theta(m)

Status: hand proof building on independently reviewed linear endpoint attainment and all-odd transfer lemmas, with exact small integer checks. Not Lean verified as a complete theorem. Distinguish full-key coverage from first rank saturation.

For m>=4 write M=2^m, d=2^(m-2)=ord_M(3), and c=min{j>=1: 3^j>=2M}. Then

    d+c <= k*(m) <= d+4c-3.

More sharply, if E[a,c]=V_c has been certified at depth a, then k*(m)<=d+a-1. Here k* is the first full slope/intercept key coverage depth. This gives rigorously k*=2^(m-2)+Theta(m), since c=ceil((m+1)log_3 2). The conjectural exact formula d+c+1 is not proved.

## Upper bound

Take a=4c-2 by linear-attainment.md. The all-odd transfer lemma of m12-transfer-certificate.md shows the entire modulus M is covered at every odd count B>=c, whenever k>=a+B-c (and persists by doubling starts). Choose k=d+a-1. For each slope s in [0,d), choose B=s if s>=c and B=s+d if s<c. Since c<=d for m>=4 (3^m>=2^(m+1) and m<=d), B>=c and B<=d+c-1. Thus k>=a+B-c and every slope class is complete. This proves the upper bound with no high-depth witness search. Certified smaller a gives the sharper bound.

## Low-fold obstruction and zero-extra-step lift

Let b=c-1 (1<=b<d). The allowed endpoints V_b are positive integers <3^b not divisible by 3. For residue r in [0,M), its least positive 3-coprime representative is r if 3 does not divide r, otherwise r+M. Hence V_b folds onto all residues iff

    3^b >= M+3*floor((M-1)/3)+1.

The RHS is 2M or 2M-1 since M is 1 or 2 mod 3. But 3^b<2M by choice of c, and it cannot equal 2M-1, which is 7 mod 8 for m>=4 whereas powers of 3 mod 8 are 1 or 3. Therefore the low class is incomplete.

At k=d+b the only possible odd counts congruent to b modulo d are b and d+b. The first contributes a subset of V_b by the sharp upper inclusion. The second is the all-odd word, whose canonical start 2^k-1 ends at 3^k-1. Since 3^d=1 mod M, its intercept equals 3^b-1 mod M, already among V_b. It fills no missing key. Thus Full(d+b,m) fails. Persistence of keys under doubling starts excludes every earlier depth, proving k*>=d+b+1=d+c.

## Relation to existing threshold conjecture

For m=4..13 all existing computational reports equal d+c+1. The bound is now within one of those thresholds on the lower side, without case enumeration. The remaining challenge for a general exact formula is (i) rule out coverage at d+c, where a one-zero lifted word is available at the last low class, and (ii) prove that at d+c+1 all exceptional classes are complete (two-zero family plus larger-zero cases). No claim either is always true. For m=14 the prediction is 4107, proved interval [4106,4133], sharpened to [4106,4120] using exact base k_10=25. Prior observations from m=4..13 are not independently replayed by this script.

The code verifies folded criterion and bound consistency by integer arithmetic at small/moderate m and prints the derived intervals. The two hand-proof dependencies are linear attainment and all-odd transfer; TransferCore.cover is reported compiled by Claude but not the full transfer. No claim about Collatz convergence.
