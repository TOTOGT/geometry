# PHAT / .ckfu — semantic layer, design and prototype report (v0.2)

G6 LLC · experimental · independent of the Euler CI (no Euler source was touched, no workflow launched).
Status of everything below is stated by the ladder in §5. "Verified" means only what a section says it means.

## 1. Result in one paragraph
A working semantic prototype (`phat.py`, 15 KB, stdlib only) type-checks compositions of the dm³ operators C, K, F, U, G taken from two different Opus sources, rejects ill-formed compositions, derives new propositions from registered laws, emits each derivation as a Lean theorem, and propagates the weakest evidence status through every derivation. Three derived theorems were compiled against a transcription of the Opus operators (Lean 4.32.0, standard axioms only). A planted false law was derived by the interpreter and refused by Lean. **Compression itself is not demonstrated at dm³ scale (§7).** The Euler symbol remains PENDING.

## 2. Alphabet (§1 of the brief)
Letters have no meaning outside a **reading**. Signatures are quoted from the Lean source, not reconciled. Where sources differ, the symbols are distinct (`C@colony` ≠ `C@state`).

| symbol | signature (as in source) | source | note |
|---|---|---|---|
| `C@colony` | Colony → Finset HexCoord | DM3Bridge.lean:99 | "Compress": coordinate footprint |
| `K@colony` | Finset HexCoord → Finset HexCoord | :103 | hex-neighbour closure |
| `F@colony` | Finset HexCoord × ℕ → Finset Cell | :107 | lift coords to cells at a stage |
| `U@colony` | Colony × Finset Cell → Colony | :111 | union with the **original** colony: G is a fan-out, not a pipeline |
| `C@state` | State → State | dm3_operators.lean:57 | "Contact constraint" (z := r²θ), State = ℝ³ |
| `K@state` | State → State | :62 | Reeb flow, z := z+1 |
| `F@state` | ℝ × State → State | :68 | Whitney fold at κ (curried) |
| `U@state` | ℝ × State → State | :74 | gradient unfold toward r₀ (curried) |
| `K@gate`, `F@pointwise`, `F@coupling` | Field → Field | CLAUDE.md only | zeolite reading; **Lean file not read**; `Field` is an abstract sort |
| `G@state(k,r0,x)`, `G@colony(c,s)` | State; Colony | :75 ; :115 | **defs** = named compositions, not operators, not axioms; different arities |

Same letter, different mathematics: C is "Compress" in one file and "Contact constraint" in another; K is a neighbour closure, a Reeb shift, or a 0/1 gate; F is a stage lift, a Whitney fold, a pointwise fold or coupling∘onsite; U is a union or a gradient step. PHAT keeps all of them and never identifies them. Not done: the AXLE lexicon, Theorem 5.3 (cited only), Colony laws (none exist in the sources read).

## 3. Grammar (§2)
```
lexicon  ::= (op | law | thm | def | sym | adapt | app | cert)*
op   NAME@reading in="T;T;…" out="T" decl=LEANNAME status=S [tags="…"] [src=…]
law  NAME kind=rewrite  vars="?x:T" lhs=TERM rhs=TERM decl=… status=S
law  NAME kind=commute  a=OP b=OP [need_a="tags" need_b="tags"] decl=… status=S   # ∀t. a(b t)=b(a t), only if tags present
law  NAME kind=noncommute a=OP b=OP decl=… status=S witness=…                      # ∃t. a(b t)≠b(a t)
thm  NAME about=SYMBOL hyps="…" concl="…" decl=… status=S
def  NAME vars="x:T;…" body=TERM                     # macro-expanded before typing
cert NAME target=DECL basis=transcript|published result=PASS|FAIL lean-sha256=H axioms=…
term ::= ident | "(" op term* ")"
claim ::= term "=" term | term "!=" term             # "=" universal identity; "!=" existential non-identity
```
A symbol carries: domain and codomain (`in`/`out`), type (reading-qualified), required hypotheses (`thm hyps`, law `need_*` tags), established properties (only via registered `law`/`thm`), dependencies (`decl`, `src`), permitted transformations (the laws), verification status (`status` + `cert`). Composition is **type-checked, not concatenated**: arity, argument types and reading are all enforced.

## 4. Semantic operations
* **type** — well-typed ≠ proved. Prints operators and their statuses and "propositions proved about this term: none".
* **claim A = B** — bidirectional search over single rewrite steps by registered laws (depth 6). Verdicts: PROVED (a derivation exists), REFUTED (derivation of the opposite, or a registered witness), UNDECIDED (nothing assumed). A commute law applies only if both operators carry the tags the law requires.
* **emit** — each PROVED claim is emitted as a Lean `theorem … := by calc … rw [law]`; the interpreter's PROVED is a derivation, **not kernel evidence** until the emitted text is compiled and a `cert` with its sha256 is in the ledger.
* **app** — theorem composites (Euler): discharges hypotheses, requires an explicit adapter when types coincide only by definitional unfolding, status = weakest link.

