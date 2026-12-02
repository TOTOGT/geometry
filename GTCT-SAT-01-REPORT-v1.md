# GTCT-SAT-01 report v1 (2 Dec 2026): nodal geometry of an orbital computing belt

Handoff: sluhcdf@gmail.com + Sonnet 5.5. L9 and the Euler book untouched. Stage 1–3 modules unchanged (78 theorems). New: `SatHCW.lean`, 11 theorems, cloud-compiled (Lean 4.32.0 / Mathlib 81a5d257), axioms propext / Classical.choice / Quot.sound only, no `sorry`. Not in CI.

## Scope read
Read (fetch, partial): Google Suncatcher paper, 39,923 of 65,674 characters verbatim; §2.2 and §4.1 yes. NOT read: pp. 10–19, equations beyond Friis, all figures (Fig. 1 tier numbers come from its caption text only). The paper does not state per-satellite initial conditions, so the lattice identification below is an inference.

## Results (status: Exact / Lean / Num / Ctrl / Eng / Open)
| # | Item | Result | Status |
|---|---|---|---|
| 1 | HCW reproduction | closed form vs DOP853: max error 1.7e-10 m (10 random sats). Bounded family: `x=A cos(nt+φ)`, `y=-2A sin(nt+φ)`; with `x_c≠0` along-track drift `-(3/2) n x_c t`, unbounded | Num, Ctrl, Lean (`bounded_family_solves`, `general_family_solves`, `shear_unbounded`) |
| 1 | Structure | in ξ=(x, y/2) the bounded family rotates rigidly; physical map `[[cos nt, ½ sin nt],[-2 sin nt, cos nt]]`, det 1 | Exact, Lean (`rigid_rotation`) |
| 1 | 81-sat lattice | paper numbers (81 sats, R=1 km, NN 100–200 m, Fig 3 y-axis 100–275 m) match a **square lattice in ξ**, s≈100 m (≈79 points in ξ-disk radius 500 m). Physical-square would give NN 70–278 m. Inference, not stated by paper | Inference |
| 3 | Exact separation bounds | `|d|²=ρ²+3ξ₂²=4ρ²−3x²`, so `ρ ≤ |d| ≤ 2ρ` for every pair over a full orbit, both attained | Exact, Lean (`pair_identity`, `pair_bounds`, `pair_bounds_attained`), Num (40 pairs × 2001 times, rel. err ≤3.7e-6) |
| 3 | Neighbour preservation | rank-ordered neighbour identity is not preserved by any lattice (intervals [s,2s] vs [√2 s, 2√2 s] overlap; 4-NN set changes: 2033 square-ξ, 1102 hex-ξ per orbit, 240 samples). First-shell edges persist iff link range ≥ 2ρ (max first-shell length 200.00 m at d₀=100) | Exact, Num, Ctrl |
| 2 | Hex vs square | in ξ, hex area/point `(√3/2)d₀²` vs `d₀²`. Reduced-basis bound proved; reduction of arbitrary lattice cited; arbitrary point sets: Thue's theorem, cited. Equal N, d_min: radius ratio 0.9306 asymptotically (computed N=81: 929.3 vs 1000 m = 0.929), ≈15.5% more sats at same R. Physical square 2000 m, physical triangular 1393 m at N=81 | Exact, Lean (`reduced_det_sq`, `reduced_det`), Num |
| 4 | λ₂, min over orbit, step-capacity weights (Fig.1 tiers 64/16/4, all pairs) | square-ξ 398.86, hex-ξ 412.54 (+3.4%). Links ≤150 m only: λ₂=0 (disconnected at some phase) for both. 4-NN, 1/d², N=81: hex-ξ 3.64e-6 vs square-ξ 2.60e-6; physical-square 4-NN disconnected at some times | Num, model-dependent |
| 5 | Belts | ring offset Δa: along-track drift (3/2)nΔa; Δa=10 km: 94.3 km/orbit, T_rel=31.8 d; Δa=1 km: 318 d. Adjacent-pair Earth-limb LOS at 650 km needs N≥7.25 per ring (k-th neighbours 7.25k). Joint periodicity only if period ratio rational | Exact |
| 6 | J2, uncontrolled, 10 orbits, 650 km SSO i=97.99° (point mass + J2, no drag/SRP) | min pair sep 99.93 → 98.44 m, cluster radius 931 → 1035 m (hex-ξ); two-body control 928.6 → 935.5 m. So J2 causes ~11% growth in 10 orbits; station-keeping needed | Num, Ctrl |
| 6 | Solar | eclipse-free for \|β\|>asin(Re/r)=65.2° at 650 km; 36% of orbit in eclipse at β=0. SSO node rate 0.9856°/day (check). Mutual shading in a planar cluster with sun normal to plane: none at first order (geometric reasoning, unchecked) | Exact, Num |
| 6 | Thermal, power, optical pointing, collision probability, station-keeping Δv, cost | not computed | Open, Eng |

## Is hexagonal optimal? (your constraint)
Proved under conditions: bounded centred HCW family; objective = pack points in a disk at fixed orbit-minimum separation; lattice point set. Then hex minimises ξ-area per point. **Fails or unproved:** (a) finite N=81 cut: optimality of the finite hex cut not proved; (b) objective λ₂: hex better only in my two weight models, no theorem; (c) link range < 2d₀ loses first-shell edges for any lattice; (d) 8×8 tier alone (≤150 m) is disconnected for both; (e) station-keeping, thermal, pointing untested, so engineering optimality is open.

## Item 8: GTCT operators
Recovered in stage 3 (no new reading): five operators `G=U∘F∘K∘C` with T fifth (Axiom 3, Axiom 9 `T*=2π`), twelve `A_i=P^i+u_i w_iᵀ`, `ε*=1/3`; K described six ways; `C₃` is the Pfaffian constraint; no multi-flux architecture found. **No mapping of the satellite problem is claimed.** Hypothesis only: HCW rotation period 2π/n has the form of T*; nothing derives either from the other. Unread sources (Ch.4, 5, 7 bodies, appendices, GTCT-2026-001 §4–8, `Fold.lean`, `Unfold.lean`, `Chain.lean`) stand.

## Item 7: Lean
Done: HCW family solves ODE, general family with drift, rigid rotation, pair identity/bounds/attainment, shear unbounded, reduced-basis hex bound. Formalizable next: lattice reduction (Mathlib has no ready 2D reduction), strict hex-vs-square density for finite sets, ring LOS inequality `r cos(π/N) ≥ Re`, T_rel formula, eclipse threshold. Not formalizable soon: J2 propagation, λ₂ optimisation, thermal and engineering claims.

## Item 9: chapter
`book4/chIV-orbital-belt.html`: dark site styling, English only, local formation model (4 lattices, d₀, three weight models, phase, play, full-orbit λ₂) and belt model (altitude, Δa, N, time, β, LOS/eclipse readout). Tested headless Chromium: no JS errors; JS λ₂ at 240 phases matches Python to 1e-12 (398.861, 412.537); no horizontal scroll at 390 px. Not added: Portuguese column, site blocks, contents page. Fig.1 capacity tiers are caption-only.

## Not claimed
No engineering feasibility, no mapping to GTCT operators, no theorem on λ₂-optimal geometry, no verification of the paper's own numbers beyond consistency.

## Open
1. Read pp. 10–19 and figures of the paper; confirm the ξ-square reading. 2. J2 with control and Δv; 3D (cross-track) component. 3. λ₂ under a physical link budget. 4. Lattice reduction in Lean. 5. CI gate for the new probe (11 theorems). 6. Settle K before any GTCT mapping.
