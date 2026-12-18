# Declaration-level dependency tracer (PHAT LƎ∀N SLU)

Supplied by another agent as `Opus-Dependency-Trace.zip` (sha256 3f39ddd8...10a7); stored unmodified in
`book6/lean-receipts/dependency-trace-2026-12-18/`. The copies here (Trace.lean, Dump.lean, Control.lean, check.py, controls.py,
roots.txt, replay.sh) are byte-identical to the stored ones; a test enforces that.

What it does: reads the compiled Lean environment and writes, for each registered theorem, the constants its statement and proof
mention, transitively (library internals and generated constants included). `check.py` compares graph reachability with
`Lean.collectAxioms`, requires every reachable axiom to be propext, Classical.choice or Quot.sound, and requires the registered roots to be
exactly the expected names. `controls.py` holds four adversarial controls (a clean theorem is accepted; an axiom reached through an
intermediate theorem, a wrong root name and a duplicate expected name are rejected).

It runs ALONGSIDE `tools/axiom_gate.py`, not instead of it. Neither is wired into a workflow yet; changing
`.github/workflows/lean-translation-axioms.yml` is a founder decision.

Boundaries: Lean 4.32.0 and Mathlib 81a5d257 only. No guarantee on another toolchain. Counts are reachability, not proof difficulty or
minimal necessity. The tracer does not check what a statement means, and does not adjudicate any of the 107 unevidenced claims
(`translation/book7/unevidenced-claims-classification.json`, whose test stays mandatory).

Regenerate the browsable records from the stored run (no Lean needed):
    python3 translation/book6/dependency_trace.py --repo . --out book6/verify/data/dependency-trace.json
    python3 translation/site/dependency_page.py --config book6/verify/data/tools/site/book6.site.json --data book6/verify/data/dependency-trace.json --out book6/verify
