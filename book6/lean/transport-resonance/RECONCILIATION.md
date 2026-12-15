# Reconciliation: book6/lean/phase-drift (32) and book6/lean/transport-resonance (16 + 27)

Written 2026-12-15 by Claude, locally, from the received archive LAW3M-Claude-Replay.zip.
Nothing here is pushed. SIAM is on hold. This file separates what was re-run here from what
was only read, and does not add the two theorem totals together: five groups below state
the same mathematics twice.

## What was and was not replayed here

| Module | Result here | Evidence |
|---|---|---|
| phase-drift, 32 theorems, Lean 4.32.0 core only | replayed (earlier this session, and independently by GPT) | verify.sh: ALL GREEN, 32 axiom lines, leanchecker exit 0, controls 5 of 5 rejected |
| transport-resonance Transport.lean, 16 theorems, core only (`import Std`) | replayed here | source sha256 3bfdb79f...81958e matches; `lean -o` exit 0 with 16 axiom lines, standard axioms only; `leanchecker Transport` exit 0 |
| transport-resonance Phase.lean, 27 theorems, Mathlib 81a5d257 | **NOT replayed here** | sha256 f796e7d2...e9e39 matches the received file; replay.py reconstructs it and checks the 43 line anchors (run). The compile could not run: the cloud workspace cannot download Mathlib's build cache (host blocked), and a second attempt against the Mathlib build already in the repo failed in the Mac VM ("Too many open files" while loading Mathlib's .olean files; the limits visible there could not be raised, and the cause was not established). The "27 passed" line therefore rests on run.json as received and on GPT's statement, not on a run here. |

To replay Phase.lean yourself, in this folder, with an existing Mathlib checkout at the pinned
revision and its cache:

    export BUNDLE="$PWD"; cd /path/to/mathlib4; git rev-parse HEAD   # expect 81a5d257c8e4...
    lake env bash -c 'cd "$BUNDLE" && python3 verify.py'

Core-only modules need only Lean 4.32.0:

    cd book6/lean/phase-drift && sh verify.sh
    cd book6/lean/transport-resonance && lean -o Transport.olean Transport.lean && LEAN_PATH=. leanchecker Transport

## Pairs that state the same mathematics (not distinct results)

| phase-drift (rational coordinates) | transport-resonance (real) | Relationship |
|---|---|---|
| delta_rate, delta_flow | Phase.drift | same identity: mismatch drifts by -3t. The real version is the more general field; keep it. phase-drift also states the Lie-derivative form. |
| gamma12_not_invariant | Phase.counterexample | same claim, the real one is explicit at t = pi/3 where the cosine test fails. Keep both: mine is about the flow field, theirs about the locked set. |
| eps_flow, eps_zero_invariant | Phase.neutral (and neutralRate) | same neutrality of theta2 - 2 theta1. |
| U_rate, claimed_rate_wrong, delta_under_Z | Phase.oldGradient | oldGradient is the -20 identity only. delta_under_Z (-10 delta), claimed_rate_wrong (-4 is false) and rescaled_rate (true after division by 5) say more and are kept. |
| torque_V3_at, torque_LAW3M_at, torque_routes_agree* | Phase.productRule, torque, angular; Transport.compare | phase-drift: values at one point and on the z = 0 slice, with hand-derived partials. transport-resonance: the derivative rules for general functions. They agree: Transport.compare gives 7/2 at (3/2, 0); Phase.angular at that point gives 7/9 + 7/6 = 35/18 = Omega-dot, matching phase-drift's Omegadot_at. |

## Only in phase-drift

no_multiplier, delta_invariant_iff, deposited_not_delta_resonant, eps_not_attracting,
torque_signs_opposite, the general rational feedback family (eps_coupled, eps_zero_stays,
eps_linear, exponent_minus_three, master_slave_exponent, mutual_exponent: exponent minus
(b + 2a) for any a, b), uncoupled_neutral.

## Only in transport-resonance

The real sine feedback and its exact solution: feedback, tangent, minimal (a = 6/5, b = 3/5
minimises a^2 + b^2 on b + 2a = 3), transverse, anti, periodic, gainODE, double, nonlinear,
initial, ratio, exactRate, start, sensitivity, exponent, induced, reconstruct, lifted,
neutralRate, noExp; and the 16 Transport identities.

The specialisation a = 6/5, b = 3/5 in this family's sign convention (theta-dot-1 = 1 + a sin,
theta-dot-2 = 2 - b sin, eps = theta2 - 2 theta1, so eps-dot = -(b + 2a) sin eps) matches
Phase.first and Phase.second: second - 2 first = -3 sin (Phase.feedback).

## What the combination closes, and what stays open

Closed by transport-resonance (all in Phase.lean, which I could not replay here):
- sin'(0) = 1 and the derivative -3 at eps = 0 (Phase.transverse), +3 at pi (anti).
- The exact solution of eps-dot = -3 sin eps as a derivative statement (nonlinear), and the
  exponent log|d flow/d e| / t = -3 (exponent).
- The hand-derived partials of Omega (Phase.angular proves them for general r, z).

Still open in both:
- Uniqueness of solutions: nonlinear shows the formula solves the ODE, not that it is the only solution.
- Global convergence on the torus: the formula implies it for |e| < pi, but no limit theorem
  is stated. The statement is on lifted coordinates; the torus quotient is not formalised.
- Whether the sine feedback and the equal-cost metric are the intended model (modelling
  assumptions, as the README says), and the product-flow defect's meaning in V3.
- Contact structure: not touched by either.

## Caveat on strength, in the spirit of R20

Several Transport theorems are bare ring identities (budget, action, matching, cancelStep,
outflow, singular, compare): they kernel-check, but what carries information is which
identity was chosen and where it comes from (the provenance records), not the strength of
the proof. They should not be counted as results of the same weight as nonlinear or
exponent. Also: Controls.lean in phase-drift records five failed `grind` calls. That
shows the pipeline rejects them, not that the claims are false; their falsity is shown
by explicit theorems (decay_ode_false, claimed_rate_wrong, ...).

## Manifest

SHA256SUMS in this folder is the manifest of the received bundle. It also lists four files that were deliberately not copied (Claude-handoff.md, LAW3M.html, dm3_toy_model_v3.pdf, and the generated page, which lives in portfolio/), so `sha256sum -c` reports those four as missing. MANIFEST.sha256 covers exactly the files in this folder.

## CI scope

The existing workflow verify-proofs.yml builds Orthogenesis and SaturnHexagon only and does
not touch either folder. `verify-transport-resonance.workflow.yml` in this folder (new, local, inactive until moved to `.github/workflows/`; that path is write-protected for Claude,
untested on GitHub) adds a core-only job (phase-drift verify.sh; Transport.lean through
tools/axiom_gate.py) and a Mathlib job for Phase.lean. The Mathlib job has not been run.

## General coupling (added 2026-12-15)

See general-coupling/GENERAL.md: the law for arbitrary k = b + 2a, with each result marked KERNEL, PAPER, DRAFT or OPEN. Nothing above this line was changed.
