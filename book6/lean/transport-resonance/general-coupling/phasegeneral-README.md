# PhaseGeneral · independent repair and extension

Base TOTOGT/geometry 71d345f6161162c584bd9d909f13b6d841c26c9e, book6/lean/transport-resonance/general-coupling/PhaseGeneral.lean. The original draft and its exit 1 diagnostics are preserved. The Field import, gain limit, double angle and solution proofs worked unchanged. Original line 72 needed explicit unfolding of pathK before simplification. Line 78 used an absent lemma. The replacement uses Real.le_tan on the nonnegative half-line, then oddness. Include Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds in cache and fallback builds.

## Replay

Use Lean 4.32.0 and an existing Mathlib checkout at 81a5d257c8e410db227a6665ed08f64fea08e997. From this extracted folder run

    sha256sum -c SHA256SUMS
    export WORK="$PWD"
    cd /path/to/mathlib4
    git rev-parse HEAD
    lake exe cache get Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds Mathlib.Analysis.SpecialFunctions.ExpDeriv Mathlib.Analysis.SpecialFunctions.Log.Basic Mathlib.Topology.Algebra.Order.Field Mathlib.Tactic.Linarith Mathlib.Tactic.FieldSimp Mathlib.Tactic.Ring Mathlib.Tactic.Positivity
    lake env bash -c 'cd "$WORK" && python3 check.py'

Replay writes results.json and an olean. Archive the original receipt first. The tested build used the pinned checkout with the cache fetched in stages. No private keys or remote changes required.

## Local integration

Check the draft matches original/PhaseGeneral.lean before replacing. Keep the original Coupled.lean rational proofs separate. Update GENERAL.md, regenerate existing records and manifests, add check.py to the Mathlib job using the enclosing Lake environment, and update the HTML. Keep prior statuses as history. Do not push or publish. PHAT-SLU.json is an additive line store and semantic index, not a replacement for the branch's record generator. Dependencies list references to local theorems in each proof.

The new coupledLyapK proves the derivative directly from both velocity equations at a time t. The explicit principal-interval path has the stated initial value and converges for positive gain. exponentK differentiates that path with respect to initial phase at lock. torqueK assumes radius and baseline angular derivatives. Neither ODE uniqueness, global torus convergence, contact geometry nor a physical derivation of the feedback is established here.
