# m=16 full-key threshold certificate

Status: exact computational certificate using the all-odd transfer theorem (Lean compilation and independent compile replay reported by Claude), exact base endpoint DP and sparse-zero residue derivation. Combined threshold not Lean-verified. Full-key coverage is not first rank saturation.

M=65536,d=16384,c=11,a=27,k=16396. The endpoint DP verifies E[27,11]=V_11 and all lower classes. 3^11=177147>=2M. Transfer covers b=11..16380, so 16370 slope classes require no direct search. Remaining 14 slopes are 0..10 (low V_s plus high B=s+d) and 16381..16383 (B=s). The sparse-zero modular recurrence is the one proved in m14-sparse-zero-certificate.md. Eight local workers operate on disjoint classes with fixed per-class seeds.

## Exact modular batched verification
For each retained witness, keep the current trajectory value modulo 2^(remaining steps + m). A legal run of L odd steps is characterized by 2^L dividing x+1. The formula 3^L*((x+1)/2^L)-1 then gives the endpoint modulo 2^(remaining steps-L+m); reduction preserves all later parities and the final residue. At a zero position check even parity and divide, reducing the needed modulus by one binary digit. Induction shows the final reduced endpoint equals T^k(r) mod M and every prescribed parity matches. This avoids growing full intermediate integers and is an independent exact batched check, not a direct unbounded trajectory replay. Candidate sampling is not statistical evidence; every accepted target has a certified witness. Digest is over sorted t and hexadecimal r with newline delimiters; log ordering may vary under parallel execution.

## Lower certificate
The pinned one-zero-gap-output.txt in geometry f0d4c7bddb2887813ddd8ae2297dbe0128e3754b gives row m=16: k=16395, low missing 26170, one-zero distinct 14489, union missing 20380 (including residue 0). This includes the entire allowed low set, so absence and persistence give k*(16)>=16396. 

All 14 exceptional classes completed with 858455 retained exact witnesses. Thus k*(16)=16396. Next prediction m=17 is 32781, with the lower certificate already available. For scaling prefer proof of general gap or a more compressed certificate rather than increasingly costly repeated searches. General exact threshold formula and individual Collatz behavior remain open.
