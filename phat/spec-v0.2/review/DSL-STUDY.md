# Should PHAT be a separate language or a Lean DSL?

Status: study with a working prototype (`lean-native/`, Lean 4.32.0 core, compiled and run on 9 December 2026). The prototype covers a small fragment on purpose. No claim is made that a full native implementation is cheaper or better than the Python reference decoder; the prototype tells us which parts are easy, which are hard, and where the real decision lies.

## 1. What was built

`lean-native/PhatCore.lean` (84 lines, 4,246 bytes) defines, inside Lean, two syntax categories and one command:

- `phatm`: the math dimension (numerals, variables, `+`, `*`, `·`, `=`, `≥`, `∀ n : ℕ,`, unary application `f(x)`).
- `phats`: the SLU dimension (`the sum of A and B`, `the product of A and B`, `the F of X`, `is equal to`, `is at least`, `for every natural number n,`).
- `phat_object NAME { slu: ...; math: ...; lean: ...; proof: ...; }`: elaborates every dimension present to a Lean `Expr`, requires pairwise `isDefEq`, then declares `phat_NAME` and prints its axioms.

Contexts are Lean namespaces. A symbol is an ordinary Lean constant, so its identity is its full name; the SLU word for a symbol is the constant's single-token name (`abbrev double := PhatDemo.dbl` inside `namespace arith`).

## 2. Results (all run)

| capability | Python reference (v0.1/v0.2) | Lean-native prototype |
|---|---|---|
| three dimensions decoded and cross-checked | yes | yes, for the fragment above |
| wrong SLU rejected | `E_SLU_MISMATCH` | `[E_MATH_MISMATCH]` naming the two statements (`negatives/nn1_wrong_slu.lean`) |
| altered Lean statement rejected | `E_LEAN_MISMATCH` | `[E_LEAN_MISMATCH]` (`nn5`) |
| ambiguous symbol (`π` constant in geometry, function in counting, both open) | `E_AMBIGUOUS` | Lean's own `Ambiguous term` listing `counting.π : Nat → Nat` and `geometry.π : Nat` (`nn2`) |
| identity collision | `E_IDENTITY_COLLISION` | Lean's own `` `phat_a` has already been declared `` (`nn3`) |
| unresolved symbol | `E_UNRESOLVED` | Lean's `Unknown identifier` (`nn4`) |
| misleading but consistent SLU accepted (documented limit) | accepted | accepted (`pn6`) |
| context-dependent symbol resolution | registry + DAG of contexts | namespaces and `open`; no new mechanism |
| multi-word SLU phrases ("prime count") | yes | **no**: a symbol's SLU word must be one token |
| families / recursive expansion (compression) | yes | not in the prototype; baseline B in the benchmark shows it is expressible with `elab` |
| relation levels (syntactic, definitional, proved, analogy) | yes | not implemented |
| round trip render(parse(x)) = x for SLU | tested | not implemented (the prototype parses, it does not render) |
| size | 29,839 bytes of Python decoder | 4,246 bytes for the covered fragment (a fraction of the feature set; not comparable as a ratio) |
| trust base | Python decoder plus Lean | Lean elaborator only |

Three of the six error classes are supplied by Lean for free, with better messages than the Python decoder produces. That is the strongest argument for the native route.

## 3. A measured hazard: keyword pollution

Importing the unscoped prototype makes `the, is, of, equal, least, sum, product, number, natural, every, to` reserved words in every file that imports it. `def the := 1` fails with `unexpected token 'the'; expected identifier` (11 of 11 test identifiers failed). A library like Mathlib could not import it.

Mitigation, tested: declaring every rule `scoped` (`lean-native/PhatCoreScoped.lean`) removes the pollution (the same 11 definitions then elaborate) and the syntax is available only under `open scoped PhatNative` (`Demo2.lean` passes; `Demo3.lean`, without the `open`, fails closed with `unexpected token 'for'; expected phats`). The cost is that the SLU front end is only available inside an explicit scope.

## 4. Comparison

| | Separate language (`.ckfu` + decoder) | Lean DSL (library) |
|---|---|---|
| independence from Lean | yes: a second prover could target the same canonical AST | no |
| human authors without Lean | possible | not possible |
| trust base | adds a decoder whose agreement with Lean is itself something to test (the 36 + 11 Python tests exist for this reason) | smaller: the elaborator decides |
| errors | custom, code-tagged | native, with source positions and IDE support |
| symbol identity / ambiguity / collision | re-implemented (registry) | inherited |
| Mathlib | needs a name map per symbol | direct, by name |
| compression | families and `iter` in the decoder | `elab` metaprograms (measured, baseline B) |
| cost of the decoder to every consumer | 29.8 KB of Python plus Python | none beyond Lean (but a Lean library to maintain across versions) |
| risk | a second implementation to keep faithful to Lean | keyword pollution; parser performance; Lean API churn; SLU fidelity limited by Lean's token model |

## 5. What the evidence supports

1. The semantic core of PHAT (one canonical statement, three renderings, equality checked by the elaborator) does not need a separate language. The prototype is evidence of feasibility for a small fragment, not of completeness.
2. Compression does not justify a separate language. The four-way benchmark shows optimized Lean is smaller than PHAT at every size tested once the decoder is counted (see `results/BENCHMARK-v02.md`).
3. The remaining reasons to keep an independent `.ckfu` layer are portability across provers, authoring without Lean, and a controlled SLU fragment with exact parse/render inverses. Whether those justify the cost is a research question, not settled here.

## 6. Recommendation (a proposal, for the author and for review)

Treat "PHAT Lean" as the primary implementation direction: a Lean library, scoped syntax, `phat_object` and symbol commands, with the Python implementation retained as the executable specification and as a differential-testing oracle (every corpus must decode identically in both). Keep `.ckfu` as an interchange format only if a second target or a non-Lean author materializes. This recommendation can be overturned by a larger prototype that fails to reach feature parity (multi-word SLU, relation levels, round-trip rendering are the likely hard parts).

## 7. Not done

Multi-word SLU phrases, SLU rendering, relation levels, families in native syntax, a `phat_symbol` command with an environment extension, delaborators for the math view, Lean-version portability, performance on large corpora. Each is a concrete next step.
