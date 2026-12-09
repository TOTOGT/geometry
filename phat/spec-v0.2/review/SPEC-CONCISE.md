# PHAT language specification (concise, v0.2)

Normative grammar: `grammar/phat.ebnf`. Reference implementation: `phat/` (Python standard library). Where this text and the code differ, the code and its tests decide, and the difference is a bug in this text.

## 1. Objects and the canonical statement

A source file (`.ckfu`) declares contexts, symbols, objects, families and relations. An object has an id, one or more contexts, a proof (Lean text), and at least one of three dimensions: `slu`, `math`, `lean`. Each dimension present is decoded to one canonical abstract syntax tree (numerals, variables, resolved symbols, application, `+`, `*`, five relations, `∀` over Nat). If several dimensions are present their Lean renderings must be identical, else the object is rejected (`E_SLU_MISMATCH`, `E_LEAN_MISMATCH`, `E_MATH_MISMATCH`). A dimension that is absent is derived. `expand` writes all three; `encode` writes the fewest.

## 2. Contexts and symbols

`context C [extends D, E];` declares a node of a DAG. `symbol s : const|fun1 in C lean "L" slu "words";` binds a name to a Lean constant and an SLU phrase. The same name may denote different symbols in different contexts (`π`). Resolution looks in the object's contexts and their ancestors; several matches are `E_AMBIGUOUS`; none is `E_UNRESOLVED`; `ctx.name` qualifies; there is no shadowing. Wrong arity is `E_ARITY`. Declaring an id or symbol again with a different meaning is `E_IDENTITY_COLLISION`; an identical redeclaration is idempotent, also across files.

## 3. Families and expansion

`family F in C : "template" rows (a, b) ... [ids "x" "y" ...] proof "p";` stands for one object per row. `{0}`, `{1}` fill cells; `{iter f K x}` expands to K nested applications of `f`. Without `ids` the row i object is `F_i`. The encoder folds repeated numeric structure into families, discovers nested application, and preserves ids (an `ids` clause when they do not follow `F_i`).

## 4. Relations and identity levels

`relate R : level in C : "A" ~ "B" [proof "p"];` with level one of `syntactic` (same resolved expression; checked locally), `definitional` (Lean checks `Iff.rfl` or `rfl`), `proved_equivalence` (needs a Lean proof), `analogy` (no proof, emits nothing, not an identity). Claiming a level the expressions do not support is `E_RELATION_CLAIM`.

## 5. SLU

SLU is a controlled prefix-structured fragment: `for every natural number n, ...`; `the sum of A and B`; `the product of A and B`; `the F of X`; `is equal to`, `is at least`, `is at most`, `is less than`, `is greater than`. Parse and render are exact inverses on the fragment. Anything outside it is `E_SLU_SYNTAX`. SLU is not unrestricted natural language; the system makes no claim about meaning beyond agreement with the other dimensions.

## 6. Guarantees and non-guarantees

Local (Python): grammar, resolution, agreement of dimensions, identity rules, round trip D(E(X)) equal to X. Lean (CI or local Lean): each proof elaborates; the decoded statement equals the authored Lean statement up to `Iff.rfl`; only allowed axioms. Not guaranteed: that SLU or math text is a faithful reading for a human; fidelity to intended mathematics; anything outside the covered fragment (Nat, unary functions and constants, `+`, `*`, five relations, one-variable `∀`).

## 7. Error codes

`E_SYNTAX, E_SLU_SYNTAX, E_UNRESOLVED, E_AMBIGUOUS, E_ARITY, E_IDENTITY_COLLISION, E_SLU_MISMATCH, E_LEAN_MISMATCH, E_MATH_MISMATCH, E_RELATION_CLAIM, E_MISSING_PROOF`.
