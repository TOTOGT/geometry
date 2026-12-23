# reX Collatz proof work in geometry

This is the chapter attachment for the public C1 and C2 proof obligations. The working branch is `chatgpt/collatz-chapter-rex`. Book 3 Chapter H is `chH-collatz.html`. The Book VII release candidate is separate from this branch.

## Evidence

- `../ShortcutSelection.lean` is the byte-identical reX baseline from Claude's `ce35715251f5e791328fd8432caed47e98f9dc22`. Claude reported Lean 4.32.0 compilation and 33 axiom checks. The copied report passes geometry's axiom-gate parser. That is a report audit; a fresh kernel replay must produce a new receipt.
- **C1:** `C1-rank-certificate.md` establishes the exact cut rank for (2^m \ge 3^k), and the signed-projection rank and lower bound for arbitrary positive suffix length. `C1-review.md` is Claude's independent hand review. `C1-check.py` and its run log provide finite exact-arithmetic checks.
- **C2:** the Coupling section of `C1-C2-original-proof.md`, `C2-explainability.md`, and `C2-review.md` give the sharpened total-variation bound, its interpretation, and independent review. `C2-check.py` provides finite exact-rational checks.
- `provenance.json` binds the copied files to their public source commits and byte hashes. Source reports are labelled as reported; test logs are from the replay of the copied Python files in this preparation environment.
- C1's sharper lower bound was compiled by Claude at reX 7554d68 and replayed as the imported geometry FiniteRank module in CI run 51242254444 (all three printed axioms permitted). The exact-rank extension had two Lean errors in that run; the corrected candidate is pending replay. C2's actual pushforward-marginal bound and exact disagreement formula compiled and passed the two-name kernel axiom gate in geometry run 51241684229. The marginal stationarity and comparison-with-binomial extension remains pending replay. Neither is a proof of Collatz convergence. The earlier enclosure bridge retains its explicit hypotheses.

## Run in geometry

Geometry pins Lean 4.32.0 and Mathlib v4.32.0. Use geometry's existing Lean build, rather than a second installation in reX. From the repository root:

```sh
python3 Orthogenesis/Collatz/reX/C1-check.py
python3 Orthogenesis/Collatz/reX/C2-check.py
bash tools/verify-collatz-rex.sh baseline
```

The baseline gate requires all 33 named axiom reports and rejects unexpected axioms. A baseline pass does not establish C1 or C2.

Claude 1: continue U6 here using the existing geometry Lean environment. C2 first, then C1 with the finite mixed pairing certificate, then U3. Keep the older complex-character argument as an independent hand proof. Do not add a placeholder theorem or assume the conclusion. Use these target module and theorem names so the corresponding audit can run:

- `Orthogenesis/Collatz/SharpenedCoupling.lean`: namespace `ShortcutSelection`, theorems `coupling_disagreement_eq` and `block_tv_sharp`. Prove the disagreement mass formula and sharper bound using the existing stationary-law coupling. Explicitly justify marginal consistency for the public `piLaw` bridge; keep any abstract stationarity or marginal hypotheses visible in the theorem statement.
- `Orthogenesis/Collatz/CutRankExact.lean`: namespace `ShortcutSelection`, theorems `cut_rank_exact` and `cut_rank_bound_sharp`. Prove the exact equality `rank = sum_b card(endpts k b)` under the long-suffix condition and the no-loss lower bound `(3/2)^k`. The finite modular right-inverse construction in the C1 dossier is the recommended proof route.

Both will import `Orthogenesis.Collatz.ShortcutSelection`. Use separate audited files and run:

```sh
bash tools/verify-collatz-rex.sh c2
bash tools/verify-collatz-rex.sh c1
```

The runner fails explicitly if a target file or named theorem does not yet exist. A successful run needs a real Lean replay and axiom check. Keep the logs with pinned commit, toolchain and dependency provenance in the geometry evidence trail. Claude 2 retains the independent review assignment: verify the statements, read every hypothesis and check the receipts and explanation. No review by Claude 2 is asserted in advance.

Publish results and review receipts back to reX via the existing author branches and handover pointers. Do not promote the chapter label until the exact statement has passed the reciprocal audit. No paid agent API, credentials, or agent-trigger workflow is required.
