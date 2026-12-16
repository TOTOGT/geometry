# translation/corpus

One object model, several adapters, two output trees.

- `core.py`: objects, five separate gates (source, phat, slu, lean, review), content-addressed payload store, dependency graph, validation. Review cannot be promoted without a recorded independent review; a candidate correspondence cannot be reported as verified; synthetic objects must be flagged.
- `adapters.py`: Book VI ledger, E-K package (restricted), synthetic generator. One adapter per source format, not per book.
- `render.py`: deterministic static pages, public and restricted trees, incremental rewrite, manifest, `verify()`.
- `cli.py`: build a hub from real sources. `bench.py`: scale benchmark (see BENCHMARK.md).
- `eventstore.py`, `analyze_runs.py`, `baseline_subset.py`: content-addressed run storage and the conventional baseline for it.

Public and restricted are separated by class on every object; restricted dependency ids are never written into the public tree.
