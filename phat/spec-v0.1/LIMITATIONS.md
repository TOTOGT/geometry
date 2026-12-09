# PHAT v0.1: limitations register

Status codes: OPEN = not addressed; SCOPE = by design in v0.1; NOT TESTED = no measurement exists.

| id | limitation | status |
|---|---|---|
| L01 | The Lean kernel verifies only the formal statement and proof. It does not verify SLU or notation; unrestricted natural-language meaning is not verified by anything here. Demonstrated by `pos_misleading_slu_not_detected_by_lean`, which Lean accepts. | SCOPE |
| L02 | SLU is a controlled, prefix-structured fragment ("the sum of A and B"), unambiguous by construction. It reads stiffly. It is not general language and cannot express most mathematics. | SCOPE |
| L03 | The SLU/math/Lean agreement check is internal consistency: decoders agree with each other through one registry. It does not test fidelity to the intended mathematics. A wrong symbol map applied consistently to all dimensions is not detected (only a map that disagrees with an authored Lean dimension is, n11). | SCOPE |
| L04 | The Lean-side `Iff.rfl` fidelity examples compare text already proven identical by the Python checker, so in v0.1 they add elaboration sanity (names exist, types check), not independent evidence. | SCOPE |
| L05 | Validity: no Lean has been run by the author. Proofs (`by decide`, `omega`, `Iff.intro ...`) and the prelude (`isPrime`, `primeCount` via `decide`) are unverified until the CI run. Any CI failure is a defect of this deliverable. | NOT TESTED |
| L06 | The Python arithmetic cross-check (`pysem`) uses a bounded sample (n ≤ 40) for ∀ statements. It is a sanity check, not a proof. | SCOPE |
| L07 | Readability: no human study. SLU word counts are proxies, not evidence. | NOT TESTED |
| L08 | Fidelity to intended meaning, and "meaning preserved" across a round trip beyond syntactic identity of resolved statements: no test. | NOT TESTED |
| L09 | Identity across independent libraries (Mathlib, Stacks, RP) is not modelled; the Euler `phiSh` collision class is not reproduced. Identity here is registry-local (`context.name`, Lean target, kind, SLU phrase). | NOT TESTED |
| L10 | Definitional equality is claimed by the author and checked only by Lean in CI (`Iff.rfl`/`rfl`); Python cannot decide it. The "syntactic" level is decided locally; "analogy" is recorded and never usable for rewriting. | SCOPE |
| L11 | Proved equivalence is only as good as the supplied Lean proof; again CI only. | NOT TESTED |
| L12 | Language coverage is tiny: Nat only, unary functions, constants, `+`, `*`, five relations, a single ∀. No binders over other types, no sets, no definitions with bodies, no multi-argument functions. | SCOPE |
| L13 | Context model: contexts form a DAG with `extends`; no shadowing, no imports of selected names, no versioning. Ambiguity is always an error; the only disambiguation is qualification. | SCOPE |
| L14 | The auto-encoder folds numeric holes into families but regenerates object ids (`f0_0`...). Round trips compare statements and proofs, not ids. The recursive `{iter F K X}` form is author-written; the encoder does not discover it. | OPEN |
| L15 | Compression: on the demo corpus PHAT is about 14x larger than the Lean baseline once the decoder is counted (compressibility FAIL). The scaling run reaches break-even near 1,000 objects raw / 10,000 after zlib, for one highly regular family. | measured |
| L16 | The Lean baseline is naive (one theorem per object, no macros, no `decide` over a range, no `∀ n < 100`). A Lean-native abstraction would beat family compression on this corpus. The comparison therefore flatters PHAT. | SCOPE |
| L17 | The decoder cost is Python source bytes. A leaner or compiled decoder, or one shared by a whole ecosystem, changes the economics; amortization across corpora is not measured. | OPEN |
| L18 | `piApprox` is an integer stand-in so the demo needs no Mathlib; the context-dependence shown is real, the mathematics of π is not. | SCOPE |
| L19 | No performance work: parsing is quadratic-ish in places (family expansion, symbol lookups). Not tested beyond about 10^5 synthetic rows. | OPEN |
| L20 | gchain and gseries are taxonomies with provisional identifiers; v0.1 neither uses nor models them. Their semantics are unspecified. | OPEN |
| L21 | Lean gate: the error-reason regexes for the four negative Lean controls are my guesses at Lean 4.32 wording and have never met real Lean output. The gate fails closed, so a first CI failure may mean a regex needs adjusting from the logs, not that the control is wrong. Intended-reason checking also requires every error to lie after the PHAT-NEGATIVE-BEGIN marker. | OPEN until CI |
| L22 | The gate's own regression tests use a fake `lean` (tests/fake_lean.py). They verify gate logic only, not Lean behaviour or the output format of `#print axioms` (expected `'name' depends on axioms: [..]` / `does not depend on any axioms`, matched anywhere in the output). | SCOPE |
