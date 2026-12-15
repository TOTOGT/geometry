# PhaseDrift.lean: fidelity matrix (Dec 15, 2026)

Scope: the dm3 toy model of Zenodo V3 (10.5281/zenodo.21147306, file dm3_toy_model_v3.tex, md5 of the PDF
bc48106c305c70859ddb204528e77cc3). Lean 4.32.0, core only (no Mathlib), no sorry, no custom axioms.
Every theorem depends only on propext, Classical.choice, Quot.sound (axioms.log). leanchecker replay: exit 0.

NOT covered: the 16 declarations of LAW3M-Transport.zip. That archive was never on this machine, so
none of them were compiled or reviewed. The request to make "all 16 green" is open.

| Declaration | Source in V3 | What it says | Status |
|---|---|---|---|
| delta_rate | tex 437 | 1 - 2*2 = -3 | kernel |
| delta_flow | 436-438 | delta(t) = delta(0) - 3t on the cover | kernel |
| decay_ode_false | 437-438 | delta' = -3 delta is false at delta = 0 | kernel |
| gamma12_not_invariant | 380, 437 | {theta1 = 2 theta2} not invariant under Y12 | kernel |
| no_multiplier | 438 | no function c gives delta(t) = delta(0) c(t) | kernel |
| delta_invariant_iff | 380 | {delta = 0} invariant iff w1 = 2 w2 | kernel |
| deposited_not_delta_resonant | 353-354, 376 | (1, 2) does not satisfy w1 = 2 w2 | kernel |
| eps_rate, eps_flow | 353-354 | eps = theta2 - 2 theta1 constant under Y12 | kernel |
| eps_zero_invariant, eps_not_attracting | 353-358 | {eps = 0} invariant but neutral | kernel |
| delta_under_Z, U_rate | 362-363, 369-370 | gradient field gives delta' = -10 delta, U' = -20 U | kernel |
| claimed_rate_wrong | 370 | U' = -4 U false for delta != 0 | kernel |
| rescaled_rate | 369-370 | field/5 gives -4 (the normalization V3 omits) | kernel |
| rdot_at ... torque_signs_opposite | 95-97 | at (3/2, 0): rdot -7/8, zdot 7/4, Omega 1/3, Omega' 35/18, L 3/4, tau 7/2 vs -21/8 | kernel, given hand-derived partials |
| torque_routes_agree(_at) | 95-97 | two independent routes to dL/dt agree (all r != 0) | kernel |
| eps_coupled, eps_zero_stays, eps_linear | (new) | eps' = -(b + 2a) s(eps) for ANY coupling function s | kernel |
| exponent_minus_three, master_slave_exponent, mutual_exponent | (new) | b + 2a = 3 gives exponent -3 | kernel |
| uncoupled_neutral | 376 | no coupling gives exponent 0 | kernel |

## What the kernel does not check (outstanding)
1. ODE existence/uniqueness and e^{-3t}; needs Mathlib real analysis.
2. s = sin on the torus: sin'(0) = 1 and the global Lyapunov argument V = 1 - cos(eps), V' = -3 sin^2(eps) <= 0.
   Numerically checked (coupling_check.py): measured rate -3.0000 for b + 2a = 3; V never increases on 63 starts.
3. The partials dOmega/dr = -2/r^2 and dOmega/dz = 2(r-1)/r in section D are hand-derived. The two torque
   routes agreeing is a consistency check on them, not a proof.
4. Semantic fidelity: that V3's intended model is the lifted constant field on R^2 (the torus quotient is not formalized).
5. Physical interpretation of "torque" (angular momentum balance alone does not fix the dm3 equations).
6. Contact structure: not touched. Neither V3 eq. (1.2) nor theta' = 1 preserves eta = dz - r^2 dtheta (earlier symbolic check).
7. PHAT/SLU records: generated (PhaseDrift.ckfu, PhaseDrift.records.json; 32 records, built from the source by make_phat_records.py). The format is the illustrative sketch of PHAT-SLU-DESIGN-NOTE v4 section 3, not a PHAT specification. The records link Lean statements to plain-language statements; no tool checks that the plain-language text says the same as the Lean statement (the design note's open question 1).

Controls (Controls.lean): five false variants (delta' = -2, delta' = -3 delta, U' = -4U, V3 torque = -21/8,
eps' = -3) are all rejected by the same pipeline.

## The coupling
eps = theta2 - 2 theta1. With theta1' = 1 + a sin(eps), theta2' = 2 - b sin(eps):
  eps' = -(b + 2a) sin(eps).  Exponent -3 iff b + 2a = 3 (master-slave (0,3), mutual (1,1), (3/2,0)).
The deposited frequencies (1, 2) are already exactly resonant in eps; V3's -3 was the detuning 1 - 2*2 in the wrong
coordinate. Alternative with detuned frequencies (Adler): delta' = D - k sin(delta), D = -3, locks for k >= 3, exponent
-sqrt(k^2 - 9); exponent -3 at k = 3 sqrt 2. This keeps the deposited model separate from any replacement.
