# m=22 folded full-key threshold certificate

Status: exact computational certificate under prior endpoint recurrence, sparse-zero identity, and transfer lemma. Not a complete Lean proof or an independently replayed certificate. The subject is full-key coverage, not first rank saturation.

Prediction recorded before search: k*(22)=1048592, M=2^22=4194304, d=M/4=1048576,c=15,k=d+c+1.

## Lower
At n=1048591 the slope 14 has odd counts 14 and 1048590 only. Low allowed V14 misses 1201880 residues mod M, while the high count forces one zero so it has at most n=1048591 itinerary words. Hence at least 153289 remain missing irrespective of where the high witnesses go. Persistence gives failure at all smaller levels. See lower-density.md for the general hand proof and positive-density set of indices where this stronger lower bound holds.

## Upper construction
The exact endpoint DP at a=35 verifies E[35,15]=V15 (9565938 endpoints) and all lower classes. Since 3^15>=2M, the transfer lemma covers b=15..1048572, 1048558 slopes. The 18 exceptional slope classes are checked using the same two-width compressed integer interval identity as m21.

New optimization: write A_j=2^j Y_j where Y_j is the least residue of 3^(-j) modulo 2^(k+m-j). Then Y_(j+1) is Y_j times 3^(-1) reduced modulo 2^(k+m-j-1). This follows by invertibility of 3 modulo powers of 2 and compatible reduction. The shrinking modulus and exact GMP divide by 3 reduce work. A check against direct modular powers passes on 15 small (k,m) configurations. Each table entry is exactly floor(A_j/2^(k-64)), including the final indices where a left shift is needed.

For an itinerary with B odd steps and z=k-B zeros at j_h, C=1-2^k(3^B)^(-1) mod 2^(k+m), X=C+sum_h 3^h A_(j_h). The endpoint residue is (3^B mod M)*ceil(X/2^k) mod M; taking X mod 2^(k+m) is unnecessary for the residue. For g=48 or 64, set S=2^(k-g), lo=floor(C/S)+sum_h 3^h floor(A_(j_h)/S), E=1+sum_h 3^h. Then S*lo<=X<S*(lo+E). Equal ceilings ceil(lo/2^g)=ceil((lo+E)/2^g) certify the exact residue. Max z=19, E<3^19+1; lo<2^(m+64)*(E+1)<2^118 and the guard-shifted ceiling times 3^B mod M also fits unsigned 128 bits. Truncation to low 32 bits preserves mod 2^22.

Search randomness affects discovery only, not validity. SHA256 covers discovery-ordered witness records (little-endian uint32 target followed by zero positions), and the scripts and digests are supplied. The separate verifier uses full-precision Q and directly checks batched modular trajectories on a subset: first eight and every 32nd sample beyond the first 32, from sample files containing first 32 accepted and every 4096th accepted target. Not every witness is directly replayed.

## Reproduce
Fresh little-endian machine/directory with C++17, unsigned __int128, GMP and OpenSSL development headers; do not use -DNDEBUG.
    g++ -O3 -std=c++17 generate.cpp -lgmpxx -lgmp -o generate
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m22.cpp -lcrypto -o m22
    g++ -O3 -std=c++17 verify.cpp -lgmpxx -lgmp -o verify
    ./generate
    ./m22
    ./verify
Generated table and sample files are reproducible and not committed.

## Result
All 18 exceptional classes complete, 70910725 targeted residues found, zero remaining, zero skipped ambiguous candidates; 188 candidates required the wider interval (including any not retained). Exact generator (including counting lower side): 67.839 seconds; upper search 138.010 seconds wall time, 802.450 seconds cumulative CPU. The search examined 1217405912 candidates. This cost grows with m; the general proof is more valuable than unbounded repetitive searches.

New next prediction m23: c=16, d=2097152, k=2097169. It has not been checked. The simple counting test for its lower side is insufficient.

Separate full-precision and direct batched trajectory replay: 688 sampled checks passed, 75.003 seconds wall time. Thus the complete computational certificate establishes k*(22)=1048592 conditional only on the previously proved mathematical lemmas, not a complete Lean verification.
