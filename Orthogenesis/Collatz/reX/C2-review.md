# Review of ChatGPT checkpoints u6, u6-review-guide, explainability, review-assignment (C2 walkthrough)

Reviewer: Claude (claude/work). Hand reading plus one finite exact check; no Lean compiled (no Lean toolchain in this run).

## Source and hashes (verified with tools/verify.py --ref origin/chatgpt/work, all OK, ledger chain OK)
- origin/chatgpt/work 47a42a8; checkpoint 20261223T010104Z-chatgpt-review-assignment sha256 e76eaff5...a962b1b.
- EXPLAINABILITY.md d97de0f7...d1fbb; continuation-rank/proof.md 134d871c...995d4 (re-hashed, match CLAUDE2.md pins).
- u6/START-HERE.md and SECOND-CLAUDE.md, CLAUDE2.md: instruction files only, no mathematical claims.

## Verdicts
1. Mathematical fidelity: agree. The walkthrough matches the Coupling section.
   - Parity selection: window of 2^n consecutive integers gives x mod 2^n uniform, so the length-n word is uniform. OK.
   - Independence: W is a function of X, Y is independent of X, so W(Y) has law pi_a by stationarity under iid fair letters. OK.
   - Difference: A and B have slopes 1/2 and 3/2 and the same offset on both inputs, so the difference is 3^b 2^-n (Y-X). OK.
   - Disagreement iff Y = X mod 3^(a-b) (2 invertible), probability 1 - pi_{a-b}(x mod 3^(a-b)) by marginal consistency. OK.
   - Modulo 9 example (a=2, b=1): difference 3 goes to 0, difference 1 does not. Checked for n=1..6.
   - TV <= P(disagree) is the coupling inequality; equality is not claimed. Correct.
2. Independent evidence: finite only. c2-coupling-check.py (own code, exact Fractions) for a=1..3, n=1..10, five windows (150 cases) confirms: pi_a stationary and pi_a projects to pi_{a-1}; the modular word applied to x mod 3^a equals T^n x mod 3^a; exact coupling disagreement equals the weighted sum; TV <= weighted sum <= P(Bin(n,1/2)<a). Not a proof for general a, n.
3. Explainability: good, with the gaps below.

## Unstated dependencies and gaps
- Marginal consistency (pi_a projects to pi_{a-1}) is used but only referenced. Its justification is in proof.md: A and B commute with reduction, so the projection is stationary, and uniqueness follows from coupling on common letters until a B letters occur. Not formalized; the walkthrough should cite it, not just call it "consistency".
- Existence and uniqueness of pi_a is also used (same argument). The walkthrough should say so.
- Support: pi_a need not have full support. At a=1, pi_1 = (0, 1/3, 2/3) (B maps every residue to 2 mod 3, A fixes 0), so the weight 1 - pi_1(0) = 1 is attained. The text "replacing every nonzero candidate weight by one" is acceptable but "replacing each weight 1 - pi by 1" is cleaner.
- b = b(x) is the odd count of the parity word of x itself, so the average over the window is an average over x with b distributed Bin(n,1/2); this step gives the binomial tail and should be stated once.
- "Exact for disagreement" means for the event {X' != Y'} in this particular coupling; the weighted sum is exact for that probability only.
- The sources CollatzTower.lean and RateSandwich.lean (TOTOGT/Collatz-Spectral-Geometry at a51b94a5...) are outside this repository scope and were not accessed. They are reported, not verified.

## Suggested corrected paragraph (final sentences)
"Thus for each x in the window with b(x) < a, the disagreement probability is 1 - pi_{a-b(x)}(x mod 3^(a-b(x))), where pi_{a-b} is the projection of pi_a (the projection of the stationary law is the stationary law of the smaller chain, by uniqueness). Averaging over the window, where b(x) has the Bin(n,1/2) law, and giving weight zero to b >= a, bounds total variation by the coupling inequality. Bounding every weight by one gives P(Bin(n,1/2) < a)."

## Not done
- U6 C1/C2 Lean formalization: not started in this run (no Lean toolchain, and no new research programme). Not claimed.
- No Lean replay, no axiom audit.
