# PHAT v0.2: reference implementation, benchmark and pilots

PHAT is a formal language whose sources are `.ckfu` files; SLU is its spoken language; PHAT Lean is its Lean-specific implementation. v0.1 (`../spec-v0.1/`, tag `phat-v0.1-baseline`) is frozen. This directory is v0.2. External readers start at `../REVIEW.md`.

```
scripts/reproduce.sh             # tests, Lean gate on corpora A+B+S, native pilot, consistency (about 1 minute)
scripts/reproduce.sh --bench     # plus the four-architecture benchmark (about 25 minutes)
scripts/reproduce.sh --mathlib   # plus the Mathlib pilot (needs elan, network, about 8 GB)
python3 -m unittest discover -s tests -v     # 47 tests
python3 -m phat check examples/arith.ckfu examples/corpus_b.ckfu examples/structures/sequences.ckfu
python3 -m phat expand|encode <files>        # explicit three-dimension form | compressed form (ids preserved)
python3 -m phat lean <files> --prelude lean/PreludeV2.lean --out out-v02
python3 -m phat.bench4 --out results/benchmark-v02.json      # four architectures, Lean required
```

What changed since v0.1: the encoder preserves object ids and discovers nested application (`tests/test_codec.py`, L14 closed); the lexer is linear (L19, found by the scaling run); `family ... ids` clause in the grammar; `lean/PreludeV2.lean` adds `fib`, `tri`, `fact`; `examples/structures/sequences.ckfu` is a second corpus (recurrences); `phat/bench4.py` builds and checks four architectures (A explicit Lean, B optimized Lean, C manual PHAT, D automatic PHAT); `lean-native/` is a Lean-native prototype with controls; `mathlib-pilot/` binds symbols to real Mathlib constants; `ci/lean-inventory-v02.json` and two GitHub workflows.

Results files: `results/BENCHMARK-v02.md` (generated from `results/benchmark-v02.json` by `scripts/make_benchmark_md.py`), `results/mathlib-pilot.json`, `results/local-run-v01-corpus/` (a local Lean run of the v0.1 corpus; not the CI record), `results/RESULTS-v0.1.md` and `results/benchmark.json` (v0.1 series, unchanged: decoder 29,839 bytes; the v0.2 decoder is larger because the encoder gained features). `LIMITATIONS.md` has 24 numbered limitations with status. `review/` holds the external-review documents.

Pins: `lean/lean-toolchain` (`v4.32.0`), `mathlib-pilot/lakefile.toml` and `lake-manifest.json` (Mathlib `v4.32.0`). Python: standard library only. Lean and Mathlib were run in a cloud workspace on 9 December 2026; the Python interpreter and the Lean toolchain are not counted in any size figure.
