# m=20 exact folded full-key threshold

Status: exact computational certificate using previously derived sparse-zero identity, endpoint recurrence and transfer lemma; not an independently reviewed proof or Lean verification of the complete result. The subject is first full-key coverage, not necessarily first rank saturation.

Prediction (recorded before this run): k*(20)=262159, from d=2^(m-2)=262144 and c=ceil(log_3(2^(m+1)))=14; k=d+c+1.

## Lower side
At n=262158 the slope c-1=13 can only have odd counts 13 and n-1=262157. Reduce the allowed V13 endpoints modulo M=1048576: 167610 residues missing. Enumerate all n one-zero itineraries at odd count n-1 using exact GMP integer arithmetic. The sparse-zero identity Q=(1-2^n (3^(n-1))^(-1)+A_j) mod 2^(n+m), A_j=(2/3)^j mod 2^(n+m), gives t=3^(n-1)*ceil(Q/2^n) mod M. We reuse the upper A_j at modulus 2^(k+m), reducing to 2^(n+m); this is exact. The one-zero family reaches 232066 distinct residues. The union leaves 130568 missing (first 545748). By full-key persistence, all smaller depths fail. Counting the one-zero words alone does not establish this m=20 lower bound.

## Upper side
The exact endpoint-set DP at a=33 gives E[33,14]=V14, with 3188646 elements, and all lower classes E[33,b]=V_b. Since 3^14>=2M, the transfer lemma covers b=14..262140 (262127 slopes). For the 17 remaining slopes use their low V_s where applicable and certify each missing residue via high-odd-count witnesses. The same m19 exact interval method is used, with 48 and 64 guard bits. Specifically X=C+sum_h 3^h A_(j_h), and lo=sum of the scaled floors (including C); E=1+sum_h 3^h. Then S*lo<=X<S*(lo+E) for S=2^(k-g). If ceil(lo/2^g)=ceil((lo+E)/2^g), the endpoint modulo M is certified by that integer times 3^B modulo M. Reduction by 2^(k+m) does not change the resulting residue. The maximum zero count is 18, so E<3^18+1, and lo<2^(m+64)*(E+1)<2^114, safely within unsigned 128 bits. The scaled ceiling times P mod M also fits; low 32-bit truncation preserves mod 2^20.

All 16413385 targeted residues found across all 17 exceptional classes; zero remaining and zero skipped ambiguous candidates. Eleven candidates required the wider interval (this counter includes candidates not retained). Each retained target contributes its discovery-ordered witness record to a per-class SHA256, in native little-endian uint32 format. The selected direct replay (first eight and every eighth retained sample after the first 32 samples; sample files record first 32 plus every 4096th accepted target) passed 639 full-precision identity and batched trajectory checks. Not every witness was directly replayed. Deterministic seeded candidate discovery is not a probabilistic correctness claim; the arithmetic checks certify accepted residues.

## Reproduction
On a little-endian machine with C++17, unsigned __int128, GMP and OpenSSL development headers, run without -DNDEBUG:
    g++ -O3 -std=c++17 generate.cpp -lgmpxx -lgmp -o generate
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m20.cpp -lcrypto -o m20
    g++ -O3 -std=c++17 verify.cpp -lgmpxx -lgmp -o verify
    ./generate
    ./m20
    ./verify

Run in a fresh directory. Generated table and samples are not committed, but can be reproduced. Per-class record digests are in upper-output.txt. Local runtime: generation/lower exact scan 9.623 seconds, upper search 18.630 seconds; these timings exclude compilation and sample replay. New GMP generator uses exact integer recurrence, replacing large Python integer table generation. No paid APIs.

Therefore k*(20)=262159 under the prior endpoint and transfer proofs. Combined certificate is not Lean-verified. Universal formula remains open. Next prediction k*(21)=524303 (c=14), not checked here.
