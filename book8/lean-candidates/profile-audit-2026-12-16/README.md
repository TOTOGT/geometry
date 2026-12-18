# Book VIII • The factor and the density ratio
Local author-side Lean check. Independent mathematical review pending.
Source https://github.com/TOTOGT/geometry/blob/26cbdb684937d4db4633243cf402500062f3a2b7/book8/ch1-darkmatter.html#L493-L499
Readout https://github.com/TOTOGT/geometry/blob/26cbdb684937d4db4633243cf402500062f3a2b7/book8/ch1-darkmatter.html#L628-L630

Profile.lean imports the unchanged local Tribonacci candidate. The natural sequence in Candidate is separate. All real powers in Profile are defined using exp and log for positive arguments. No equivalence lemma for Lean's rpow operator is claimed.
1. For b>1, 0<x<1 the log quotient is negative. The model takes b=η.
2. Multiplying by −log b cancels the denominator. Exponentiation gives 1/x. That proves L6 on the domain and gives L7 exactly at 1/3.
3. Divide the printed contact profile by the printed CDM profile with shared positive normalization. The two reciprocal terms cancel. For β>0 the remaining x^β is strictly increasing and below 1 in the interior. Thus L8 as a claim about these two profiles fails. At β=3/2, x=1/3 it equals 1/(3√3).
4. The JavaScript comment invokes anisotropy. The readout calibrates the default value to 2.62 by a constant multiplier. A constant cannot move the maximum. A separate physical model would need its explicit dependence on radius, normalization and reproducible evidence. No conclusion about such a model, observations or lensing follows here.
Suggested correction: label the plot and its readout with the same unscaled ratio. Separate any simulated anisotropy result from that plot. Flag the inferred interior enhancement and downstream claims for review. Keep the published original in history.

Replay with version.txt pins in a Mathlib environment. Set LEAN_PATH to include this directory and resolved dependencies. Run lean -o Candidate.olean Candidate.lean then lean -o Profile.olean Profile.lean then leanchecker Candidate and leanchecker Profile. Both compiles and both checkers exited 0 locally. See the logs. The ratio conclusions depend on the displayed formulas, not on physical measurements.
