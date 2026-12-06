# PHAT v0.4b — ecosystem accounting (A/B/C), held-out, shared-infrastructure baselines
Status: NEGATIVE on size. All v0.4 negative results preserved. Euler CI and published Opus sources untouched.

## Setup (measured)
- Corpus: 133 AXLE .lean files (1,209,768 B). Deterministic split by sha256(name): 66 train / 67 held-out.
- Lexicon built on train only: 129 entries, 77-word vocab, 24,777 B raw / 6,240 B xz. Runtime (encoder+decoder+tokenizer) 3,509 B raw / 1,640 B xz.
- .ckfu = header (runtime version, lexicon name@ver sha256 prefix, output sha256 prefix + bytes) + records. No interpreter inside.
- Lossless: all 67 held-out files decode byte-exact (sha256 checked in decode). Verified. Decoded bytes equal the originals, so compile status equals the originals'; no separate compile was run (size-only study).
- Held-out total (xz): raw Lean 213,264 B; PHAT payloads 216,028 B; xz + same-budget dictionary 161,860 B; xz + all-train dictionary 79,352 B; Lean shared library (size model, not compiled) 197,716 B.
- 31 held-out files have <20% block overlap with train ("independent"): raw 89,188; PHAT 92,560; same-budget dict 75,628; all-train dict 60,812; Lean lib 89,444.

## Accounting models (per-package mean, bytes, xz; infra = lexicon+runtime or dictionary/library)
| architecture | infra | A standalone each | B payload only | C, M=20 | C, M=67 | break-even M vs raw |
|---|---|---|---|---|---|---|
| raw Lean+xz | 0 | 3183 | 3183 | 3183 | 3183 | n/a |
| xz + dict (lexicon budget) | 7,104 | 9,520 | 2,416 | 2,771 | 2,522 | 9.3 |
| xz + dict (all train) | 113,048 | 114,232 | 1,184 | 6,837 | 2,872 | 56.6 |
| Lean shared library (model) | 18,480 | 21,431 | 2,951 | 3,875 | 3,227 | 79.6 |
| PHAT lexicon+payload | 7,880 | 11,104 | 3,224 | 3,618 | 3,342 | none (payload larger than raw) |

## Findings (status: measured on this corpus only)
1. Model B (infra already present): PHAT payload is 1.3% larger than raw Lean+xz. It does not win even with the lexicon free. Generic shared-dictionary xz gives 24% (same budget) to 63% (all train) smaller payloads.
2. Model A: PHAT loses everywhere (lexicon is overhead on top of a non-smaller payload).
3. Model C: no break-even for PHAT; a same-budget xz dictionary breaks even at ~9 packages; the all-train dictionary at ~57.
4. Learning curve (train 8/16/33/66 files): PHAT payload total 220.9/220.7/218.0/216.0 KB vs raw 213.3 KB; dictionary baseline 158.8/134.2/103.9/79.4 KB. PHAT improves slowly and has not crossed raw; the dictionary improves quickly.
5. Cause (inference, not tested separately): skeleton holes plus literals break the byte-level repetition xz already exploits; lexicon skeletons (df>=2 blocks) cover little of this corpus.
6. Not shown: an ecosystem advantage on this corpus. The v0.4 payload advantage came from a single regular family and does not transfer to heterogeneous independent files.
7. Limits: one corpus (AXLE, 133 files, mostly single-domain proofs); one tokenizer-level lexicon design; Lean template-metaprogram baseline R3 not implemented (the library model R2 is a size model, not compiled); xz sizes only; verification cost not measured; hash-prefix header cost is small (16 hex) but counted.

## F8 dependency structure (representation demo only)
f8_status.ckfu encodes the run-4 chain state (84 PASS / 1 FAIL / 4 BLOCKED of 89) as one @pass-run record plus @fail and @blocked-by records; the unresolved obligations (HurwitzL8b failing; L8d, L8e, L8g, F8Join blocked, root HurwitzL8b) are explicit. Size: 524 B xz vs 484 B xz for the plain table, so no compression gain. Value claimed: structure is explicit and machine-queryable. Source is run 4 (pre-R5); R5 pass status is unverified. The lexicon euler-status@1 is not implemented in the runtime: demo file is illustrative.

## Discovery benchmark (proposed, not run)
Measure per new problem: share of statements discharged from existing lexicon/library, proof-search time, context tokens, repeated derivations, unresolved obligations, genuinely new reasoning. Needs a held-out set of developments with known prior structure; v0.5 horizontal-compression work provides the vocabulary to test.

## v0.4 graph correction
gen_size_vs_N_v04_corrected.png: hollow markers mark size-only (uncompiled) points N=32,48 for S0/S3/S4; filled = compiled with standard axioms.

## Conclusion
With Lean given equivalent shared infrastructure, PHAT-as-lexicon does not show a measurable size advantage across independent developments here. The four-layer separation is a sound architecture and the decoder is lossless; the compression claim is not supported. Whether a typed, semantic vocabulary (v0.5) helps is untested.
