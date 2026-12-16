#!/usr/bin/env python3
"""make_phat_records.py -- PHAT / SLU line-by-line records for the chapter
"The Geometry of Information Loss" (Book VI).

Reads run.log (the real output of ch-geometry-of-information-loss-verify.py),
pairs the i-th PASS/FAIL line with the i-th metadata entry below, and writes

  ch-geometry-of-information-loss.ckfu        illustrative .ckfu-style text
  ch-geometry-of-information-loss.records.json  canonical JSON, SHA-256 per record

Format: the object / slu / math / lean / proof shape of PHAT-SLU-DESIGN-NOTE
v4 section 3 (illustrative, not a specification), with provenance, depends,
calc and status fields added.  Status is copied from the run, never typed.

Verification tiers used here:
  script-checked      an exact or high-precision computation in the verify script
  sampled-evidence    random or adversarial sampling; evidence, not proof
  control             a false claim that the same test must reject
  stated-not-checked  stated in the chapter, not checked by any script here
"""
import hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = (HERE / "ch-geometry-of-information-loss-verify.out.txt").read_text().splitlines()
SCRIPT = HERE / "ch-geometry-of-information-loss-verify.py"
PAGE = HERE / "ch-geometry-of-information-loss.html"
SRC = "Heat-Recovery v0.5.1 (G6 LLC, 2026), Heat.tex"
CMD = "python3 ch-geometry-of-information-loss-verify.py"

lines = [l for l in RUN if l.startswith("PASS") or l.startswith("FAIL")]

