# The general synchronisation law  eps' = -k sin(eps),  k = b + 2a

Written 2026-12-15 by Claude. Local only. SIAM and PDF publication on hold. Every status below is one of:
**KERNEL** (Lean 4.32.0 core, replayed here) · **KERNEL-EXTERNAL** (Mathlib; receipt from an independent replay by GPT, 20 theorems, exit 0, standard axioms; **not replayed by Claude**) · **PAPER** (proof written here, read by an AI reviewer, not machine-checked;
evidence from `general_check.py`) · **DRAFT** (Lean written, never compiled) · **OPEN**.

Model (as in transport-resonance/Phase.lean, with any real a, b): theta1' = 1 + a sin(eps), theta2' = 2 - b sin(eps), eps = theta2 - 2 theta1.
The coupling terms and the equal-cost metric are modelling choices, not facts from the V3 deposit.

## Theorems

**G0 (KERNEL, Coupled.eps_rate).** eps' = -(b + 2a) sin(eps) =: -k sin(eps).

**G1 existence, explicit solution (PAPER proof; KERNEL-EXTERNAL as PhaseGeneral.solvesK; was DRAFT at 71d345f).**
For every real k and e0 in (-pi, pi), E(t) = 2 arctan(tan(e0/2) e^{-kt}) is defined for all real t, E(0) = e0, E(t) stays in (-pi, pi), and E' = -k sin(E).
*Proof.* v(t) = tan(e0/2) e^{-kt} has v' = -k v, and sin(2 arctan v) = 2v/(1+v^2). So E' = 2 v'/(1+v^2) = -2k v/(1+v^2) = -k sin(E). arctan takes values in (-pi/2, pi/2), so E does not leave (-pi, pi). QED.

**G2 uniqueness (PAPER; OPEN in Lean).** If u is differentiable on an interval I containing 0, u' = -k sin(u), u(0) = e0, then u equals the G1 solution on I. At e0 = pi the only solution is the constant pi.
*Proof.* Let f be the G1 solution (the constant pi if e0 = pi) and w = u - f. Then |w'| = |k| |sin u - sin f| <= |k| |w|, since |sin x - sin y| <= |x - y|. Gronwall (both time directions) gives |w(t)| <= |w(0)| e^{|k||t|} = 0. For e0 outside (-pi, pi], use 2 pi-periodicity of sin and shift. QED. *Mathlib has the Gronwall bound (`norm_le_gronwallBound_of_norm_deriv_right_le`) and ODE uniqueness for Lipschitz fields; not formalised here.*

**G3 torus convergence (PAPER; the explicit path tending to 0 for k > 0 is KERNEL-EXTERNAL as PhaseGeneral.pathTendstoZero and pathBoundK; the statement for arbitrary solutions and for the torus quotient is still PAPER/OPEN; was DRAFT at 71d345f).**
On T = R/2piZ, with k > 0: every e0 != pi converges to 0, with |E(t)| <= 2 |tan(e0/2)| e^{-kt}; the only exceptional start is the antipode pi, which is an equilibrium. The linearisation is -k at 0 (attracting) and +k at pi (repelling), and d E(t)/d e0 at 0 equals e^{-kt}, so log|dE/de0|/t = -k exactly.
With k < 0 the roles of 0 and pi swap. With k = 0 every point is an equilibrium: the phase is neutral.
*Proof.* G1 gives the formula; tan(e0/2) is finite exactly when e0 != pi mod 2pi; arctan x <= x gives the bound; the derivative statements are sin'(0) = 1, sin'(pi) = -1. Exceptional set is exactly {pi}: for e0 = pi, E is the constant pi (G2). QED.
Lyapunov form: V = 1 - cos(eps) has V' = -k sin^2(eps). Sign algebra: KERNEL (Coupled.lyap_value, lyap_nonpos, lyap_nonneg_of_neg, lyap_zero). The real chain rule and the derivation from both velocity equations: KERNEL-EXTERNAL (PhaseGeneral.lyapK, inducedK, coupledLyapK). The earlier note that the chain rule was not formalised is superseded for k real; it was true at 71d345f.

