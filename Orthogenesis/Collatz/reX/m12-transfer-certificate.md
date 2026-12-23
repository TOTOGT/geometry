# m=12 full-key threshold: all-odd transfer and sparse witness certificate

Status: mathematical hand proof with exact integer computational certificate. Not Lean verified. This addresses the m=12 upper bound on the standing queue; no ten-hour exhaustive run required. Full-key coverage is distinct from first rank saturation.

## All-odd transfer lemma

Let E[a,c]=V_c={1<=t<P=3^c: 3 does not divide t}, c>=1. Suppose M=2^m and P>=2M. For every L>=0, E[a+L,c+L] modulo M is all residues. 

Proof: for each t in V_c choose a canonical witness r<2^a. Its extensions r+2^a e, 0<=e<2^L, have the same first a symbols and endpoint y=t+P e. Exactly one e gives y=-1 mod 2^L, since P is odd. This enforces an all-odd suffix of length L by prefix selection (or the formula for iterated odd steps). Then y+1=2^L u with 1<=u<=P. The endpoint after that suffix is 3^L u-1. Modulo P we have u=2^(-L)(t+1). The t+1 values range over all residues mod P except those congruent to 1 mod 3. Thus u ranges over [1,P] excluding exactly one residue class modulo 3. Each residue modulo M has at least two representatives in [1,P] differing by M; because 3 does not divide M, at most one of those is excluded. Hence u covers all residues modulo M. Multiplication by 3^L and translation by -1 are bijections modulo M, proving the result. The case L=0 also follows by the same algebra. By prepending even steps (doubling starts), coverage persists in k for fixed b.

## Application

The exact endpoint recurrence in linear-attainment.md verifies E[22,9]=V_9. Since 3^9=19683>=2*4096, take c=9,a=22. At k=1034 every odd count 9<=b<=1021 has full intercept coverage, by choosing L=b-9 and then prepending enough even steps to reach k. This proves 1013 of the 1024 slope classes at once. The order of 3 modulo 4096 is 1024 (existing OrderThree).

Remaining slopes are s=0..8 and 1022,1023. For s<=8 use the known low E[22,s]=V_s (V_0={0}), persisted to k, and target their missing residues using b=s+1024. For the two high slopes use b=s. The script samples sparse zero positions and builds the D offset in runs of ones: appending l ones beginning at position i updates D <- 3^l D+2^i(3^l-2^l). It solves r=(-D)*3^(-b) mod 2^k, obtains t=(3^b*r+D)/2^k mod M, then verifies EACH retained witness by direct iteration from r and counting odd steps. Randomness selects candidates; the result is an exact certificate of existence, not a statistical inference. All 11 classes completed with deterministic seeds. The transcript gives canonical SHA256 digests of each sorted witness table. The supplied script regenerates these tables, without storing millions of rows or enumerating 2^1034 starts.

## Lower bound

At k=1033 slope class 8 comprises odd counts b=8 or b=1032 only. The upper bound E[1033,8] subset V_8 limits the low class; the script includes every residue in this superset. The b=1032 class has exactly one zero position, so enumerate all 1033 positions by exact offset and check each by direct iteration. The union still omits 428 residues (e.g. 2466). Thus full-key coverage is impossible at k=1033. Persistence of each pair under doubling starts excludes every smaller k.

Consequently the first full-key coverage depth at m=12 is exactly 1034, conditional only on the elementary transfer proof and reproducible finite calculations. It is not a Lean theorem, and not necessarily the first rank-full depth (which can occur without full keys). The existing conjecture for general m remains open.

## Next

Independent replay of the script and especially the all-odd transfer proof. This eliminates the long m=12 job. For larger m, choose c with 3^c>=2^(m+1), use either the verified first-attainment depth or the proved 4c-2 bound, and cover all remaining exceptional classes by sparse-zero certificates where feasible. Lean formalization of the transfer lemma and endpoint recurrence.