# (id, tier, slu, math, source, depends, not_established)
M = [
 ("gil-01","script-checked","The sampled sine vectors are eigenvectors of the one-dimensional grid Laplacian, to better than one part in 10^11.","A v_k = mu_k v_k, mu_k = 4(N+1)^2 sin^2(k pi / (2(N+1)))",SRC+" l.339; script block [1]",[],"Residual is numerical; the closed form is not derived here."),
 ("gil-02","script-checked","On a seven-by-seven grid, products of sines are eigenvectors, with eigenvalue the sum of the one-axis values.","A_2 (v_k1 (x) v_k2) = (mu_k1 + mu_k2)(v_k1 (x) v_k2), N = 7",SRC+" l.372 (Theorem 1); block [1]",["gil-01"],"Only the sampled index set is tested, not every pair."),
 ("gil-03","script-checked","The same tensor-sum statement holds in three dimensions with four points per axis.","A_3 = sum of axis operators, N = 4",SRC+" l.372 (Theorem 1); block [1]",["gil-01"],"Only the sampled index set is tested."),
 ("gil-04","script-checked","With seven points per axis, the condition number equals cot squared of pi over sixteen.","kappa = mu_N / mu_1 = cot^2(pi/(2(N+1))), N = 7",SRC+" l.382; block [2]",["gil-01"],"Floating-point evaluation of a closed form."),
 ("gil-05","script-checked","The same identity holds at 63 points per axis.","kappa = cot^2(pi/(2(N+1))), N = 63",SRC+" l.382; block [2]",["gil-04"],""),
 ("gil-06","script-checked","The same identity holds at 255 points per axis.","kappa = cot^2(pi/(2(N+1))), N = 255",SRC+" l.382; block [2]",["gil-04"],""),
 ("gil-07","script-checked","The same identity holds at 1023 points per axis.","kappa = cot^2(pi/(2(N+1))), N = 1023",SRC+" l.382; block [2]",["gil-04"],""),
 ("gil-08","script-checked","The condition number at seven points per axis is 25.274, the value the page quotes.","kappa(N=7) = 25.274142369",SRC+" l.384; block [2]",["gil-04"],""),
 ("gil-09","script-checked","In one dimension the condition number at N = 7 is 25.274.","kappa_1 = (1 mu_N)/(1 mu_1)",SRC+" l.384; block [2]",["gil-01"],""),
 ("gil-10","script-checked","In two dimensions it is the same number, because the factor of two cancels.","kappa_2 = (2 mu_N)/(2 mu_1)",SRC+" l.384-385; block [2]",["gil-02"],"Holds on isotropic grids only; l.385 notes anisotropic grids differ."),
 ("gil-11","script-checked","In three dimensions it is the same number again.","kappa_3 = (3 mu_N)/(3 mu_1)",SRC+" l.384-385; block [2]",["gil-03"],"Isotropic grids only."),
 ("gil-12","script-checked","The condition number divided by 4(N+1)^2/pi^2 tends to one, so it grows like the inverse square of the mesh size.","kappa / (4(N+1)^2/pi^2) -> 1",SRC+" l.382; block [2]",["gil-07"],"One numeric point (N = 1023); the limit is not proved here."),
 ("gil-13","script-checked","The number of modes below the tolerance is 4, 13 and 38 in one, two and three dimensions.","#{k in Z_{>0}^d : |k|^2 < 25} = 4, 13, 38",SRC+" l.622-629; block [3]",[],"Exact integer enumeration."),
 ("gil-14","script-checked","On the square the 13 modes split as 4 + 4 + 3 + 2 by first coordinate.","sum over a=1..4 of #{b : a^2+b^2 < 25} = 13",SRC+" l.629; block [3]",["gil-13"],""),
 ("gil-15","script-checked","The pairs (3,4) and (4,3) sit exactly on the tolerance and are left out.","3^2 + 4^2 = 25",SRC+" l.629; block [3]",["gil-14"],""),
 ("gil-16","script-checked","The mode count rises with dimension: 4, 13, 38, 82, 172, 271 for one to six.","counts strictly increasing, d = 1..6",SRC+" l.629 (extends to d = 4..6; the book states d = 1..3); block [3]",["gil-13"],"Counts for d = 4, 5, 6 are this script's own enumeration, not quoted from the book."),
 ("gil-17","script-checked","Among hard cutoffs, keeping eight modes gives the smallest worst-case bound.","argmin_m sqrt(eps^2 e^{2 T lam_m} + 1/lam_{m+1}) = 8",SRC+" l.650-658; block [4]",[],"The bound is the book's upper bound for that decoder."),
 ("gil-18","script-checked","The bounds for keeping 8, 9 and 10 modes are 0.03580, 0.04350 and 0.19549.","bound(8,9,10) = 0.0358, 0.0435, 0.19549",SRC+" l.658; block [4]",["gil-17"],""),
 ("gil-19","script-checked","Keeping more modes past eight makes the guarantee worse at every step through twelve.","bound(8) < bound(9) < ... < bound(12)",SRC+" l.658; block [4]",["gil-17"],""),
 ("gil-20","script-checked","Keeping twelve modes gives a bound above 14.","bound(12) = 14.869",SRC+" l.658; block [4]",["gil-17"],""),
 ("gil-21","script-checked","The single-mode obstruction at mode ten is one over ten pi, about 0.03183.","1/(10 pi) = 0.031831",SRC+" l.707; block [4]",[],""),
 ("gil-22","script-checked","The optimal worst-case error over all decoders is 0.0343335.","sqrt(V) = sqrt(alpha + beta) = 0.034333483",SRC+" l.687-707 (Theorem 5); block [5]",["gil-17"],"For diagonal measurements and a spectral ellipsoid only."),
 ("gil-23","script-checked","The two active dual constraints are the ones for modes nine and ten.","d_j = alpha a_j + beta b_j = 1 exactly at j = 9, 10",SRC+" l.700; block [5]",["gil-22"],""),
 ("gil-24","script-checked","The dual left sides at modes 8, 11 and 13 are 6.189, 1.205 and 1.682.","d_8, d_11, d_13 = 6.189, 1.205, 1.682",SRC+" l.704; block [5]",["gil-22"],""),
 ("gil-25","script-checked","The dual is feasible at every mode from 14 to 399.","alpha a_j >= 1 for j = 14..399",SRC+" l.686; block [5]",["gil-22"],"Finite range; the all-modes claim rests on a_j increasing."),
 ("gil-26","script-checked","A primal witness on modes nine and ten exactly exhausts both budgets.","a_9 z_9 + a_10 z_10 = 1, b_9 z_9 + b_10 z_10 = 1",SRC+" l.704; block [5]",["gil-22"],""),
 ("gil-27","script-checked","The primal witness is a legal point: both coordinates are non-negative.","z_9, z_10 >= 0",SRC+" l.704; block [5]",["gil-26"],""),
 ("gil-28","script-checked","The primal value equals the dual value (strong duality), to about 2e-19.","z_9 + z_10 = V = alpha + beta",SRC+" l.686-687; block [5]",["gil-26","gil-22"],"Numerical gap, not a proof of duality."),
 ("gil-29","script-checked","The witness values are 0.00087145 and 0.00030733, matching the book.","z_9, z_10 = 0.00087145, 0.00030733",SRC+" l.704; block [5]",["gil-26"],""),
 ("gil-30","script-checked","Redoing the solve in 60-digit decimal arithmetic reproduces alpha, beta and V to one part in 10^9.","Decimal(prec = 60) solve agrees with double",SRC+" l.708 (the note says the float computation is not the proof); block [5]",["gil-22"],"Higher precision, same method; not an independent algorithm."),
 ("gil-31","script-checked","The 60-digit solution is dual-feasible at modes 1 through 13.","alpha_d a_j + beta_d b_j >= 1, j = 1..13",SRC+" l.682; block [5]",["gil-30"],""),
 ("gil-32","script-checked","The optimal decoder keeps 89.7% of mode 8, 19.4% of mode 9 and 0.46% of mode 10.","beta b_j / d_j at j = 8, 9, 10",SRC+" l.707; block [5]",["gil-22"],""),
 ("gil-33","script-checked","The best hard cutoff, 0.0357985, is 4.27% above the optimum.","0.0357985 / sqrt(V) - 1 = 0.04267",SRC+" l.707; block [5]",["gil-17","gil-22"],""),
 ("gil-34","script-checked","The best hard cutoff is 12.46% above the single-mode bound.","0.0357985 * 10 pi - 1 = 0.1246",SRC+" l.707; block [5]",["gil-17","gil-21"],"Corrects the 12.47% of earlier editions; the script prints 12.4643%."),
 ("gil-35","sampled-evidence","In 60,000 random admissible source and noise pairs, the decoder's error never exceeded the optimum.","max error 0.0281474 < sqrt(V) = 0.0343335",SRC+" l.687-697 (proof by an identity); block [5]",["gil-22"],"Sampling is evidence. The proof is the algebraic identity d(Ax^2+B eta^2) - (Ax - B s eta)^2 = AB(sx+eta)^2."),
 ("gil-36","sampled-evidence","Choosing the noise to cancel the signal on every pair of modes, the error stays below the optimum.","max adversarial error 0.0342897 < sqrt(V)",SRC+" l.687-697; block [5]",["gil-35"],"A search, not an exhaustive optimization."),
 ("gil-37","script-checked","The witness and its negative both produce the all-zero record.","x*, -x* consistent with y = 0",SRC+" l.665-667; block [5]",["gil-26"],""),
 ("gil-38","script-checked","On that zero record the decoder's error equals the optimum, so the bound is attained.","error(x*) = ||x*|| = sqrt(V)",SRC+" l.667, 687; block [5]",["gil-37","gil-22"],"Lower bound for this decoder; the all-decoder lower bound is the book's argument."),
 ("gil-39","script-checked","Backward Euler on one mode, with time step equal to mesh size squared, has second-order error in the mesh size.","error ratio under N -> 2N+1 tends to 4",SRC+" l.317; block [6]",[],"One mode only; the general O(tau + h^2) bound is the book's theorem."),
 ("gil-40","control","The false claim that the best cutoff is nine modes is rejected.","not (argmin = 9)","control, block [7]",["gil-17"],"A control shows the test can fail."),
 ("gil-41","control","The false claim that the condition number is tan squared is rejected.","not (kappa = tan^2(pi/16))","control, block [7]",["gil-04"],""),
 ("gil-42","control","The false claim of 14 modes on the square is rejected.","not (count_2 = 14)","control, block [7]",["gil-14"],""),
 ("gil-43","control","The false claim that 0.0357985 is the optimum is rejected.","not (sqrt(V) = 0.0357985)","control, block [7]",["gil-22"],""),
 ("gil-44","control","The false claim of first-order Euler convergence is rejected.","not (ratio -> 2)","control, block [7]",["gil-39"],""),
 ("gil-45","control","The false claim that the sampled worst error is below 0.9 times the optimum is rejected.","not (worst <= 0.9 sqrt(V))","control, block [7]",["gil-36"],""),
]

