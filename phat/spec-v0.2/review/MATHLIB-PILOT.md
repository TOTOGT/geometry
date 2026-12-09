# PHAT x Mathlib pilot

Run on 9 December 2026 in a cloud workspace, outside the author's machine. Toolchain `leanprover/lean4:v4.32.0`; Mathlib at tag `v4.32.0` (commit `81a5d257c8e410db227a6665ed08f64fea08e997`), dependencies pinned by `mathlib-pilot/lake-manifest.json`; Mathlib oleans from the official cache (`lake exe cache get`). Results: `results/mathlib-pilot.json`.

## What it does

`examples/mathlib/pilot.ckfu` binds PHAT symbols to real Mathlib constants: `fib` to `Nat.fib`, `fact` to `Nat.factorial`, and the counting-context `π` to `Nat.primeCounting`. It declares 28 objects (three value tables, two recurrences). `python -m phat lean ... --prelude lean/PreludeMathlib.lean` emits the Lean file; `lake env lean` elaborates it.

| check | result |
|---|---|
| `PhatPilot.lean` (28 PHAT objects, each with `#print axioms`) | rc 0; 28 reports; axioms: propext, Classical.choice, Quot.sound only; no `sorryAx` |
| `Bridge.lean`: `PhatDemo.fib n = Nat.fib n` and `PhatDemo.fact n = Nat.factorial n` for all n | rc 0; axioms propext and Quot.sound (fib), propext (fact) |
| negative control: `Nat.fib 12 = 145` by `norm_num` | rc 1, `unsolved goals ⊢ False` |

## What it shows and does not show

It shows that the registry and decoder can sit on top of Mathlib names, that the identity-across-libraries question can be answered by an explicit bridge theorem (this project's own definitions of the two sequences are provably equal to Mathlib's), and that axioms stay within the allowlist. It does not show that PHAT scales to Mathlib's namespace, handles typeclass-polymorphic statements (the language is Nat only, unary functions and constants), or that choosing the bridge is automatic: the two bridge proofs were written by hand. The three families use proof scripts (`norm_num`, `decide`) that happen to work for these numerals. The pilot has run in one cloud workspace; a GitHub workflow (`phat-mathlib.yml`) is ready and has not yet run.

## Reproduce

`bash mathlib-pilot/run.sh` (needs elan, network, about 8 GB of disk).
