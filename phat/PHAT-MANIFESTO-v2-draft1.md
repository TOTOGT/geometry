# PHAT manifesto v2 — foundational statement, architecture and epistemic map
Merged from PHAT-MANIFESTO.md (v1, adopted 6 Dec 2026) and PHAT-MANIFESTO-v2-ADDENDUM.md; both originals retained unchanged for provenance. This file expresses research ambition, not established results.

> Transmit only what is new. Reconstruct what is known. Verify what is claimed.

Mathematics should not grow in complexity merely because it grows in knowledge. What has been established should become the vocabulary through which the unknown is investigated. PHAT separates accumulated mathematical knowledge from the machinery that interprets it, allowing new mathematical expressions to carry only the information necessary to extend what is already known.

The ultimate ambition is not the compression of mathematical files. It is the compression of the known, so that intelligence can concentrate on the unknown.

## Four permanent layers
| Layer | Function | Distribution |
| --- | --- | --- |
| PHAT runtime | parsing, composition, expansion (encode and decode) | installed once, versioned |
| PHAT lexicon | shared mathematical vocabulary | versioned, hash-referenced, reusable |
| `.ckfu` | mathematical seed and parameters; never carries its interpreter | transmitted independently |
| Lean kernel | formal verification | independent infrastructure |

A `.ckfu` file is a native mathematical information format, not a self-extracting archive. Complexity resides in the shared language, not in each expression.

## Two rules that follow
1. Compression is judged only across genuinely independent developments, with Lean given the same shared infrastructure (libraries, macros, metaprograms, shared dictionaries).
2. The wider benefit (how much of a new problem is discharged from existing knowledge: proof-search time, context use, repeated derivations, unresolved obligations, genuinely new reasoning) is a hypothesis to be measured, not a claim. Status ladder ASSUMED < CITED < PENDING < READ < LOCAL < CI < CERT is never inherited upward.

## Record of results so far (all kept)
- v0.3: PHAT+xz does not beat Lean+xz on the archival Euler package (negative).
- v0.4: standalone, ordinary parameterized Lean and a Lean metaprogram beat PHAT with its interpreter counted (negative); PHAT rule alone is smaller than the Lean metaprogram only if the interpreter is excluded.
- v0.4b: shared-infrastructure size comparison: negative on the tested corpus (PHAT payloads +1.3% vs raw Lean+xz; equal-budget dictionary -24%).
- v0.5 pass 1: retrieval-level only; weak dependency retrieval on AXLE; representation of known vs frontier demonstrated.

## The epistemic map (conceptual, not a measurable partition of mathematics)
Two things must never be conflated: the state of mathematical knowledge, and the state of PHAT's access to it.

| Silo | State of mathematics | Sub-states (PHAT's access / certification) | Operation |
|---|---|---|---|
| I | We know | I-a established and kernel-verified; I-b established but not retrieved by PHAT; I-c established in the literature, not formally verified here | Compress and reuse |
| II | We know that we do not know | II-a identified open questions; II-b conjectures; II-c genuinely unresolved obligations | Investigate and prove |
| III | We do not know that we do not know | undiscovered questions, structures and relationships: an exploratory frontier, not an enumerable database | Explore and discover |

**Search-outcome rule.** An unsuccessful search returns `UNRESOLVED_BY_SYSTEM`, never `UNKNOWN_TO_MATHEMATICS`. A missing dependency, a failed retrieval or a failed proof attempt can mean incomplete retrieval, inadequate automation or missing formalization; it is not evidence that a result is unknown. Only a literature-backed assertion moves an item into Silo II.

Transitions: III -> II discovery; II -> I proof (admitted only through kernel verification). Boundaries stay revisable: a failed proof, discovered error or overlooked hypothesis can move a claim out of Silo I.

Division of labor: formalization consolidates the known; PHAT compresses it; reasoning resolves known unknowns; creativity exposes unknown unknowns; verification governs what enters established knowledge.

> The purpose of compressing knowledge is to liberate intelligence for discovery.
> What we know becomes our language. What we know we do not know becomes our research. What we do not yet know we do not know becomes our frontier.

## Research record
v0.1 reversible encoding (demonstrated); v0.2 composition (prototype); v0.3 structural vs xz (negative); v0.4 generative vs Lean abstraction (negative standalone); v0.4b shared infrastructure size (negative on tested corpus); v0.5 can reusable knowledge reduce mathematical reasoning cost (open; pass 1 retrieval-level, Experiment 3 pilot in progress).
