# Result: adversarial classes A and B (follows PREREG-ADVERSARIAL.md)

2026-12-10. Same 6,000-object corpus and Lean truth procedure as RESULT.md (`-DmaxErrors=1000000`), seed 20261211, 12 mutations per class. Script `adversarial_ab.py`, raw `results/adversarial-ab.json`, log `results/adversarial-ab.log`. Only classes A and B are implemented; C to H are registered and not run.

Class A: a declared edge u to m that the source of u really uses is deleted from the dependency record, then m is mutated. Class B: a spurious declared edge is added (the object does not use m), then m is mutated. Rules compared: declared closure on the intact record, declared closure on the edited record, closure of edges extracted from Lean terms (unaffected by edits to the declared record), and the union of the edited declared closure and the extracted closure.

Sound runs (missed objects, extra objects, summed over the class):

| class | n | declared, intact record | declared, edited record | extracted from Lean terms | union of edited declared and extracted |
|---|---|---|---|---|---|
| A | 12 | 12/12 (0 missed, 54 extra) | 0/12 (146 missed, 23 extra) | 8/12 (48 missed, 54 extra) | 8/12 (23 missed, 54 extra) |
| B | 12 | 12/12 (0 missed, 15 extra) | 12/12 (0 missed, 330 extra) | 8/12 (33 missed, 15 extra) | 12/12 (0 missed, 330 extra) |

## Reading
- Registered expectation confirmed: class A breaks the declared-only rule in every case (the edited record misses real dependents), so soundness of the declared closure depends on the record being complete. This is a precondition, not a property the rule provides.
- Class B is harmless for soundness (spurious edges only over-invalidate; one case added 299 extra objects).
- The extracted rule alone misses objects in some cases of both classes; the missed objects are programme nodes (kinds seen: [3]), which Lean erases and which only the declared record can carry. The union recovers every non-programme miss and fails only where the edited declared record is the one that lost a programme edge (kinds in union misses: [3]).
- Consequence for the design: a sound pipeline needs the declared record cross-checked against extraction (a declared edge set missing an extracted edge is a recording error, detectable cheaply), plus a separate integrity rule for programme edges, which no Lean-side check can recover. Neither claim is verified beyond this corpus and these 24 mutations.

## Limits
Corpus has only definition-chain and tower-theorem structure; instance, universe, notation and namespace classes (D to F) are not representable in it and were not run. Classes C, G, H not run. Counts are small; no bound is claimed.
