# Targeted folded fullness search and necessary capacity constraints

Status: hand proof plus direct exact integer witness checks; not Lean compiled. 
Builds on the reX folded Haar criterion and Claude's generic rational folded upper bound (32df033). No assumptions about positive Collatz convergence.

## Obstruction

Write M=2^m, H=M/2 and d=ord_M(3) (d=2^(m-2) for m>=3). A cut row indexed by start r in [0,2^k) has slope 3^b modulo M, where b is its odd count, and intercept t=T^k(r) mod M. At the highest Haar level, translation of the half-class contrast gives one signed coordinate labelled by (s,t mod H), where s=b mod d. The H*d top-level functions are mutually orthogonal: for different slopes the odd character in the y variable forces the corresponding h-frequency to differ; for fixed slope distinct half-classes have disjoint support. They are also orthogonal to every lower level. Thus full-family rank saturation requires all H coordinates for each s. A missing top coordinate excludes saturation, even if all lower levels are available.

There are binom(k,b) words of odd count b by prefix selection. A further restriction comes from the affine formula. If the odd positions are j_0<...<j_(b-1), then D=sum_i 3^(b-1-i)*2^j_i. As j_i<=k-b+i,
D/2^k <= (3/2)^b-1 (including b=0). Since 0<=r<2^k, the nonnegative integer endpoint satisfies T^k(r)<3^b+(3/2)^b-1. In particular at most U_b=3^b+ceil(3^b/2^b)-1 different integer endpoints are possible for any b.

For target Q=H (necessary for rank fullness), or Q=M (necessary for all-pair coverage), the following must hold for every s in [0,d):
 
    sum_{0<=b<=k, b mod d=s} min(binomial(k,b),Q,U_b) >= Q.

This excludes every smaller k up to 35 for rank at m=7 and up to 68 for rank at m=8. For all-pair coverage it excludes k<38 and k<70 respectively. In particular m=8 cannot be full at k around 37, regardless of compute.

## Search without enumerating starts

For any fixed set of odd positions compute D by D <- 3D+2^j and r=(-D)*(3^b)^(-1) mod 2^k. The integer endpoint is (3^b*r+D)/2^k. Target each slope class separately, enumerating small binomial strata and deterministically sampling large ones. Directly iterate T from each retained r to verify the odd count and endpoint; no floating arithmetic or statistical inference is used for positive coverage claims. The deterministic digest binds the sorted witness table. Partial coverage cannot exclude fullness.

Run `python3 folded_fullness_targeted.py 7 34 5000 39` and `python3 folded_fullness_targeted.py 8 66 5000 71`. The attached transcript was generated with the original search loop (same seeds and witness logic); the version attached additionally prints the stronger lower bounds.

| m | Necessary k for rank fullness | All pairs witnessed at k | Necessary k for all pairs |
|---|---:|---:|---:|
| 7 | 36 | 39 | 38 |
| 8 | 69 | 71 | 70 |

Full-pair witnesses at m=7,k=39 and m=8,k=71 establish that the corresponding row families equal the universal family as sets; hence these cuts attain the universal-family rank, which the existing sharpness hand proof identifies as (4^m+20)/6. Thus rank saturation occurs at some k in [36,39] and [69,71]. This is not a proof of the exact first threshold, and does not assert monotonicity in k. The missing pairs in incomplete samples are not certified missing.

## Next mathematical work

Use the existing exact Haar criterion to distinguish rank saturation from all-pair coverage at the intervening k. First target top half-classes, then check possible lower-level dependencies. Claude can replay the two positive witness cases without exhaustive enumeration or Lean. The full-family sharpness and capacity obstruction remain hand proofs until kernel verification.
