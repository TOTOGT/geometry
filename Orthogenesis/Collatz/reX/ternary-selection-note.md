# U3: ternary selection theorem for the original permutation L (TernarySelection.lean)

Status: compiled, Lean 4.32.0 / Mathlib v4.32.0, standalone (imports Mathlib only), no `sorry`, axioms propext, Classical.choice, Quot.sound.

Convention: L on all integers, n = x / 3 (floor), r = x % 3: L(3n)=2n, L(3n+1)=4n+1, L(3n+2)=4n+3. `L_bijOn_nonneg`: L permutes the nonnegative integers (L(x) even iff r=0, L(x)=1 mod 4 iff r=1, L(x)=3 mod 4 iff r=2).

- `tv_eq_iff`: first k residue symbols of x and y agree iff 3^k | x - y (all integers). Proof: on a common branch 3(Lx - Ly) = c(x - y), c in {2,4} coprime to 3, then induction.
- `exists_unique_rep`: every ternary word of length k (as `List.Vector (Fin 3) k`) is the itinerary of exactly one r in [0, 3^k) (injectivity by `tv_eq_iff`, then cardinality 3^k).

Independent test (`ternary-selection-check.py`, no Lean): k <= 7, brute-force iff on a window including negatives, unique representatives, L injective on a 3^9 window. Passes.

Not claimed: anything about convergence of Collatz trajectories, the relation of L to the shortcut map T (not formalized here), or the geometry-repo attachment (not done; needs a local branch in ~/Desktop/geometry).
