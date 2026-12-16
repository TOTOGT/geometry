# Exemplar dossier: b6.pd.delta_rate

Unit digest (binds a review to this exact content): `31b684d6120bbd33`

## Claim in the book
dm3_toy_model_v3.tex (pinned 403550a6, sha256 24dd7c0bcc1a…), lines 431-440:
```
431: orbit is exponentially stable for all $z>0$.
432: \end{proposition}
433: 
434: \begin{proposition}[Resonant orbit stability]
435: \label{prop:4.2}
436: Let $\delta=\theta_1-2\theta_2$ (transverse deviation from
437: $\Gamma_{12}$). Then $\dot\delta=\dot\theta_1-2\dot\theta_2=1-2\cdot2=-3$.
438: So $\delta(t)=\delta(0)e^{-3t}$: transverse exponent $-3$, exponential
439: stability. This proves Theorem~\ref{thm:B}.
440: \end{proposition}
```
The Lean field Y12 = (1,2) cites tex line 376 for the product field; context:
```
373: 
374: \textbf{$U_1$: pushout.} Unified state space: $S_{12}$ obtained by
375: gluing $S_1,S_2$ along $M_{1:2}$. Unified vector field:
376: $Y_{12}(\theta_1,\theta_2)=\partial_{\theta_1}+2\partial_{\theta_2}$.
377: Unified limit cycle: $\Gamma_{12}=\{(\theta_1,\theta_2):\theta_1=2\theta_2\}$,
378: $T_{12}^*=2\pi$. Canonical invariants:
379: $T_{12}^*=1\cdot2\pi/\gcd(1,2)=2\pi$, $\mu_{\max,12}=-2$,
```
Cited location: l.437

## SLU
Along the product field Y12 the quantity delta, theta one minus two theta two, changes at the constant rate minus three.

## Lean (PhaseDrift.lean, pinned 484d1006)
Statement: `theorem delta_rate : lieDelta Y12 = -3`
Definitions it depends on (verbatim):
```
namespace PhaseDrift

/-- A point of the universal cover of the 2-torus. -/
abbrev Pt := Rat × Rat

/-- delta = theta1 - 2 theta2: V3's "transverse deviation" (tex line 436). -/
def delta (p : Pt) : Rat := p.1 - 2 * p.2

/-- eps = theta2 - 2 theta1: the coordinate adapted to T2 = pi (theta2' = 2). -/
def eps (p : Pt) : Rat := p.2 - 2 * p.1

/-- Deposited product field Y12 = d/dtheta1 + 2 d/dtheta2 (tex line 376). -/
def Y12 : Pt := (1, 2)

/-- Flow of a constant field on the cover. -/
def flow (v : Pt) (t : Rat) (p : Pt) : Pt := (p.1 + t * v.1, p.2 + t * v.2)

/-- Lie derivative of delta along a constant vector. -/
def lieDelta (v : Pt) : Rat := v.1 - 2 * v.2

```
Axioms (declaration-level, from the v2 compile receipt): ['Classical.choice', 'Quot.sound', 'propext']

## Machine gates (independent checker)
- G1: NOT_ESTABLISHED. no independent review recorded; cited lines exist and hash matches, but nobody has checked that they say what the unit says (assumptions, quantifiers)
- G2: PASS. record recomputes; text, dependencies and provenance agree with the PHAT record/line store
- G3: PASS_BY_RECEIPT. declaration, statement and axioms ['Classical.choice', 'Quot.sound', 'propext'] agree with the fail-closed v2 receipt; this checker did not compile the file (Lean unavailable)
- G4: NOT_ESTABLISHED. no independent review recorded; only text-level agreement of PHAT record and Lean is established
- G5: NOT_ESTABLISHED. no independent review recorded

## What the author states is NOT established
Arithmetic of the paper is right; its reading as decay is not (see decay_ode_false).

## Questions for the reviewer
- G1 source fidelity: does the cited passage state this claim, including assumptions and quantifiers? Note the book's later use (e^{-3t} decay) is a separate claim that the ledger records as false (unit `b6.pd.decay_ode_false`).
- G4 SLU correspondence: does the SLU sentence mean the Lean statement and the book's arithmetic claim?
- G5 independent verification: reproduce the machine gates yourself (REPRODUCE.md) and try to break the unit.

## How to record a review (append to ledger/reviews.json, key `reviews`)
```json
{
 "unit": "b6.pd.delta_rate",
 "gate": "G1",
 "reviewer": "<your name>",
 "verdict": "PASS or FAIL",
 "evidence": "<what you checked>",
 "digest": "31b684d6120bbd33"
}
```
Reviews by the translating agent (Claude / Sonnet 5.5) are ignored. A review of an older digest is ignored.
