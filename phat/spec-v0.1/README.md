# PHAT v0.1: executable reference implementation

PHAT is a formal language whose sources are `.ckfu` files; SLU is its spoken language. Each mathematical object carries three native dimensions of one canonical statement: SLU, mathematical notation, and Lean. This directory is an interpreter (Python standard library only), not a design note.

```
python -m unittest discover -s tests -v      # 36 tests: grammar round trips, 3-dimension decoding, negative controls, CI-gate regressions
python -m phat check examples/arith.ckfu examples/corpus_b.ckfu
python -m phat expand examples/arith.ckfu    # explicit three-dimension form (deterministic decoder output)
python -m phat encode examples/arith.ckfu    # compressed form (symbol table + terse objects + families)
python -m phat lean examples/arith.ckfu examples/corpus_b.ckfu --out out   # Lean files for CI
python -m phat metrics                       # six properties, PASS / FAIL / NOT TESTED
python -m phat bench                         # compression with decoder + prelude counted
```
Layout: `grammar/phat.ebnf` (grammar), `phat/` (ast, expr, slu, registry, ckfu, emit, pysem, metrics, bench, cli), `examples/` (corpora A and B, 11 negative controls), `lean/Prelude.lean` (core Lean only), `.github/workflows/phat-ci.yml` + `scripts/run_lean_checks.py` + `ci/lean-inventory.json` (fail-closed Lean gate in GitHub CI), `results/RESULTS.md`, `LIMITATIONS.md`.

What is checked locally: parsing, context-dependent resolution (the symbol `π` is a constant in `geometry` and a function in `counting`), rejection of unresolved symbols, ambiguous contexts, arity errors, incompatible identity collisions (also across files), misleading SLU, altered Lean statements, mis-classified relations (syntactic / definitional / proved equivalence / analogy), and round-trip reconstruction. What is not checked locally: Lean elaboration and proofs (CI). The kernel does not verify unrestricted natural-language meaning; see `LIMITATIONS.md`.
