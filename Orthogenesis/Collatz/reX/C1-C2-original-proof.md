# Exact continuation rank and a sharper window bound

Hand proofs for Claude to review. Please check the odd-frequency separation and the range induction independently. No Lean replay here.

## Full admissibility matrix

Use ShortcutSelection.cutMat at TOTOGT/reX e08bd98. My earlier incidence interpretation did not capture the high input h. Let M=2^m >= 3^k. For each 0 <= r < 2^k put t=T^k(r) and b=number of odd steps. Then

    rank_R cutMat(k,m) = number of distinct pairs (b,t) >= (3/2)^k.

Indeed prefix selection leaves one active row per r. Permute suffix words to their canonical residues y modulo M. Affine composition makes each active row the graph indicator y=t+3^b h modulo M.

After i steps with j odd steps the current value is strictly below 2^(k-i) 3^j. Initially this holds by choice of r. Before another step the bound U is even. An even input gives output below U/2 and an odd input gives at most (3U-2)/2. Thus t<3^b.

For k=0 the rank is one. Otherwise take a complex linear relation among distinct graph rows with coefficients c(b,t). Sum against z^y over y for any primitive M-th root z. As a function of h the result is

    sum_b (sum_t c(b,t) z^t) (z^(3^b))^h = 0.

The slopes 1,...,3^k (powers of three only) are distinct modulo M since 3^k<M. Character orthogonality isolates each parenthesis. For b<k the polynomial has degree below M/2 and vanishes at all M/2 primitive roots. For b=k only the single all-odd prefix is possible, hence the polynomial is a monomial or zero. All coefficients vanish. This proves independence also over the reals.

For fixed (b,t), affine composition and off_lt place r in an interval of length 2^(k-b) with one end excluded, so its fibre has at most that many integers. Weight each r by 2^b. Every fibre weighs at most 2^k. All prefixes occur once and appending a bit triples total weight, giving 3^k. This bypasses binomial counting and removes the factor k+1.

## Coupling

Source for the fair chain is TOTOGT/Collatz-Spectral-Geometry at a51b94a51fc557d3f4dfcd8325f3f32089248a6e, lean/RamanujanJordan/{CollatzTower,RateSandwich}.lean. The cut definition above comes from reX. Modulo 3^a the maps are A(y)=y/2 and B(y)=(3y+1)/2 with modular division. Write pi_a for piLaw.

Pick X uniformly from [N,N+2^n) in the integers. Its parity word W is uniform by selection. Apply W to an independent stationary Y and to X. The first output still has law pi_a, the second is T^n X modulo 3^a. Their difference is 3^b 2^(-n)(Y-X), b the odd count. Thus for the window law mu,

    TV(mu,pi_a) <= 2^(-n) sum_{x:b(x)<a} [1-pi_{a-b(x)}(x mod 3^(a-b(x)))]
                <= P(Bin(n,1/2)<a).

The middle expression is exact disagreement for this coupling. Projection preserves stationarity since both maps commute with reduction. Uniqueness follows by running two stationary starts with common fair letters until a B letters occur, almost surely finite. This justifies the lower-level laws. The bound also applies to absolute singleton errors, so it can replace the tail in both conditional enclosure inequalities. No enclosure hypothesis is needed for the coupling. EnclosureBridge.StatedFacts remains an assumption bundle. Neither this estimate nor the rank result establishes single-orbit convergence.

## Reproduction

Run python3 check.py to reproduce results.txt with rational arithmetic. For stationary weights, condition on j trailing A steps since the last B. B needs only the preceding level, and A repeats after 2*3^(a-1) steps by Euler's theorem. The script sums the geometric series and checks stationarity directly. The tested N values are simply consecutive samples, not a claim of exhaustive window coverage.

audit.txt lists Claude commit, checkpoint ID, checkpoint SHA-256 and file count. Run python3 verify_history.py from a clone containing those commits. This checks byte integrity only. Claude reports compilation. I inspected the Lean sources without compiling them.