# Statements the chapter makes that no script here checks.
STATED = [
 ("gil-S1","stated-not-checked","For the observation map, the best lower constant is the square root of one minus rho squared, where rho is the cosine of the smallest angle between the model subspace and the kernel.","delta(M,P) = sqrt(1 - rho(M,P)^2)",SRC+" l.541-548 (Theorem 3)",[],"Not re-proved here. The Heat book's own Lean file is outside this chapter's evidence."),
 ("gil-S2","stated-not-checked","The sensor theorems for the interval, the cube and the rectangle are treated in the book.","Theorems 7-9",SRC+" l.770-805",[],"Not part of this chapter's script."),
 ("gil-S3","stated-not-checked","The stationary-PDE fold is treated in the book.","Theorem 10",SRC+" l.958",[],"Not part of this chapter's script."),
 ("gil-S4","stated-not-checked","The upper bound for the optimal decoder follows from an algebraic identity.","d(Ax^2 + B eta^2) - (Ax - B s eta)^2 = AB (s x + eta)^2 >= 0",SRC+" l.697",[],"Proof is the book's; sampling in gil-35, gil-36 is evidence only."),
]

assert len(lines) == len(M), (len(lines), len(M))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ctx = {"script": SCRIPT.name, "script_sha256": sha(SCRIPT), "page": PAGE.name,
       "page_sha256": sha(PAGE), "run_log_sha256": hashlib.sha256((HERE/"ch-geometry-of-information-loss-verify.out.txt").read_bytes()).hexdigest(),
       "source": SRC, "lean": "none: these records link Python checks, not Lean statements"}
