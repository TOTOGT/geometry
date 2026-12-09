# PHAT then xz — controlled benchmark (v0.3)

Layering: Lean source → **PHAT** (semantic normalisation: remove what is derivable) → **xz** (bytes). Euler CI untouched. All numbers below were measured in this session.

**Controls.** Same mathematical content: the 88 realised Euler modules (863,067 B of Lean). Identical container: deterministic ustar tar. Identical compressor for every arm: `xz -9e -T1 --check=crc64`. Raw sizes are shown as content bytes and as tar bytes (the tar pads to 512-B blocks).

## Does v0.2 already represent PHAT + xz?
Yes in form, no as a controlled comparison. v0.2 was `tar cJf` at default `-6`, shipped 93 store objects (the 5 patched modules stored a second time) plus every hash, and was compared with a baseline of unrecorded xz settings (159,932 B). Under identical `-9e` the Lean baseline is 162,624 B and v0.2 PHAT is 174,336 B (+7.2%).

## The five arms (bytes)
| # | arm | raw (content / tar) | xz standalone | xz amortized |
|---|---|---|---|---|
| 1 | Raw Lean | 863,067 / 931,840 | – | – |
| 2 | xz(Lean) | | **162,624** | 162,624 |
| 3 | Raw PHAT v0.2 (index + 93 objects + ckfu.py) | 1,382,136 / 1,454,080 | – | – |
| 4 | xz(PHAT v0.2) | | 174,336 | 171,744 |
| 3′ | Raw PHAT v0.3 (slim index + 88 originals + ckfu.py + phatz.py) | 893,434 / 962,560 | – | – |
| 4′ | xz(PHAT v0.3) | | **168,868** | **164,624** |
| 5a | xz(PHAT v0.3 + token lexicon K=2048, 41,197 B / 12,456 B xz) | | 180,484 | 163,784 |
| 5b | xz(PHAT v0.3 + 4.2 MB held-out Lean lexicon, 719,152 B xz) | | 878,480 (payload+lexicon) | 159,328 |
| 5c | same, 12 MB lexicon (1,960,124 B xz) | | 2,118,200 | 158,076 |

*Standalone* = everything shipped (lexicon, interpreters ckfu.py 7,201 B + phatz.py 5,756 B = 4,648 B xz, store, metadata). *Amortized* = payload only, with lexicon and interpreter shared across packages; the lexicon is attributed as xz(lexicon‖payload) − xz(lexicon) (an estimate: a separable stream continuing the lexicon's coder state is not implemented, and the decoder must still decode the lexicon first). With N packages the per-package size is amortized + (lexicon_xz + interpreter_xz)/N. The lexicon is built from a disjoint domain (Stacks algebraic geometry, 12 MB sample), not from the Euler modules.

## Losslessness (SHA-256)
`phatz.unpack` rebuilds from the v0.3 payload: the full index (byte-equal to Euler.ckfu), all 93 store objects, and the 88 realised files (SHA-256 per file equal; manifest `f904dff2964c4f8c4b414ff83ab7cc0c0b8aa0c55c82ce7e33d128a634c901c7`). Lean was **not** recompiled on Euler (CI not touched); byte-identical input implies the same compile input, which is not the same as a fresh verification.

## What PHAT's normalisation removed (v0.2 → v0.3, xz payload 171,744 → 164,624 = −7,120 B)
* patched-module copies re-derived from base + edits: −2,568 (xz already caught most as near-duplicates)
* derivable digests: 93 module hashes, 7 Merkles, 89 cert hash prefixes, `lines=` counts: −4,172 (xz cannot see these: 64-hex strings are incompressible, ~32 B of entropy each, yet each is a function of the content)
* chain import lines regenerated from the index (79 of 88 modules): −380

The only redundancy that byte-level xz could not see was the **derivable digest** class.

## Against xz(Lean)
v0.3 bodies alone compress to 162,204 B (−420 vs xz(Lean)); the slim index costs 3,048 B xz. Net **+2,000 B amortized (+1.2%)**, +6,244 B standalone with the interpreters. That is the price of carrying dependencies, patches, run-1 statuses and compounds, which the Lean arm does not hold. PHAT+xz did **not** beat xz(Lean) on bytes on this corpus.

## Control: the lexicon helps Lean equally
Same lexicons applied to raw Lean (amortized): K=2048 → Lean 161,764 vs PHAT 163,784; 4.2 MB → Lean 157,312 vs PHAT 159,328; 12 MB → Lean 156,048 vs PHAT 158,076. The gap stays +2.0 KB. So the lexicon effect is a general vocabulary prior, **not** a PHAT effect.

## Vocabulary growth
* Held-out Lean text as lexicon (amortized, PHAT payload 164,624): 86 KB → 163,200; 270 KB → 162,368; 1.05 MB → 160,984; 4.2 MB → 159,328; 12 MB → 158,076. Roughly −1.3 to −1.7 KB per 4× growth: slow, log-like, and the lexicon's own xz cost grows linearly (19 KB → 1.96 MB).
* Top-K identifiers: priming and 2-byte-code substitution behave alike (K=512: 164,192 / 164,120; K=8192: 163,504 / 163,684; both together at K=8192: 162,764). Gain ≤ 1.1% and **the same on Lean**.
* In-package vocabulary (dictionary built from the modules themselves): saves 3.2–4.4% of xz (n=88: 162,236 → 157,060, −5,176) but the dictionary costs 9,744 B xz, so net loss at every size tested (n = 11, 22, 44, 88). Absolute savings grow with the package; the relative saving does not.
* Structure-aware reordering (group declarations by identifier-abstracted skeleton, permutation cost counted): net **−10.4 KB on Euler, −7.3 KB on a Stacks sample**. Exact duplicate declarations: 1,513 B (0.18%) in Euler, 0 in Stacks. Euler is not template-heavy.

## Conclusion
Mathematical structure beats byte-level xz here in one place: removing quantities that are functions of other quantities (digests, counts, re-derivable patch results, import lines), worth 4.1% of PHAT's own package and 0 against plain Lean text. The Lean text itself showed no structural redundancy that xz misses: duplicates, near-duplicate modules (max line-Jaccard 0.30) and vocabulary substitution are small, and structural reordering hurts. Vocabulary growth helps both arms alike. PHAT's case therefore rests on what the extra ~2 KB buys (hypotheses, dependency graph, statuses, typed composition), not on beating xz. A corpus with many parametrised theorem families, or an index that embeds digests of much larger content, could change the picture; untested here.

## Not done / limits
One corpus (Euler) for the PHAT arms, one for generality (Stacks, text-only); amortized lexicon cost is an estimate; no zstd-style shared dictionary was used because xz has none; Lean not re-run; the v0.3 container is not yet a single `.ckfu.xz` file with a defined format; tar padding inflates raw sizes (content bytes given).
