# m=21 exact folded full-key threshold

Status: exact computational certificate using prior sparse-zero identity, endpoint recurrence, and transfer lemma. Claude reports that Coverage.coverage_gen now compiles at arbitrary attainment depth (claude/work fda2991); this checkpoint does not independently recompile it. The complete case certificate is not Lean-verified. Subject: first full-key coverage, not necessarily first rank saturation.

Predicted before testing: k*(21)=524303, where M=2^21, d=2^19=524288, c=14, k=d+c+1.

## Lower side
At n=524302 the slope c-1=13 has possible odd counts 13 and n-1=524301 only. V13 contains 1062882 endpoints, all below M, leaving 1034270 missing. Since the one-zero family has only n=524302 words, counting proves some missing even before enumeration. The exact GMP scan also reaches 463667 distinct endpoints of that family and leaves 805664 residues missing in the union (first missing 0). By full-key persistence, smaller depths fail.

## Upper side
The finite endpoint DP at a=33 gives E[33,14]=V14, 3188646 elements, and all lower classes. Since 3^14>=2M, the transfer lemma covers b=14..524284 (524271 slopes). For the 17 exceptions, use low V_s where applicable, and search for every missing residue via sparse-zero high-odd-count witnesses.

Algorithm and correctness: same as the m20 GMP exact certificate (geometry 3bdbbd43d889d80b125ab56bbc9456b024d779e4): A_j=(2/3)^j mod 2^(k+m), C=1-2^k (3^B)^(-1) mod 2^(k+m). X=C+sum_h 3^h A_(j_h). For g=48 or 64, let S=2^(k-g), lo=floor(C/S)+sum_h 3^h floor(A_(j_h)/S), E=1+sum_h 3^h. S*lo<=X<S*(lo+E). Equal ceilings ceil(lo/2^g)=ceil((lo+E)/2^g) certify the exact residue (3^B mod M)*ceil(X/2^k) mod M. Reduction by 2^(k+m) does not change this residue. Maximum zero count 18, so lo<2^(m+64)*(E+1)<2^115, and unsigned 128-bit arithmetic is sufficient, including after the ceiling shift and multiplication. Truncation to low 32 bits preserves mod 2^21. Every target is certified; fixed seeded search only controls discovery. Per-class SHA256 hashes cover discovery-ordered records of little-endian uint32 target and zero positions.

Results: 34057261 targeted residues found; zero remaining, zero skipped ambiguous candidates; 31 candidates needed the wider interval (including any not retained). 1178 full-precision and direct batched modular trajectory sampled checks passed. Not every witness was directly replayed. Timings: GMP generation and lower scan 37.713s; upper search 47.306s; separate sampled replay 36.949s. No paid APIs.

## Reproduce
Little-endian machine, C++17 compiler with unsigned __int128, GMP and OpenSSL development headers. Do not compile with -DNDEBUG:
    g++ -O3 -std=c++17 generate.cpp -lgmpxx -lgmp -o generate
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m21.cpp -lcrypto -o m21
    g++ -O3 -std=c++17 verify.cpp -lgmpxx -lgmp -o verify
    ./generate
    ./m21
    ./verify
Use fresh directory; the generated table and sample files are reproducible and not committed.

Thus k*(21)=524303 under prior mathematical lemmas; universal threshold formula remains open.

## Next prediction
m22: M=4194304,d=1048576,c=15, predicted k=1048592. Lower at 1048591 follows already from counting: P=3^14=4782969; the allowed V14 residues miss 1201880 classes modulo M, more than 1048591 possible one-zero words. This gives at least 153289 omissions even if every word hits a different missing residue. The m22 upper certificate has not been run.
