# m=19 compiled integer interval certificate

Status: exact computational certificate on mathematical sparse-zero identity and all-odd transfer (using the earlier transfer lemma and its independently reviewed arithmetic core). Combined result not Lean-verified; full-key coverage, not first rank saturation.

m=19, M=524288,d=131072,c=13,a=31,k=131086. The base endpoint DP confirms E[31,13]=V13 (1,062,882 values), along with all lower classes. 3^13=1594323>=2M. The transfer theorem covers b=13..131068, namely 131056 slope classes. The remaining 16 classes are low slopes 0..12 and high slopes 131069..131071. For low slopes use V_s and target its complement via B=s+d, for high use B=s.

## Efficient compiled interval search
Use prior sparse-zero identity Q=C+sum_h 3^h A_(j_h) mod K, K=2^(k+m), C=1-2^k P^(-1) mod K, P=3^B, A_j=(2/3)^j mod K. Exact endpoint residue is (P mod M)*ceil(Q/2^k) mod M. Unlike m18, store only floor(A_j/2^(k-64)), not full huge integers or per-h tables. For width g in {48,64}, take floors of C and A_j divided by S=2^(k-g), and let lo=floor(C/S)+sum_h 3^h floor(A_(j_h)/S). Then X=C+sum_h 3^h A_(j_h) obeys S*lo<=X<S*(lo+E), E=1+sum_h 3^h. Because reduction of X modulo K only changes ceil(X/2^k) by multiples of M, equal bounds ceil(lo/2^g)=ceil((lo+E)/2^g) certify the exact residue. Both widths checked for each retained target except when narrow bounds disagree, in which case a clear wide bound suffices; if wide bounds disagree skip the candidate (not proof of absence). Terms may be summed without reducing mod K. This is deterministic exact integer arithmetic; random sampling affects discovery only. The large Python table is compressed to two 64-bit words per A_j. On this instance all intervals and products fit unsigned 128-bit C++ arithmetic: z<=17, E<3^17+1, terms <2^(m+64), and lo<2^(m+64)*(E+1)<2^112. After the guard-bit shift, the product with P mod M fits 128 bits; truncation to low 32 bits before mod M=2^19 preserves residue. The source runs eight local threads on independent slopes, with fixed SplitMix64 seed per class. No paid APIs.

Digest is SHA256 of discovery-ordered binary records (little-endian 32-bit target followed by z zero positions). Deterministic rerun reproduces it on the little-endian platform. The Python verifier separately reconstructs full Q for recorded sample zero sets and directly checks modular batched trajectory parities and endpoints (first 32 accepted and every 4096th in each slope). Not every witness is directly replayed; all are certified by the exact interval identity. Sources and transcript are provided; no giant generated table or witness dump committed.

Reproduce in a temporary directory on a little-endian machine with Python3, a C++17 compiler supporting unsigned __int128 and OpenSSL dev headers:
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m19.cpp -lcrypto -o m19
    python3 m19.py generate
    ./m19
    python3 m19.py verify
The Python lower script is separate and reruns the exact one-zero scan via the earlier modular recurrence.

## Lower bound
At k=131085 slope c-1=12 has low count 12 and lifted count 131084 only. Low allowed P=3^12=531441, folded V12 misses 172378 residues. The lifted one-zero family has exactly 131085 words, fewer than the omissions, proving failure even by counting. The exact scan additionally finds 134491 residual omissions after including every low allowed endpoint and every one-zero lift. Key persistence excludes all smaller k.

## Result
All 16 exceptional classes were completed: 7,859,551 targeted residues, zero remaining, zero skipped ambiguous candidates, four candidates requiring the wider interval. The exact full-precision and direct modular subset replay passed 2,421 checks. With the transfer-covered classes and persistence, k*(19)=131086. The next prospective prediction is k*(20)=262159; it is not yet checked. General formula and Collatz convergence remain open.
