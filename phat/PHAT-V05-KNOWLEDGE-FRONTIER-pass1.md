# PHAT v0.5 — knowledge frontier, pass 1 (Experiments 1–2, retrieval level only)
Status: partial. v0.4/v0.4b preserved in full as negative size results. Euler CI and published Opus untouched.
Not done: Experiment 3 (AI-assisted proof benchmark), Experiment 4 (composition), any Lean compilation, vocabulary-maintenance cost. No claim is made on discovery or reasoning-cost reduction.

## Experiment 1 — typed vocabulary from AXLE declarations (status: READ, parsed not compiled)
- 133 files -> 2,703 declarations (1,339 theorem + 107 lemma, 1,017 def, 213 structure, 15 inductive, 15 abbrev); split by file as in v0.4b: 1,258 train / 1,445 held-out.
- Entry fields: id (hash of file|name|statement), kind, name, normalized statement, symbol set, dependencies (unique-name references resolved within corpus), provenance (file), status (READ for all; nothing is CERT).
- Limits: parser is regex-level; hypotheses are not separated from the conclusion; name resolution counts a dependency only when the short name is unique corpus-wide; Mathlib dependencies are outside the vocabulary.

## Experiment 2 — frontier on 729 held-out theorems/lemmas (proofs hidden, statements kept)
- Ceiling from the true proofs: only 130/729 (17.8%) reference a train declaration; 112 reference same-file declarations (intra-development, not retrievable knowledge); 502 (68.9%) reference neither. The corpus has little cross-file reuse, so it is a weak testbed for a knowledge-reuse claim.
- Exact statement match to a train statement: 375/729 (51.4%). But 295 of these also have a byte-identical proof in train, 42 of 60 files are affected: this is version duplication inside AXLE, not discharge by independent knowledge. Statement match with a different proof: 80. Statement novel vs train: 250 (34.3%).
- False semantic matches: 526 held theorems share a name with a train declaration; 55 (10.5%) have a different statement, so name-based reuse would be wrong in those cases. Statement-level ids avoid this by construction.
- Retrieval of a true cross-split dependency from the statement alone (130 queries, candidates = 1,0xx train theorems/lemmas/defs): untyped identifier overlap (B) recall@1/5/20 = 0.8% / 2.3% / 6.2%; PHAT typed score (C) = 0.8% / 3.1% / 9.2%; random @20 about 1.7%. C > B at @20 by 3 points on 130 queries (about 4 queries), not shown to be significant. Both are poor.
- Frontier representation: frontier_held.ckfu lists @known (statement id -> train id) and @frontier records (first 400 held theorems: 183 known, 217 frontier). The "known" count is inflated by duplication above. Its lexicon is illustrative.

## Reading
1. The architecture can state which obligations are discharged by a registered statement and which remain, with provenance and status. That is representation, demonstrated.
2. Statement-only retrieval of real dependencies is weak (<=9% @20); the typed score is a small, unproven gain over untyped overlap. No evidence yet that a PHAT vocabulary reduces re-derivation.
3. The AXLE corpus is a poor test of cross-development reuse (self-contained files, heavy version duplication). A fair Experiment 3 needs a corpus with real cross-file dependencies (Mathlib itself, or the Euler chain) and Lean-checked targets.
4. An unresolved obligation here may be incomplete retrieval, not an unknown theorem.

## Proposed next pass (needs your go-ahead; compute and corpus choice)
Experiment 3 on Mathlib-dependent targets with the cloud Lean 4.32 + Mathlib 81a5d257: hide proofs, give conditions A (exact?/library search), B (LLM + library), C (LLM + vocabulary + frontier), same budget, Lean-checked, record time/tokens/false matches/vocabulary cost.