| k | Dynamics on the torus |
|---|---|
| k > 0 | every start except the antipode converges to eps = 0 at rate e^{-kt}; antipode repels |
| k = 0 | neutral; eps constant |
| k < 0 | every start except eps = 0 converges to the antipode; eps = 0 repels |

**G4 locked phases (PAPER).** For k != 0 and e0 in (-pi, pi): the integral of sin(eps) over [0, infinity) equals e0/k, so theta1(t) - t -> theta1(0) + a e0/k and theta2(t) - 2t -> theta2(0) - b e0/k (consistent: the limit of eps is e0 - (b + 2a) e0/k = 0).
*Proof.* With v = tan(e0/2) e^{-kt}, the integral of 2v/(1+v^2) dt = (-2/k) [arctan v] = 2 arctan(tan(e0/2))/k = e0/k. QED. Checked numerically to ~1e-12 for four (a, b).

**G5 coupled angular-momentum balance (KERNEL for the rational algebra; the chain rule and the full derivative are KERNEL-EXTERNAL as PhaseGeneral.sineRateK and torqueK).**
Body 1 (radius r, angular velocity w = Om(r,z) + a sin(eps), V3 eq. 1.2 for Om): L = r^2 w and
tau1 = 2 r F w + r^2 w', with w' = Om' - a k sin(eps) cos(eps). Coupled.torque1: tau1 = tau_V3 + a s (2 r F) - a k r^2 s c, s = sin eps, c = cos eps. At (r,z) = (3/2, 0): tau1 = 7/2 - (21/8) a s - (9/4) a k s c (Coupled.torque1_at). Uncoupled value 7/2 as in phase-drift.
Body 2 only under an **assumed unit inertia, not in V3**: w2' = b k s c (Coupled.body2). Exchange: Coupled.exchange.
Now covered by PhaseGeneral.sineRateK (KERNEL-EXTERNAL): d/dt sin(eps) = cos(eps) eps' under the phase law. torqueK assumes the radius and baseline angular-velocity derivatives as hypotheses. Not established: what the second body physically is in V3 (it has no radius there); a physical derivation of the feedback.

**G6 contact compatibility (PAPER for the dimension argument; SYMBOLIC CHECK for the family below; OPEN in general).**
(i) The phase-augmented state (r, z, theta1, theta2) has dimension 4; contact structures exist only in odd dimension, so there is none there. (ii) The closed reduced system on (r, z, eps) has dimension 3 (r' and z' do not involve theta; eps' = -k sin eps involves only eps). For forms eta = dz - f(r) d eps the vector field X = (F, B, -k sin eps) satisfies L_X eta = lambda eta for **no** f: the dr-component of L_X eta - lambda eta equals 2r - 4(r-1)e^{-z}, which does not vanish, whatever f and k are (contact_check.py; the control X = d/d eps, which preserves every such eta, is accepted). The family eta = dz - r^2 d eps (the original dm3 form) is the case f = r^2.
This says nothing about contact forms outside that family, and nothing for a different choice of the second coordinate.

## What stays open
Uniqueness (G2) and global convergence on the torus quotient (G3) in Lean;  a second-body model in V3; contact forms outside the tested family; whether the sine coupling and equal-cost metric are the intended model; whether k = b + 2a >= 0 is physically the relevant regime.

## History of statuses
- 71d345f (pushed): PhaseGeneral.lean was a DRAFT, never compiled. Two errors were predicted here and then confirmed by the independent replay (`original/PhaseGeneral.lean`, `original/original.log`, `original/original.exit` preserve the draft and its exit 1): the unknown lemma `abs_arctan_le`, and `pathTendstoZero` needing `pathK` unfolded before simplification.
- This revision: 20 theorems carry a receipt (`phasegeneral-results.received.json`: Lean 4.32.0, exit 0 for compile and leanchecker, 20 standard-axiom lines, source hash matches). The receipt was produced by GPT. Claude could not load Mathlib and has not replayed it; the replay command is in `phasegeneral-README.md`.
