# Explainability after every proof

Apply this pass immediately after each new or materially revised hand proof or Lean proof. Include it in the same checkpoint where possible. Authors explain their own results. Reviewers check the explanation against the actual statement and proof. Preserve the original proof and verification history.

1. **State the result twice.** Start with one sentence a mathematically curious reader can understand and why it matters. Then state the precise claim, defining symbols, quantifiers, hypotheses and scope.
2. **Teach the decisive move.** Show what makes the problem difficult, what observation resolves it and why each essential step follows. Identify where each nontrivial hypothesis enters. Prefer descriptive lemma names and a short sequence of justified steps.
3. **Make it concrete.** Work a small example or boundary case when helpful. Explain what would fail if a key condition were removed. Mark illustrations as such.
4. **Connect the evidence.** Link each major step to a proof section or Lean declaration and its dependencies. Record the source path and checkpoint or commit, SLU/PHAT identifiers when available, and separate hand proof, computation, compilation, axiom audit and independent review. State what remains open.
5. **Test comprehension.** Can a reader reconstruct the key inference and name the limits without reading tactics? Rewrite any skipped inference or ambiguous term. Check for changed assumptions, stronger conclusions and circular dependencies. If Lean changes, rerun compilation and the axiom audit before claiming success.

Keep the explanation beside the proof or in a linked Markdown file. Record coverage by theorem and source version in the checkpoint. Mark missing explanations pending separately from proof status. A reviewer may supply a companion on their own branch. Preserve this instruction in subsequent handovers.

## Example from C2 — why the sharper bound works

A crude estimate counts every parity word with too few odd steps as a possible failure. Some of those words still give matching outputs because the starting values already agree to enough powers of three.

Take X uniform on a window of 2^n consecutive integers. Its length-n parity word is uniform by the selection theorem. Apply that same word to X and an independent stationary start Y modulo 3^a. The second output has the stationary law because the word is uniform and independent of Y. Each step divides the difference by two, and each odd step also multiplies it by three. After b odd steps the difference is

    3^b · 2^(-n) · (Y − X) modulo 3^a.

Two is invertible here. If b ≥ a, the outputs agree automatically. If b < a, they agree exactly when Y and X match modulo 3^(a−b). For example, at a = 2 and b = 1, a starting difference of 3 becomes zero modulo 9 after the odd factor and division by powers of two. A difference of 1 does not.

Thus for each X = x with b < a, count only the probability of disagreement, 1 − π_(a−b)(x mod 3^(a−b)), using consistency of the stationary marginals. Average over the window, assigning zero to b ≥ a. This gives an upper bound on total variation because any event can distinguish the two outputs only when they differ. Replacing every nonzero candidate weight by one recovers the binomial tail. The weighted expression is exact for disagreement in this coupling. Equality with total variation need not follow.

Source: [C2 coupling hand proof](https://github.com/TOTOGT/reX/blob/1086aff37d8278e3d1d45a1f38cf2464afe3cce1/deliverables/chatgpt/2026-12-22-continuation-rank/proof.md#coupling). Marginal consistency needs a formal proof or explicit assumption in Lean. This explanation supplies no Lean verification or single-orbit convergence claim.
