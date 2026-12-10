# Registration: adversarial mutation suite for incremental re-verification (written before any run)

2026-12-10. Purpose: test the soundness claim (truth subset of predicted set) under mutations designed to break declared dependency edges, not sampled from the generator's own mutation class. The 50/50 result of SPEC-AND-PREREG.md applies only to that class; this suite probes what it did not.

## Soundness definition (unchanged)
Truth T = objects that fail to compile or depend on `sorryAx` after the mutation, measured with Lean at `-DmaxErrors=1000000`. Predicted R = reverse closure over declared edges of the mutated object. Sound if T is a subset of R. Separate reporting of four dependency layers: declaration (statement uses), elaboration (instances, universe levels, auto-bound), programme (declared, erased by Lean), environment (imports, namespaces, options).

## Mutation classes (each on at least 10 objects chosen by seeded draw, seed 20261211, strata by fan-out as before)
A. Under-declared edge: delete one declared edge whose use remains in the source; then mutate its target.
B. Contradicting edge: declare an edge to an object the source does not use; mutate that object (expected: over-invalidation only).
C. Statement versus value: change a theorem statement (downstream breaks) versus only its proof (downstream must not break); predicted sets must differ by class.
D. Instance change: replace an instance used implicitly (not named in the source term).
E. Universe or implicit-argument change on a definition.
F. Notation, namespace or `open` change affecting resolution of later names.
G. Programme-edge mutation: change a declared programme node's value where Lean erases the use.
H. Import-level change: mutate a module imported but declaring nothing used.

## Rules
1. Truth is measured, never assumed. Any class where truth cannot be measured is reported as not measured.
2. Expected outcomes before running: A fails soundness by construction (the declared edge set is missing a used edge); C, G, H are the cases where declared-only closure is expected to hold or over-approximate; D, E, F are the cases where the declared edges may under-approximate. These expectations are registered so that a surprise in either direction is visible.
3. Report counts of missed, extra and exact per class; no pooling that hides a class failing.
4. A class that fails is a finding about the declared-edge extraction (what must be added to the dependency record), not a failure to be hidden. The 5.8 percent rule-of-three bound is restated per class only if the class has zero misses over at least 10 trials.
5. No change to the frozen harness; the suite adds a separate script.