## 5. Status ladder and propagation (§5)
`ASSUMED < CITED (source not read) < PENDING < READ (text read, not kernel-confirmed here) < LOCAL < CI < CERT`.
Each claim gets **two** statuses: against the *published* Opus declarations and against the *compiled transcript*. Rules: weakest operator/law status; capped at PENDING until its own emitted Lean is compiled and certified; CERT only through a final axiom gate. Observed:
* Published `dm3_operators.lean` **does not compile** under Lean 4.32 / Mathlib 81a5d257 (noncomputable defs, "No goals" after `simp`, parse error at l.115; written for an older toolchain). So no claim about the published declarations exceeds PENDING here.
* Transcript (`Opus_dm3_transcript.lean`: definitions and theorem statements verbatim, `noncomputable section` added, proof bodies re-derived): C₃,K₃,F₃,U₃ and the three theorems compile, axioms `[propext, Classical.choice, Quot.sound]`.
* `G₃_two_laws`: published PENDING; transcript LOCAL. The gate/pointwise claim: CITED on both (cap from a source not read). `(U (K x)) = (K (U x))`: operators LOCAL yet **UNDECIDED** — checked definitions are not a theorem. Euler: derived **PENDING** (weakest: THETA modules FAIL/BLOCKED in R1, adapter not compiled). Euler R1 stays 60 PASS / 2 FAIL / 27 BLOCKED; R2 outcome not read here.

## 6. Generative expressions and controls (§3, §4)
* Valid, new: `G₃ κ r₀ x = U₃ r₀ (K₃ (F₃ κ (C₃ x)))` (the Opus states only the prose corollary that F,K commute, not this reordered chain) derived by `F₃_K₃_commute`, emitted, compiled (`G₃_eq_U_K_F_C`). Also `G₃_two_laws`, which needs idempotence and commutation.
* Rejected: `U@colony` with one argument (arity); `F@state k (C@colony c)` (reading/type); `G@state c s` (arity); `F@colony c …` (Colony where coordinates required).
* **False commutator.** `K@gate (F@pointwise f) != F@pointwise (K@gate f)` is well typed; PHAT REFUTES it (derives equality via `gate_commutes`, status CITED). The `=` form is PROVED at CITED. With `K@gate`/`F@coupling` the equality is REFUTED by the witness law. State reading: `F,K` "do not commute" is REFUTED by `F₃_K₃_commute`; `C,K` commute is REFUTED by the witness law.
* Mutation 1: remove the `f0=0` tag → the same equality becomes UNDECIDED. Mutation 2: plant a false commute law for C,K → the interpreter derives it (status ASSUMED) and **Lean rejects** the emitted proof (`Unknown identifier`). The kernel, not the interpreter, is the backstop.
* Not controlled: a false law whose cited declaration exists but says something else; the interpreter does not check that a law's `decl` states what the law claims. Review of the lexicon remains a trust base.

## 7. Measurements (§6) — reported separately, nothing externalized is counted as removed
| | dm³ case (`G₃_two_laws`) | Euler |
|---|---|---|
| compressed expression | 103 B claim string | `app Euler = RED . THETA . RP` = 28 B (+ 942 B of sym/adapt/app lines) ; Euler.ckfu index 26,859 B |
| lexicon | 4,123 B | (above, plus the same interpreter) |
| proof store | transcript 1,242 B; originals 10,150 + 12,191 B | 1,348,076 B store; 862,976 B source; xz of sources 159,932 B |
| emitted expansion | 341 B Lean, 2 rewrite steps | 88 files, 863,900 B (verified round trip, earlier) |
| expansion cost | 0.03 s | 0.17 s |
| verification cost | 1.4 s Lean (with Mathlib import), 3 theorems | not reduced; 1,223 s for 51 of 88 modules locally (4.32, stalled); CI wall time not read |
| standalone package (xz) | 8,356 B with interpreter; 3,172 B without | 179,580 B (index+semantic+store+interpreters) |

Reading it honestly: at dm³ scale the 103-byte expression expands to 341 bytes and the package is larger than the theorem it yields — **no compression**; the lexicon is a fixed cost that pays only over many claims. For Euler the standalone package (179,580 B) is **no smaller than plain xz of the sources (159,932 B)**; what PHAT adds is structure (deduplication, hashes, status, hypotheses), not information removal. Verification cost is untouched by symbolic reference.

## 8. Limitations and not verified
Small rewrite engine (depth 6, no unification beyond tags); `!=` is existential; noncommute laws refute only exact head shapes; Lean emission covers rewrite/commute laws only; interpreters exercised by me, not independently reviewed; transcript is not the Opus file; colony file compile not attempted; AXLE mining not done; Euler R2 not read here (a later check is needed); the Euler symbol is not certified.

## 9. Reproduce
`./run_demos.sh > RESULTS.txt`; Lean: `LEAN_PATH=… lean Opus_transcript_plus_derived.lean` → `lean-axiom-report.txt`.
