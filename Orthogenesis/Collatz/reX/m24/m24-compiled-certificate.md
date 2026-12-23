# m=24 exact folded full-key threshold

Prediction before test k*(24)=4194321, M=2^24=16777216,d=M/4=4194304,c=16. Status: exact executable certificate using prior endpoint, transfer and sparse-zero lemmas; not full Lean verification, not first rank saturation.

Lower: n=d+c=4194320. Critical slope b=15 only has odd counts 15 and n-1; the low allowed V15 misses 7211278 residues (3^15=14348907<M), and the high one-zero family has at most n words. Thus at least 3016958 missing; persistence rules out all earlier levels. No full lower sweep was needed.

Upper: E[37,16]=V16 (28697814 endpoints) and all lower classes by exact endpoint DP; 3^16>=2M so transfer covers b=16..4194300 (4194285 slopes); 19 exceptions. At B odd steps, Q=(1-2^k(3^B)^(-1)+sum_h 3^h A_(j_h)) mod 2^(k+m), A_j=(2/3)^j mod 2^(k+m); endpoint mod M is (3^B mod M)*ceil(Q/2^k) mod M. The 48/64-bit integer interval test is unchanged from m23; max z=20 and lo<2^(m+64)*(3^20+1)<2^120, with scaled multiplication also safe. All accepted endpoints are exact interval-certified.

New terminal-window restriction: W=524288, L0=k-W=3670033, all zero positions j>=L0. This is purely a search optimization; if not full, it would not prove failure. Generate only these A_j using parallel shrinking-modulus chunks, with P inverse computed modulo M since only its low m bits affect C. The table is 8 MiB rather than approximately 64 MiB for the full itinerary. Cache z-2 fixed contributions in the first half of the window, refresh every 65536 candidates; choose two remaining positions in second half. Every one of the 19 exceptional classes is actually full using this restricted search. Deterministic seeds and discovery-ordered SHA256 records remain as in earlier certificates.

Exact direct sample verification exploits the identity Q=1+2^L0 Q' modulo 2^(k+m). Define u=(-Q'-1) mod 2^W and r=2^L0(u+1)-1, the canonical start in [0,2^k); Q+r=2^L0(Q'+u+1). Since r=-1 mod 2^L0, its first L0 steps are all odd, and the exact value after them is 3^L0(u+1)-1. Work modulo 2^(W+m), sufficient for the remaining W steps (each division uses one bit of precision). Replay each subsequent odd run and even step and check the final residue. Modular powers are exact. This is independent of interval rounding, but is only a sampled direct replay.

All 304418197 targeted residues found; zero remaining and zero ambiguous skips. 2514 candidates required the wide interval, not necessarily all retained. 443 sampled full-precision and direct trajectory checks passed (first 8 and every 256th sample beyond first 32; each sample file records first 32 and every 4096th accepted target). Table generation/lower 7.020s wall, upper search 106.679s, replay 133.859s. Total core searches 113.699s wall; no paid APIs.

Reproduce in fresh little-endian directory with C++17, GMP and OpenSSL, unsigned __int128, no -DNDEBUG:
    g++ -O3 -std=c++17 -pthread generate.cpp -lgmpxx -lgmp -o generate
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m24.cpp -lcrypto -o m24
    g++ -O3 -std=c++17 -pthread verify.cpp -lgmpxx -lgmp -o verify
    ./generate
    ./m24
    ./verify
Generated table/sample files not committed; transcript and sources reproduce. Thus k*(24)=4194321 under prior mathematical lemmas. Universal formula open, next prediction m25=8388626 (not tested).