recs = []
for ln, (rid, tier, slu, math, src, dep, noest) in zip(lines, M):
    ok = ln.startswith("PASS")
    detail = ln.split("  ", 2)[-1].strip() if "  " in ln else ""
    recs.append({"id": rid, "tier": tier, "slu": slu, "math": math, "provenance": src,
                 "depends": dep, "calc": CMD, "run_line": ln.strip(),
                 "status": ("PASS" if ok else "FAIL"), "not_established": noest})
for rid, tier, slu, math, src, dep, noest in STATED:
    recs.append({"id": rid, "tier": tier, "slu": slu, "math": math, "provenance": src,
                 "depends": dep, "calc": "none", "run_line": "",
                 "status": "NOT CHECKED HERE", "not_established": noest})
ids = {r["id"] for r in recs}
for r in recs:
    assert all(d in ids for d in r["depends"]), r["id"]
    r["sha256"] = hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "sha256"},
                    sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

fails = [r["id"] for r in recs if r["status"] == "FAIL"]
(HERE/"ch-geometry-of-information-loss.records.json").write_text(
    json.dumps({"context": ctx, "records": recs}, indent=1, ensure_ascii=False) + "\n")

out = ["-- PHAT / SLU records for \"The Geometry of Information Loss\" (Book VI)",
       "-- Illustrative .ckfu-style text (PHAT-SLU-DESIGN-NOTE v4, section 3). Not a PHAT specification.",
       "-- script %s sha256 %s" % (ctx["script"], ctx["script_sha256"]),
       "-- page   %s sha256 %s" % (ctx["page"], ctx["page_sha256"]),
       "-- lean: none. %s" % ctx["lean"], ""]
for r in recs:
    out += ["object %s" % r["id"],
            "    slu:         %s" % r["slu"],
            "    math:        %s" % r["math"],
            "    lean:        none (no Lean statement for this item)",
            "    provenance:  %s" % r["provenance"],
            "    depends:     %s" % (", ".join(r["depends"]) or "none"),
            "    calc:        %s" % r["calc"],
            "    tier:        %s" % r["tier"],
            "    status:      %s" % r["status"]]
    if r["run_line"]:
        out.append("    run:         %s" % r["run_line"][:170])
    if r["not_established"]:
        out.append("    not established: %s" % r["not_established"])
    out += ["end", ""]
(HERE/"ch-geometry-of-information-loss.ckfu").write_text("\n".join(out))
print("records:", len(recs), " PASS:", sum(r["status"]=="PASS" for r in recs),
      " not checked here:", sum(r["status"]=="NOT CHECKED HERE" for r in recs), " FAIL:", len(fails))
sys.exit(1 if fails else 0)
