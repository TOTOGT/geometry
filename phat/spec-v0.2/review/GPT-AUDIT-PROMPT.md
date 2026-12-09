# Independent release audit: instructions for GPT

You are auditing a research release before it is sent to an external expert. Be adversarial and specific. Do not summarize the project back to us. Do not assume any claim is true because the documents say so. Execute things.

Inputs: the release archive `phat-v0.2-release.tar.gz` and its `SHA256SUMS`. Start with `phat/REVIEW.md`.

## Tasks

1. Verify the archive against `SHA256SUMS`. Report any mismatch.
2. Run `scripts/reproduce.sh` (Python 3.10+ and Lean 4.32.0 required; install with elan if needed). Record exact versions, exit codes and the sha256 of every generated Lean file. Compare to the hashes in `review/LEAN-VERIFICATION-SCOPE-v0.1.md` and `results/`.
3. Read `ci/lean-inventory-v02.json` and the gate `scripts/run_lean_checks.py`. Try to make the gate exit 0 on a wrong input (missing theorem, `sorry`, extra axiom, a negative control that fails for the wrong reason). Report every success.
4. Re-run the four-architecture benchmark (`--bench`, or a reduced `--synth 10,100,1000`) and compare the structure of the results, not the timings, to `results/BENCHMARK-v02.md`. Check that A, B, C, D really have the same declaration inventory (do not trust the harness: write your own check).
5. Audit baseline B (optimized Lean) in `phat/bench4.py::lean_B`. Is it a fair optimization? Propose a stronger Lean baseline and say whether it would change the size or time ranking.
6. Check every row of `review/CLAIMS-REGISTER.md`: does the cited evidence exist, support the claim as worded, and not support anything stronger? List claims that are unsupported, overstated or missing.
7. Check the public pages (`phat/index.html`, `phat/research-record.html`, `phat/demo.html`) against the register: numbers, dates, status words (PASS, FAIL, NOT TESTED), disclosure that the v0.1 Lean baseline was naive, that optimized Lean is smaller than PHAT, and that Series A (programme experiments v0.1 to v0.7) is preserved unchanged.
8. Look for what we did not think of: circularity (the decoder defining the thing it checks), benchmark choices that flatter PHAT, missing infrastructure costs, claims about SLU that Lean cannot check, places where a reader could infer more than was shown.

## Hard rules for your report

Do not say PHAT outperforms optimized Lean unless the evidence you ran establishes it. Do not say PHAT formalizes all mathematics. Distinguish: completed (exists), tested (you ran it and it passed), proposed (written, not run). Quote exact commands and outputs. If you could not run something, say so and why. End with a ranked list of defects, each with: file, line or section, what is wrong, how to reproduce, and a suggested fix. Do not modify the repository.
