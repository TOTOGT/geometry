# PHAT research record (versioned results; the manifesto itself is version-independent)
## Results v0.3 - v0.4b
- v0.3: PHAT+xz does not beat Lean+xz on the archival Euler package (negative).
- v0.4: standalone, ordinary parameterized Lean and a Lean metaprogram beat PHAT with its interpreter counted (negative); PHAT rule alone is smaller than the Lean metaprogram only if the interpreter is excluded.
- v0.4b: shared-infrastructure size comparison: negative on the tested corpus (PHAT payloads +1.3% vs raw Lean+xz; equal-budget dictionary -24%).
- v0.5 pass 1: retrieval-level only; weak dependency retrieval on AXLE; representation of known vs frontier demonstrated.


## Later versions
- v0.5 pass 1 (retrieval level on AXLE): weak dependency retrieval (top-20 recall <= 9%); known-vs-frontier representation demonstrated. Negative/partial.
- v0.5 Experiment 3 pilot (30 Mathlib targets, arms A/B/C): saturated benchmark; automation solves 14/30; B and C both 16/16 on the rest; no PHAT advantage, small token and check cost for C. Negative and saturated.
- v0.6 cumulative-knowledge pilot: see PHAT-V06-PILOT-REPORT.md.
- v0.7 frontier-engine pilot (3 cycles, A ordinary Lean vs B PHAT): repaired counterexample search validated 14/14 against a Python oracle; prototype schema DivChar proved q=7,9,11,13, refuted q=4, detected q=3,5,15 as established; pilot shows no PHAT advantage (13 vs 13 verified theorems; tokens +1.1%; context bytes read 15.9k vs 20.0k; zero kernel-level cross-cycle reuse); three infrastructure defects documented. See PHAT-V07-FRONTIER-ENGINE-REPORT.md. Negative/inconclusive.

## Design note: CKFU compression language (idea only, 2026-12-09)
- Status: design principle, no experiment and no result. Not a PHAT result; it is not evidence for or against PHAT.
- Principle: natural-language colexification (one word covering several related concepts) is ambiguous and lossy. A compression language for formal mathematics should instead have explicit decoding rules, so that encode -> symbol -> decode reconstructs the structure and preserves mathematical meaning (checkable, e.g. by round-trip through the Lean kernel). See PHAT-SLU-DESIGN-NOTE-2026-12-09-v3.md section 4b; naming in PHAT-NAMING-CONVENTION-2026-12-09.md.
- Prompted by: Jackson et al., Science 2019 (colexification across 2,474 languages). The paper was NOT read by Claude; summarised from a GPT note based on the abstract and a figure. The graph-Laplacian / spectral formulation and the TOGT mapping in that note are GPT's proposed extensions, not findings of the paper.
- Related earlier negative results: v0.4/v0.4b found no size advantage for PHAT payloads when the interpreter/infrastructure is counted; any claim here must pass the same accounting.
- Open question (unverified): how much can a structure change while its essential meaning is preserved? No claim made.
