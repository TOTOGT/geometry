# PHAT — foundational statement and architecture (adopted 6 Dec 2026)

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
- v0.4b: see PHAT-V04B report (ecosystem accounting).
