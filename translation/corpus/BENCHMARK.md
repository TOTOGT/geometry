# Corpus generator benchmark (SYNTHETIC objects)

All objects are synthetic and labelled so; they state no mathematics. Timings are wall clock in a single-core Linux sandbox and are not portable. Search timing is node, not a browser. Reproduce: `python3 corpus/bench.py --sizes 100,1000,10000`.

| objects | full generation s | no-change rerun s | edit a leaf: pages rewritten | edit most-used object (n direct dependents): pages rewritten | public tree MB | restricted tree MB | search index KB | search ms/query | index parse ms | closure of all objects s | deterministic | corruption detected | restricted leaks into public |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 0.02 | 0.01 | 2 of 173 | 17 | 0.9 | 1.0 | 20 | 0.008 | 0.2 | 0.000 | yes | 200/200 | 0 |
| 1000 | 0.12 | 0.06 | 2 of 1699 | 17 | 2.9 | 4.0 | 198 | 0.020 | 0.6 | 0.001 | yes | 200/200 | 0 |
| 10000 | 1.22 | 0.64 | 2 of 16987 | 17 | 22.1 | 33.0 | 2016 | 0.166 | 12.0 | 0.015 | yes | 200/200 | 0 |

## Shared dependency payloads (the PHAT reuse question)

Pseudo-Lean definitions are shared by many theorems. Stored once and referenced, against copied into every object:

| objects | shared bytes | inlined bytes | saving | gzip shared | gzip inlined | gzip saving |
|---|---|---|---|---|---|---|
| 100 | 81647 | 112187 | 27.2% | 13752 | 14128 | 2.7% |
| 1000 | 754588 | 1128703 | 33.1% | 122188 | 127053 | 3.8% |
| 10000 | 7543019 | 11352884 | 33.6% | 1206421 | 1260264 | 4.3% |

Reading: sharing removes about a third of the uncompressed bytes, but gzip already recovers most of that redundancy, so against a compressed baseline the saving is a few percent. Sharing is not a compression result; its value is identity (one object, one hash), selective retrieval and knowing exactly which objects depend on a changed definition.

## What this does not show

- No real-browser load time was measured; the index parse time is node's.
- Synthetic dependency structure (fan-in at most 3, window of 200 predecessors) may differ from real corpora.
- Incremental generation rewrites only pages whose own content, direct dependency content or direct dependents changed; it does not model re-verification of Lean proofs.
- Corruption detection is against a pinned manifest root; without the pinned root a consistent forgery of manifest and files is not detected.
