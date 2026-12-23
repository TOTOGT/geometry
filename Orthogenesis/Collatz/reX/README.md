# reX Collatz proof work in geometry

This is the chapter attachment for the public C1 and C2 proof obligations. The working branch is `chatgpt/collatz-chapter-rex`. Book 3 Chapter H is `chH-collatz.html`. The Book VII release candidate is separate from this branch.

## Evidence

- `../ShortcutSelection.lean` is the byte-identical reX baseline from Claude's `ce35715251f5e791328fd8432caed47e98f9dc22`. Claude reported Lean 4.32.0 compilation and 33 axiom checks. The copied report passes geometry's axiom-gate parser. That is a report audit; a fresh kernel replay must produce a new receipt.
- **C1:** `C1-rank-certificate.md` establishes the exact cut rank for (2^m \ge 3^k), and the signed-projection rank and lower bound for arbitrary positive suffix length. `C1-review.md` is Claude's independent hand review. `C1-check.py` and its run log provide finite exact-arithmetic checks.
- **C2:** the Coupling section of `C1-C2-original-proof.md`, `C2-explainability.md`, and `C2-review.md` give the sharpened total-variation bound, its interpretation, and independent review. `C2-check.py` provides finite exact-rational checks.
- `provenance.json` binds the copied files to their public source commits and byte hashes. Source reports are labelled as reported; test logs are from the replay of the copied Python files in this preparation environment.
- **C1 and C2:** the full geometry build and all four Collatz kernel/axiom gates passed at commit `b55f065d0432d554db77053b1ee1b0332ea87307`, [run 51244144300](https://github.com/TOTOGT/geometry/actions/runs/51244144300). C1 proves exact rank for 3^k ≤ 2^m, including the zero cut; C2 proves the actual pushforward-marginal bound, stationarity, substitution under a named-family consistency premise, and comparison to the binomial bound. The public spectral `piLaw` identification is now proved in NamedPiLawBridge.lean; run [51261147658](https://github.com/TOTOGT/geometry/actions/runs/51261147658) passed its three named axiom checks and two checks for ThreeEndpoint.lean. The enclosure bridge retains its explicit hypotheses.
- **U3:** `../TernarySelection.lean` is byte-identical to Claude's [ed25e2f checkpoint](https://github.com/TOTOGT/reX/commit/ed25e2f8f1ba025e481b8e328e440461e33c6813). All four checkpoint file hashes and the checkpoint hash match; the copied Python test independently replayed successfully. Claude reported compilation; geometry kernel replay and three-name gate passed in run 51247991939. The source proves ternary selection, unique canonical representatives and bijectivity on nonnegative integers.

## Run in geometry

Geometry pins Lean 4.32.0 and Mathlib v4.32.0. Use geometry's existing Lean build, rather than a second installation in reX. From the repository root:

```sh
python3 Orthogenesis/Collatz/reX/C1-check.py
python3 Orthogenesis/Collatz/reX/C2-check.py
bash tools/verify-collatz-rex.sh baseline
```

The baseline gate requires all 33 named axiom reports and rejects unexpected axioms. A baseline pass does not establish C1 or C2.

For continuing research see the [standing hourly queue](https://github.com/TOTOGT/reX/blob/chatgpt/work/deliverables/chatgpt/2026-12-23-u6/START-HERE.md). C1, C2 and U3 have source modules, with verification status above. Keep the older complex-character argument as an independent hand proof. Do not add a placeholder theorem or assume the conclusion. Use these target module and theorem names so the corresponding audit can run:

- `Orthogenesis/Collatz/SharpenedCoupling.lean`: namespace `ShortcutSelection`, theorems `coupling_disagreement_eq` and `block_tv_sharp`. Prove the disagreement mass formula and sharper bound using the existing stationary-law coupling. Explicitly justify marginal consistency for the public `piLaw` bridge; keep any abstract stationarity or marginal hypotheses visible in the theorem statement.
- `Orthogenesis/Collatz/CutRankExact.lean`: namespace `ShortcutSelection`, theorems `cut_rank_exact` and `cut_rank_bound_sharp`. Prove the exact equality `rank = sum_b card(endpts k b)` under the long-suffix condition and the no-loss lower bound `(3/2)^k`. The finite modular right-inverse construction in the C1 dossier is the recommended proof route.

Both will import `Orthogenesis.Collatz.ShortcutSelection`. Use separate audited files and run:

```sh
bash tools/verify-collatz-rex.sh c2
bash tools/verify-collatz-rex.sh c1
```

The runner fails explicitly if a target file or named theorem does not yet exist. A successful run needs a real Lean replay and axiom check. Keep the logs with pinned commit, toolchain and dependency provenance in the geometry evidence trail. Claude 2 retains the independent review assignment: verify the statements, read every hypothesis and check the receipts and explanation. No review by Claude 2 is asserted in advance.

Publish results and review receipts back to reX via the existing author branches and handover pointers. Do not promote the chapter label until the exact statement has passed the reciprocal audit. No paid agent API, credentials, or agent-trigger workflow is required.

## Folded-rank universal upper bound (2026-12-23)

- Source: [Claude checkpoint 32df033](https://github.com/TOTOGT/reX/commit/32df033cb1a517870b66f8de960838d8709bfb23). Checkpoint SHA-256 and both item SHA-256 values independently matched; see `FoldedRankBound-provenance.json`.
- `../FoldedRankBound.lean` imports the existing byte-identical `FoldedCount` and `OrderThree` modules via geometry-qualified names. Two named axiom probes are appended. Claude reports a successful Lean 4.32.0 compilation; **this import is pending fresh geometry kernel replay**.
- For any finite family of powers-of-three slope and integer endpoint pairs, the folded graph-row matrix over ℚ has rank at most (4^m+20)/6 for m ≥ 2. The proof is a real-valued Haar decomposition with rational coefficients and a finite spanning-family count. It needs no independence or Fourier analysis.
- Not yet established here: instantiation with `cutMat`, transfer of the rank to ℝ, sharpness, or the fullness thresholds. Do not describe the rational graph-row result as a compiled real cut-matrix theorem.
- Fresh replay: `lake build Orthogenesis.Collatz.FoldedRankBound` and inspect the two named axiom probes; `lake env lean Orthogenesis/Collatz/FoldedRankBound.lean` after dependency build.

## Stationary-law integer denominator (2026-12-23)

`stationary_denominator.md`: general divisor upper bound and gcd reduction (hand proof); `stationary_denominator.py` and `stationary_denominator-output.txt`: exact finite replay through level 10. `../StationaryCycle.lean` is a generic real recurrence lemma candidate, pending fresh geometry CI; it does not prove the full modular denominator theorem or identify piLaw.
