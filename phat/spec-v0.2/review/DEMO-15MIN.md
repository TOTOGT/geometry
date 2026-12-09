# Fifteen-minute technical demonstration

Audience: a Lean specialist who has not seen PHAT. Aim: show what is built, show it failing in the right places, say plainly what is not shown, and ask the design question. All commands run from `phat/spec-v0.2`. Have `results/BENCHMARK-v02.md` and `phat/demo.html` open.

| min | what | command or page | what to say |
|---|---|---|---|
| 0 to 2 | The question and the claim we are not making | `review/BRIEF-2pp.md`, first section | Cumulative formalization at scale is the objective. We do not claim to beat optimized Lean, and we do not claim to formalize all mathematics. This is a measured testbed. |
| 2 to 5 | One object, three representations | `phat/demo.html` (object fib_rec, then pi_ge_three) | Same statement in SLU, notation and Lean, decoded to one canonical form. `π` is a constant in one context and a function in another. |
| 5 to 7 | Breaking it | the "Break it on purpose" buttons; then `python -m phat check examples/negative/n01_ambiguous_symbol.ckfu` | Ambiguity, altered Lean, wrong SLU, unresolved symbol are all rejected with a named code. Then the honest limit: a consistent but misleading SLU sentence is accepted (the Lean control `pos_misleading_slu_not_detected_by_lean`; the native pilot `pn6`). |
| 7 to 9 | What Lean actually checked | `scripts/reproduce.sh` (gate, about 30 s); `review/LEAN-VERIFICATION-SCOPE-v0.1.md` | Fail-closed gate: inventory, per-theorem axioms, negative controls that must fail for the intended reason. We found and fixed two defects in our own gate before trusting it (`results/gate-defect-repro.md`). |
| 9 to 12 | The benchmark, including the part that goes against us | `results/BENCHMARK-v02.md` | Four architectures, same content, enforced equal in Lean. Optimized Lean is smaller than PHAT at every size once the decoder is counted. Against naive Lean PHAT wins above a few thousand objects. PHAT roughly doubles Lean time because of the identity check. |
| 12 to 14 | Native Lean and Mathlib | `python scripts/run_native_checks.py`; `results/mathlib-pilot.json`; `review/DSL-STUDY.md` | An 84-line prototype checks three dimensions inside Lean and gets ambiguity and collision errors from Lean. Keyword pollution is real (11 of 11 identifiers failed) and scoping fixes it. Mathlib pilot: 28 objects against Mathlib, with bridge theorems. |
| 14 to 15 | The question | `review/BRIEF-2pp.md`, "The decision we want help with" | Should this be a Lean library with the Python decoder as specification? Which optimized-Lean baseline would you regard as fair? How should identity across libraries be stored? |

Before the call: run `scripts/reproduce.sh` once, confirm the output matches `SHA256SUMS`; do not run the benchmark live (25 minutes). If something fails live, say so and show `results/` instead; do not re-run until it passes.
