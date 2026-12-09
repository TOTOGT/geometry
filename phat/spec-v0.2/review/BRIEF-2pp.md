# PHAT: a testbed for cumulative formalization at scale

Technical research brief. Pablo Nogueira Grossi, dm3-lab (G6 LLC). 9 December 2026. Code, tests, hashes and instructions: `phat/REVIEW.md`.

## Question

Formalized mathematics accumulates in libraries that are large, correct and hard to read, query or reconcile across authors. Can a corpus carry, for every object, three native and mutually checked representations (a controlled spoken-language form SLU, mathematical notation, Lean), a stable identity with explicit levels of sameness, and a compact encoding, so that cumulative formalization at the scale of mathematics as a whole becomes an engineering problem we can measure rather than assert? The long-term objective is the scale. What exists today is a small, inspectable testbed.

## What exists

PHAT is the formal language; `.ckfu` is its source file extension; SLU is its spoken language; PHAT Lean is the Lean-specific implementation. v0.1 (tagged, frozen) is a Python standard-library interpreter with a grammar, parser, deterministic decoder, identity registry with context-dependent symbols (`π` is a constant in `geometry` and a function in `counting`), eleven error codes, eleven negative controls, and 36 tests. A fail-closed Lean gate checks a declaration inventory, a per-theorem axiom allowlist, and that each negative control fails for its intended reason. v0.2 adds identity-preserving encoding (D(E(X)) equals X including ids), a four-architecture benchmark, a Mathlib pilot and a Lean-native prototype; 47 tests.

## Evidence, with its limits

Lean 4.32.0, core only unless stated. v0.1 corpus: 29 theorems elaborate with allowed axioms; four ways of breaking decoding are caught by Lean; Lean accepts a consistent but misleading SLU sentence (documented, not a catch). v0.2 corpora: 85 theorems, same gate. Four architectures (A explicit Lean, B optimized Lean with one metaprogram per repeated shape, C manual PHAT, D automatic PHAT) have identical inventories, statement types and axioms in Lean on every corpus tested (27 to 10,000 objects; 100,000 by size only).

Compression: with the Python decoder counted (32,371 bytes), PHAT is smaller than naive Lean above a few thousand repetitive objects (0.22 of explicit Lean at 10,000) and larger than optimized Lean everywhere tested (1.46 times at 10,000; 1.20 times at 100,000). PHAT therefore does not beat optimized Lean. Verification: PHAT-emitted Lean takes about twice the Lean time of explicit Lean at 10,000 objects (56.4 s against 26.9 s) because each object carries an `Iff.rfl` identity check; optimized Lean needs 2.1 GB against 1.1 GB.

Mathlib: 28 objects bound to `Nat.fib`, `Nat.factorial` and `Nat.primeCounting` elaborate against Mathlib at tag v4.32.0; two bridge theorems prove this project's own definitions equal Mathlib's. Native Lean: an 84-line prototype checks three dimensions of an object inside Lean and obtains ambiguity, collision and unresolved-symbol errors from Lean; a naive version reserves English words globally (measured), a scoped version does not.

## What is not shown

That PHAT outperforms optimized Lean (it does not on bytes). That SLU or math text means to a human what the Lean statement says (no oracle; Lean cannot read SLU). Readability with human readers (untested). Independence of corpora (authored by the project; Mathlib pilot is a first step). That the interesting costs scale: decoding 100,000 objects took 2.8 s and 946 MB; Lean timings beyond 10,000 objects were not measured. That all mathematics can be formalized this way: that is the research objective, not a result. CI evidence for v0.1 is a separate GitHub Actions artifact to be read alongside the local reproduction; v0.2 and the Mathlib workflow have not yet run in CI.

## The decision we want help with

Whether PHAT Lean should be a Lean library (scoped syntax, `phat_object`, `elab` families), keeping the Python decoder as an executable specification and differential oracle, with `.ckfu` retained only as an interchange format. Our prototype reaches parity for a small fragment; multi-word SLU, SLU rendering and relation levels are the likely hard parts. We would value a view on keyword scoping for a spoken-language syntax category, on how identity across libraries should be stored, and on which optimized-Lean baselines you would regard as fair.

## Reproduce

`phat/spec-v0.2/scripts/reproduce.sh` (tests, gate, native pilot; `--bench` for the four-way benchmark, about 25 minutes; `--mathlib` for the pilot, about 8 GB). Pinned: Lean v4.32.0, Mathlib v4.32.0 with `lake-manifest.json`, Python standard library. SHA-256 sums: `phat/spec-v0.2/SHA256SUMS`.
