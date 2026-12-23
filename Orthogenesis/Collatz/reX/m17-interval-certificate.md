# m=17 full-key threshold and interval-accelerated sparse-zero certificate

Status: exact computational certificate based on the mathematical sparse-zero identity and all-odd transfer (reported Lean compiled and independently compile-replayed by Claude). The entire threshold is not Lean-verified. Full-key coverage is distinct from first rank saturation.

For m=17, M=131072,d=32768,c=12,a=29,k=32781. Exact base DP first found E[29,12]=V_12 (354294 values); certificate checks equality for every lower class as well. Since 3^12=531441>=2M, all-odd transfer covers b=12..32764, i.e. 32753 slope classes. Only 15 exceptions remain, 0..11 plus 32765..32767. For low slopes target missing folded V_s residues with high B=s+d; for high slopes use B=s.

## Exact integer interval acceleration

Use Q identity from m14-sparse-zero-certificate.md: Q is congruent modulo K=2^(k+m) to C+sum_h 3^h A_{j_h}, with C=1-2^k P^(-1), P=3^B, A_j=(2/3)^j. Canonical r=(-Q) mod 2^k, endpoint residue is (P mod M)*ceil(Q/2^k) mod M. Reduce C and every summand into [0,K) before adding; replacing the sum by its mod-K representative only changes the ceiling quotient by a multiple of M.

Choose g=48, S=2^(k-g), G=2^g. Precompute floor((3^h A_j mod K)/S), and also floor((C mod K)/S). If lo is the sum of these z+1 high parts, the exact unreduced sum X satisfies S*lo<=X<S*(lo+z+1). Therefore ceil(lo/G)<=ceil(X/2^k)<=ceil((lo+z+1)/G). When these two integer bounds agree, the candidate endpoint is exact. Otherwise compute Q at full precision. No float approximation or statistical correctness argument is used. Even after classification, every retained candidate is independently re-evaluated at full precision using Q and canonical r. This is exact arithmetic verification from the SAME proved identity, not a separate direct orbit replay.

For a deterministic subset (first 64 plus every 1024th retained in each class), also run the modular batched parity verifier from m16-sparse-zero-certificate.md, which independently checks legal odd runs and even steps. Each target's zero set is stored in the sorted digest rather than the enormous starting integer: ASCII t:comma-separated zero positions, newline-delimited. Given the zero set, canonical r is reconstructed exactly by the residue formula. Eight local worker processes operate on disjoint slopes and fixed deterministic seeds; log order may vary. Candidate randomness affects runtime only.

## Lower certificate
The pinned geometry f0d4c7bddb2887813ddd8ae2297dbe0128e3754b one-zero-gap-output.txt gives m=17,k=32780, low missing 28332, one-zero distinct 29140, union missing 22051 (first missing 46080). This is a superset obstruction plus persistence, so k*(17)>=32781.

All 15 classes completed. 1804291 retained zero-set witnesses were checked at full precision; 2710 direct modular subset checks passed. 23690222 candidates classified, zero ambiguous intervals. The threshold is exactly k*(17)=32781. Next prediction m=18=65549 has lower certificate; before scaling, consider further compression/general theorem rather than blind larger sweeps. Full universal formula remains open; exact witness checks are not complete Lean verification or direct per-witness orbit replay.
