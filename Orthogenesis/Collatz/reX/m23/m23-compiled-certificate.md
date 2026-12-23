# m=23 exact folded full-key threshold

Status: exact executable certificate under prior endpoint, sparse-zero and transfer proofs; not full Lean verification or independent replay. This is full-key threshold, not first rank saturation.

Prediction before testing k*(23)=2097169, M=2^23=8388608,d=2097152,c=16,k=d+c+1.

Lower: n=2097168, critical slope 15 has only odd counts 15 and n-1. The low allowed V15 misses 809436 residues. Counting alone is insufficient. Exact upper-table interval scan of every one-zero position yields 1855509 distinct endpoints and 631211 omissions in the union, first 5960301. With g=63 (because n=k-1 and the table shift remains k-64), X=C_lower+A_j, S=2^(k-64), lo=floor(C_lower/S)+floor(A_j/S), and S*lo<=X<S*(lo+2). Ceil(lo/2^63)=ceil((lo+2)/2^63) certifies the endpoint. Upper-modulus A_j reduces correctly at the lower modulus; reduction changes the ceiling by multiples of M. The one ambiguous candidate was resolved by exact GMP modular powering and full precision rounding. By persistence smaller depths fail.

Upper: finite DP E[37,16]=V16 (28697814 endpoints) and all lower classes; 3^16>=2M, so transfer covers b=16..2097148 (2097133 classes); 19 exceptions. The exact interval certificate uses X=C+sum_h3^h A_(j_h) with A_j=(2/3)^j mod 2^(k+m), C=1-2^k(3^B)^(-1) mod 2^(k+m), and endpoint residue (3^B mod M)*ceil(X/2^k) mod M. For g=48 or 64, S=2^(k-g), lo is the weighted sum of scaled floors, E=1+sum_h3^h. S*lo<=X<S*(lo+E); equal ceilings certify the exact residue. Max z=20, E<3^20+1, so lo<2^(m+64)*(E+1)<2^119; shifted multiplication fits unsigned 128-bit and low-32 truncation preserves mod M.

New optimizations: divide table into eight independent chunks. At chunk start j, calculate Y_j=3^(-j) mod 2^(k+m-j) by exact modular exponentiation, then use the shrinking-modulus recurrence A_j=2^j Y_j, Y_(j+1)=Y_j*3^(-1) mod 2^(k+m-j-1). Search rotates z-2 fixed zero positions in first half of itinerary every 65536 candidates, samples last two in second half. Fixed contributions are cached, making each search attempt O(1) arithmetic instead of sorting all z positions. No assumption that restricted search always succeeds: the test requires every target actually covered, and correct intervals certify each retained result. Fixed seeds determine discovery. Hash records are little-endian uint32 target then zero positions, in discovery order.

Result: all 19 exceptional classes completed, 147021411 targeted residues certified, zero remaining and zero skipped ambiguous candidates, 1113 candidates required wider interval (including nonretained). 434 direct batched modular trajectory and full-precision sampled checks passed (first 8 and every 128th retained sample after the first 32, sample files retain first 32 and every 4096th accepted). Not every witness is directly replayed. Generation/lower wall 74.945s, upper wall 38.248s, sampled direct replay 83.613s. No paid API.

Reproduce in fresh little-endian directory with GMP, OpenSSL, C++17 and unsigned __int128, no -DNDEBUG:
    g++ -O3 -std=c++17 -pthread generate.cpp -lgmpxx -lgmp -o generate
    g++ -O3 -std=c++17 -pthread -Wno-deprecated-declarations m23.cpp -lcrypto -o m23
    g++ -O3 -std=c++17 -pthread verify.cpp -lgmpxx -lgmp -o verify
    ./generate
    ./m23
    ./verify
Generated tables and sample files not committed; digest and scripts reproduce. The universal formula remains open. Next prospective m24 prediction: 4194321, untested.
