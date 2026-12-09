# Why PHAT? Why not Lean alone?

Status: written 9 December 2026 against measurements in `results/BENCHMARK-v02.md`, `results/mathlib-pilot.json` and `lean-native/`. Every number below is copied from those files. This document argues against its own project where the evidence does.

## The short answer

For compression, Lean alone is enough. In the four-way benchmark, optimized Lean (one metaprogram per repeated shape) is smaller than PHAT at every size we tested once the Python decoder is counted, and equal or smaller even when it is not. PHAT does not beat optimized Lean on bytes.

What PHAT is for is a different question: whether one mathematical object can carry three native, mutually checked representations (spoken-language SLU, mathematical notation, Lean) and a registry of identities, so that a corpus can be read, queried and audited without reading Lean. Whether that needs a separate language, or a Lean library, is the open design question. Our prototype and our measurements point toward a Lean library, with the separate language kept as an executable specification and an interchange format.

## What was measured

Four architectures, same mathematical content, same declaration inventory (enforced name by name in Lean: statement types and axiom sets equal):

A explicit Lean; B optimized Lean (an `elab` metaprogram per repeated shape, explicit theorems elsewhere); C manually written PHAT; D PHAT produced automatically from the fully explicit form. Python round trips (D(E(X)) equal to X in ids, contexts, statements, dependencies, proofs, three renderings and relations) hold on every corpus, and all four variants elaborate in Lean 4.32.0 with identical inventories.

| corpus | objects | A | B | C | D (bytes, whole infrastructure) |
|---|---:|---:|---:|---:|---:|
| demo (A+B) | 27 | 3,923 | 3,965 | 36,397 | 35,178 |
| sequences S | 77 | 8,902 | 6,304 | 39,117 | 36,876 |
| synthetic squares | 10,000 | 882,906 | 135,580 | 197,630 | 197,632 |
| synthetic squares | 100,000 | 9,321,289 | 1,643,963 | 1,976,013 | 1,976,015 |

Three findings follow from these rows, and from the artifact-only table in the same file.

1. Against naive Lean (A), PHAT is smaller above a few thousand repetitive objects: 0.22 of A at 10,000 objects and 0.21 at 100,000. That is the v0.1 result, reproduced with a stricter baseline (A now carries the same axiom reports and names that PHAT's emitted Lean carries, so A is larger than the v0.1 baseline).
2. Against optimized Lean (B), PHAT is 1.46 times larger at 10,000 objects and 1.20 times larger at 100,000. B never loses. The reason is mundane: a Lean row list is `2 4 3 9 ...` and a PHAT row list is `(2, 4) (3, 9) ...`, and the decoder is a fixed 32,371 bytes of Python that B does not need.
3. On the hand-written corpus S (recurrences, different subject matter from A, same author), the PHAT artifact alone is 3,668 bytes against 6,304 for B (47.6 against 71.0 bytes per object excluding the prelude). If that saving per object held at scale, the decoder would be paid back near 1,400 objects. This is an extrapolation from 77 objects of one corpus, not a measurement. The synthetic series, where B's flat row lists are denser, shows the opposite sign.

Verification costs, measured on one machine (10,000 repetitive objects, median of three): explicit Lean 26.9 s and 1.07 GB; optimized Lean 25.1 s and 2.14 GB (it needs `import Lean`; at 27 objects its peak memory is 1.52 GB against 0.47 GB); PHAT-emitted Lean 56.4 s and 1.51 GB. PHAT roughly doubles Lean time because each object also emits an `Iff.rfl` check that its decoded statement equals the authored one. That check is the thing PHAT adds; it is not free. PHAT's own decode took 0.28 s and 167 MB at 10,000 objects and 2.8 s and 946 MB at 100,000.

## What Lean alone does not give you (and what it does)

| need | Lean alone | PHAT |
|---|---|---|
| a statement stated three ways, checked equal | possible with a macro; nothing standard does it | built in; checked by elaboration |
| identities with levels (syntactic, definitional, proved equivalence, analogy) and an explicit "this is only an analogy" | no convention | built in; false claims of identity are rejected |
| a controlled spoken-language rendering | no | SLU fragment, parse and render inverse |
| reading a corpus without Lean | no | `expand` emits the explicit three-dimension text |
| compression | yes, and better (B) | worse once the decoder is counted |
| symbol ambiguity, redeclaration, unresolved names | native, good error messages | reimplemented in the registry |
| use of Mathlib | native | by name map; pilot below |
| trust base | Lean | Lean plus a Python decoder that must agree with it |

The Lean-native prototype (84 lines) shows the shared part can live inside Lean: it checks three dimensions of an object, and it gets ambiguity, collision and unresolved-symbol errors from Lean itself. Its limits are measured too: a naive version reserves common English words (`the`, `of`, `sum`) for every importing file (11 of 11 test identifiers failed), and the scoped version that avoids this is available only inside an explicit scope. Multi-word SLU phrases, SLU rendering and relation levels are not implemented there.

## Mathlib

A pilot binds PHAT symbols to real Mathlib constants (`Nat.fib`, `Nat.factorial`, `Nat.primeCounting`) and elaborates 28 objects against Mathlib at tag v4.32.0 with allowed axioms only. Two identity bridges prove that this project's own definitions of fib and factorial equal Mathlib's. It is small, but it removes one limitation: identity across independent libraries is no longer untested for these two sequences.

## What would change this answer

A larger native prototype that reaches feature parity (multi-word SLU, rendering, relation levels, families) at similar size would make the separate language an interchange format only. Conversely, a second prover target, authors who do not write Lean, or an SLU front end that must keep exact parse and render inverses would be evidence for keeping an independent layer. A benchmark against Lean as Mathlib authors actually write it (typeclasses, `simp` sets, `decide` over ranges) is still missing; baseline B is one reasonable optimization, not the strongest possible.

## What we are not claiming

PHAT does not outperform optimized Lean. PHAT does not formalize all mathematics; cumulative formalization at that scale is the long-term research question, and what exists is a 27 to 100,000 object testbed. Nothing here shows that SLU or math text means to a human what the Lean statement says: Lean cannot see SLU, and one control documents that a consistent but misleading sentence is accepted. Readability for humans has not been tested with humans.
