# PHAT manifesto v2 — foundational statement, architecture and epistemic map
FROZEN v2. Merged from PHAT-MANIFESTO.md (v1, adopted 6 Dec 2026) and PHAT-MANIFESTO-v2-ADDENDUM.md; originals and the pre-freeze draft (PHAT-MANIFESTO-v2-draft1.md) retained for provenance. Expresses research ambition and method, not established results.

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

## The epistemic map (conceptual, not a measurable partition of mathematics)
Two things must never be conflated: the state of mathematical knowledge, and the state of PHAT's access to it.

| Silo | State of mathematics | Sub-states (PHAT's access / certification) | Operation |
|---|---|---|---|
| I | We know | I-a established and kernel-verified; I-b established but not retrieved by PHAT; I-c established in the literature, not formally verified here | Compress and reuse |
| II | We know that we do not know | II-a identified open questions; II-b conjectures; II-c genuinely unresolved obligations | Investigate and prove |
| III | We do not know that we do not know | undiscovered questions, structures and relationships: an exploratory frontier, not an enumerable database | Explore and discover |

**Search-outcome rule.** An unsuccessful search returns `UNRESOLVED_BY_SYSTEM`, never `UNKNOWN_TO_MATHEMATICS`. A missing dependency, a failed retrieval or a failed proof attempt can mean incomplete retrieval, inadequate automation or missing formalization; it is not evidence that a result is unknown.

**Entry into Silo II.** Silo II holds (a) questions recognized as open in the literature and (b) questions or conjectures newly formulated within PHAT. A newly formulated conjecture may enter Silo II without being a previously recognized open problem; its novelty status stays `unverified` until checked against prior mathematics. `UNRESOLVED_BY_SYSTEM` items are tracked separately and are not Silo II until a literature-backed or explicitly formulated statement exists.

Transitions: III -> II through discovery; II -> I through mathematical proof. Admission into PHAT's certified knowledge base requires kernel verification; mathematical knowledge (Silo I) and formal certification are distinct, so established-but-uncertified results (I-c) belong to Silo I without being certified. Boundaries stay revisable: a failed proof, discovered error or overlooked hypothesis can move a claim out of Silo I.

Division of labor: formalization consolidates the known; PHAT compresses it; reasoning resolves known unknowns; creativity exposes unknown unknowns; verification governs what enters established knowledge.

> The purpose of compressing knowledge is to liberate intelligence for discovery.
> What we know becomes our language. What we know we do not know becomes our research. What we do not yet know we do not know becomes our frontier.


## Scientific methodology
PHAT is a research programme whose claims are measurable hypotheses, tested by reproducible experiments, with negative results preserved. The programme does not depend on winning any particular compression or retrieval benchmark. It proposes an architecture in which established knowledge becomes infrastructure for subsequent discovery: an expandable, compositional language of accumulated mathematical knowledge.

PHAT is evaluated not only on how efficiently it solves problems but on how effectively it carries knowledge forward, through three questions:
| Silo | Experimental question |
|---|---|
| I - Known | Does accumulated knowledge reduce subsequent reasoning costs? |
| II - Known unknowns | Does PHAT isolate unresolved obligations more precisely? |
| III - Unknown unknowns | Does exploration expose meaningful questions that no arm was explicitly instructed to investigate? |

Conceptual long-term metric (not yet operational; counting theorems alone does not measure knowledge): the marginal cost of extending verified knowledge, MC_n = (change in reasoning cost) / (change in verified knowledge).

This manifesto is independent of implementation versions. Versioned results live in PHAT-RESEARCH-RECORD.md.
