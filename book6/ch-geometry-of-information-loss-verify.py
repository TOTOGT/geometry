#!/usr/bin/env python3
"""ch-geometry-of-information-loss-verify.py -- Book VI, "The Geometry of Information Loss".

Standard library only (math, itertools, decimal, random). Every number the page
quotes is printed here. Blocks:

  [1] Eigenpairs of the Dirichlet finite-difference Laplacian (1-D, 2-D, 3-D)
  [2] Condition number = cot^2(pi/(2(N+1))), independent of dimension; ~ 4(N+1)^2/pi^2
  [3] Exact lattice counts of modes below the tolerance, d = 1..6
  [4] Noisy hard-cutoff error bound, modes 1..12 (T=0.01, eps=1e-5)
  [5] Minimax decoder: dual (alpha, beta), primal witness, strong duality,
      50-digit cross-check, decoder retention, upper and lower error bound
  [6] Backward Euler: second-order convergence of the discrete heat decay
  [7] Controls: the same checks must FAIL on deliberately wrong claims

Primary source: Heat-Recovery v0.5.1 (Theorems 3-5, Sections 12-13), G6 LLC.
The page makes no claim this script does not print.
"""
import itertools
import math
import random
import sys
from decimal import Decimal, getcontext
from math import exp, pi, sin, sqrt

FAILS = []


def check(label, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + label + (("  " + detail) if detail else ""))
    if not ok:
        FAILS.append(label)


def expect_fail(label, ok, detail=""):
    """Control: a deliberately wrong claim must be rejected by the same test."""
    print(("PASS  " if not ok else "FAIL  ") + "[control] " + label
          + (("  " + detail) if detail else ""))
    if ok:
        FAILS.append("control accepted a false claim: " + label)


# ---------------------------------------------------------------- [1]
print("\n[1] Eigenpairs of the Dirichlet finite-difference Laplacian")


def mu(k, N):
    return 4 * (N + 1) ** 2 * sin(k * pi / (2 * (N + 1))) ** 2


def apply_A_1d(v, N):
    h2 = (N + 1) ** 2
    out = []
    for i in range(N):
        left = v[i - 1] if i > 0 else 0.0
        right = v[i + 1] if i < N - 1 else 0.0
        out.append(h2 * (2 * v[i] - left - right))
    return out


worst = 0.0
for N in (3, 7, 31, 127, 255):
    for k in {1, 2, N // 2 or 1, N}:
        v = [sin(k * j * pi / (N + 1)) for j in range(1, N + 1)]
        Av = apply_A_1d(v, N)
        res = max(abs(a - mu(k, N) * b) for a, b in zip(Av, v))
        scale = mu(k, N) * max(abs(b) for b in v)
        worst = max(worst, res / scale)
check("1-D: A v_k = mu_k v_k, relative residual <= 1e-11 (N up to 255)",
      worst <= 1e-11, "worst relative residual %.2e" % worst)

# d-dimensional: tensor sine, Kronecker-sum operator applied directly.
def apply_A_nd(v, N, d):
    h2 = (N + 1) ** 2
    idx = list(itertools.product(range(N), repeat=d))
    pos = {t: n for n, t in enumerate(idx)}
    out = [0.0] * len(idx)
    for n, t in enumerate(idx):
        s = 0.0
        for ax in range(d):
            s += 2 * v[n]
            for step in (-1, 1):
                u = list(t)
                u[ax] += step
                if 0 <= u[ax] < N:
                    s -= v[pos[tuple(u)]]
        out[n] = h2 * s
    return out, idx


for d, N in ((2, 7), (3, 4)):
    worstd = 0.0
    for ks in itertools.product(range(1, N + 1), repeat=d):
        if sum(ks) % 3 != 0 and ks not in {(1,) * d, (N,) * d}:
            continue  # sample; full tensor family is covered by the 1-D identity
        _, idx = apply_A_nd([0.0] * (N ** d), N, d)
        v = []
        for t in idx:
            p = 1.0
            for k, j in zip(ks, t):
                p *= sin(k * (j + 1) * pi / (N + 1))
            v.append(p)
        Av, _ = apply_A_nd(v, N, d)
        lam = sum(mu(k, N) for k in ks)
        res = max(abs(a - lam * b) for a, b in zip(Av, v))
        worstd = max(worstd, res / (lam * max(abs(b) for b in v)))
    check("%d-D (N=%d): tensor sines are eigenvectors, eigenvalue = sum of 1-D values" % (d, N),
          worstd <= 1e-11, "worst relative residual %.2e" % worstd)

# ---------------------------------------------------------------- [2]
print("\n[2] Condition number of the grid Laplacian")
for N in (7, 63, 255, 1023):
    kappa = mu(N, N) / mu(1, N)
    formula = 1 / math.tan(pi / (2 * (N + 1))) ** 2
    asym = 4 * (N + 1) ** 2 / pi ** 2
    check("N=%d: kappa = cot^2(pi/(2(N+1)))" % N,
          abs(kappa - formula) / formula < 1e-9,
          "kappa=%.6f  formula=%.6f  4(N+1)^2/pi^2=%.3f" % (kappa, formula, asym))
check("N=7 gives 25.274 (the value the page quotes)",
      abs(mu(7, 7) / mu(1, 7) - 25.274142369) < 1e-6,
      "%.9f" % (mu(7, 7) / mu(1, 7)))
for d in (1, 2, 3):
    N = 7
    kmax = d * mu(N, N)
    kmin = d * mu(1, N)
    check("d=%d, N=7: isotropic kappa independent of dimension" % d,
          abs(kmax / kmin - 25.274142369) < 1e-6, "%.9f" % (kmax / kmin))
ratio = (mu(1023, 1023) / mu(1, 1023)) / (4 * 1024 ** 2 / pi ** 2)
check("kappa / (4(N+1)^2/pi^2) -> 1 at N=1023 (the O(h^-2) law)",
      abs(ratio - 1) < 1e-4, "ratio %.8f" % ratio)

# ---------------------------------------------------------------- [3]
print("\n[3] Exact lattice counts: modes with |k|^2 < 25 (tolerance 1/(5 pi))")
counts = {}
for d in range(1, 7):
    c = 0
    for t in itertools.product(range(1, 6), repeat=d):
        if sum(x * x for x in t) < 25:
            c += 1
    counts[d] = c
    print("      d=%d: %d modes" % (d, c))
check("d=1,2,3 give 4, 13, 38", (counts[1], counts[2], counts[3]) == (4, 13, 38),
      str((counts[1], counts[2], counts[3])))
check("square: 4+4+3+2 = 13 (first coordinate 1..4)",
      sum(sum(1 for b in range(1, 6) if a * a + b * b < 25) for a in range(1, 5)) == 13)
check("(3,4) and (4,3) lie exactly at the tolerance (|k|^2 = 25)",
      3 * 3 + 4 * 4 == 25 and 4 * 4 + 3 * 3 == 25)
check("counts strictly increase with dimension (cost of dimensions)",
      all(counts[d + 1] > counts[d] for d in range(1, 6)), str(counts))

# ---------------------------------------------------------------- [4]
print("\n[4] Noisy hard cutoff, T=0.01, eps=1e-5, lambda_j=(j pi)^2")
T = 0.01
eps = 1e-5
lam = lambda j: (j * pi) ** 2
bound = {m: sqrt(eps ** 2 * exp(2 * T * lam(m)) + 1 / lam(m + 1)) for m in range(1, 13)}
lower = {m: min(1 / sqrt(lam(m)), eps * exp(T * lam(m))) for m in range(1, 13)}
for m in range(6, 13):
    print("      m=%2d  bound %.5f   lower %.5f" % (m, bound[m], lower[m]))
best = min(bound, key=bound.get)
check("best hard cutoff is m=8", best == 8, "argmin m=%d" % best)
check("m=8,9,10 give 0.03580, 0.04350, 0.19549",
      [round(bound[m], 5) for m in (8, 9, 10)] == [0.0358, 0.0435, 0.19549],
      str([round(bound[m], 5) for m in (8, 9, 10)]))
check("error rises beyond the best cutoff (m=8 < 9 < 10 < 11 < 12)",
      bound[8] < bound[9] < bound[10] < bound[11] < bound[12])
check("m=12 amplifies by orders of magnitude (> 14)", bound[12] > 14.0, "%.3f" % bound[12])
check("mode-10 obstruction 1/(10 pi) = 0.03183",
      abs(1 / (10 * pi) - 0.03183) < 5e-6, "%.6f" % (1 / (10 * pi)))

# ---------------------------------------------------------------- [5]
print("\n[5] Exact minimax decoder (Theorem 5), K=12, s=R=1")
K = 12
a = [lam(j) for j in range(1, K + 2)]                 # a_j = lambda_j / R^2, j=1..13
sig = [exp(-T * lam(j)) if j <= K else 0.0 for j in range(1, K + 2)]
b = [s * s / eps ** 2 for s in sig]


def dual_candidates():
    c = [(1 / a[K], 0.0), (1 / a[0], 0.0)]
    for i, j in itertools.combinations(range(K + 1), 2):
        D = a[i] * b[j] - a[j] * b[i]
        if D:
            c.append(((b[j] - b[i]) / D, (a[i] - a[j]) / D))
    return c


ok = [(x + y, x, y) for x, y in dual_candidates()
      if x >= 0 and y >= 0 and all(x * p + y * q >= 1 - 1e-9 for p, q in zip(a, b))]
V, alpha, beta = min(ok)
print("      dual alpha=%.10f  beta=%.10f  V=%.7f  sqrt V=%.7f" % (alpha, beta, V, sqrt(V)))
check("optimal error sqrt(V) = 0.0343335", abs(sqrt(V) - 0.0343335) < 5e-8, "%.9f" % sqrt(V))
d = [alpha * p + beta * q for p, q in zip(a, b)]
active = [j + 1 for j in range(K + 1) if abs(d[j] - 1) < 1e-7]
check("active dual constraints are modes 9 and 10", active == [9, 10], str(active))
check("dual left sides at modes 8, 11, 13 are 6.189, 1.205, 1.682",
      [round(d[7], 3), round(d[10], 3), round(d[12], 3)] == [6.189, 1.205, 1.682],
      str([round(d[7], 3), round(d[10], 3), round(d[12], 3)]))

# all higher indices (beyond K+1) are also feasible
far = all(alpha * lam(j) >= 1 for j in range(K + 2, 400))
check("dual feasible for every mode 14..399 (b_j = 0, a_j increasing)", far)

# primal witness on modes 9, 10: two equalities
det = a[8] * b[9] - a[9] * b[8]
# solve [a9 a10; b9 b10][z9; z10] = [1; 1] by Cramer's rule
z9 = (b[9] - a[9]) / det
z10 = (a[8] - b[8]) / det
print("      primal witness z9=%.8f  z10=%.8f" % (z9, z10))
check("primal witness: both budgets exactly exhausted",
      abs(a[8] * z9 + a[9] * z10 - 1) < 1e-9 and abs(b[8] * z9 + b[9] * z10 - 1) < 1e-9)
check("primal witness is feasible (z >= 0)", z9 >= 0 and z10 >= 0)
check("strong duality: sum z = V", abs((z9 + z10) - V) < 1e-12, "gap %.2e" % abs(z9 + z10 - V))
check("z9, z10 match the page (0.00087145, 0.00030733)",
      round(z9, 8) == 0.00087145 and round(z10, 8) == 0.00030733, "%.8f %.8f" % (z9, z10))

# 50-digit cross-check of the dual
getcontext().prec = 60
PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
e_ = Decimal(10) ** -5
Td = Decimal("0.01")
ad = [(Decimal(j) * PI) ** 2 for j in range(1, K + 2)]
bd = [((-Td * ad[j - 1]).exp() ** 2) / e_ ** 2 for j in range(1, K + 1)] + [Decimal(0)]
detd = ad[8] * bd[9] - ad[9] * bd[8]
alphad = (bd[9] - bd[8]) / detd
betad = (ad[8] - ad[9]) / detd
Vd = alphad + betad
check("60-digit arithmetic reproduces alpha, beta, V to 1e-9 relative",
      abs(float(alphad) - alpha) / alpha < 1e-9 and abs(float(betad) - beta) / beta < 1e-9
      and abs(float(Vd) - V) / V < 1e-9, "V = %s" % str(Vd)[:18])
# the 60-digit solution is dual feasible at every mode too
check("60-digit solution feasible at modes 1..13",
      all(alphad * ad[j] + betad * bd[j] >= 1 - Decimal(10) ** -30 for j in range(K + 1)))

# decoder retention and the comparison to the best cutoff
keep = [beta * b[j] / d[j] for j in (7, 8, 9)]
check("decoder keeps 89.7%, 19.4%, 0.46% of modes 8, 9, 10",
      [round(100 * x, 1) for x in keep[:2]] == [89.7, 19.4] and round(100 * keep[2], 2) == 0.46,
      str([round(100 * x, 3) for x in keep]))
cut = bound[8]
check("best cutoff 0.0357985 is 4.27% above optimum",
      abs(cut - 0.0357985) < 5e-8 and abs(100 * (cut / sqrt(V) - 1) - 4.27) < 0.005,
      "cutoff %.7f  excess %.4f%%" % (cut, 100 * (cut / sqrt(V) - 1)))
check("cutoff is 12.46% above the 1/(10 pi) bound",
      abs(100 * (cut * 10 * pi - 1) - 12.46) < 0.005, "%.4f%%" % (100 * (cut * 10 * pi - 1)))

# decoder x_hat_j = beta sigma_j y_j / (eps^2 d_j): upper bound by sampling.
random.seed(20261215)


def decode_error(x, eta):
    err2 = 0.0
    for j in range(K + 1):
        if j < K:
            y = sig[j] * x[j] + eta[j]
            xh = beta * sig[j] * y / (eps ** 2 * d[j])
        else:
            xh = 0.0
        err2 += (x[j] - xh) ** 2
    return sqrt(err2)


def sample_admissible():
    """Random (x, eta) with sum a x^2 <= 1 and sum eps^-2 eta^2 <= 1."""
    while True:
        x = [random.gauss(0, 1) / sqrt(a[j]) for j in range(K + 1)]
        s = sum(a[j] * x[j] ** 2 for j in range(K + 1))
        x = [v / sqrt(s) * random.random() ** 0.25 for v in x]
        eta = [random.gauss(0, 1) * eps for _ in range(K)] + [0.0]
        t = sum(e * e for e in eta) / eps ** 2
        eta = [v / sqrt(t) * random.random() ** 0.25 for v in eta]
        return x, eta


worst_err = 0.0
for _ in range(60000):
    x, eta = sample_admissible()
    worst_err = max(worst_err, decode_error(x, eta))
check("60,000 random admissible (source, noise) pairs never exceed sqrt(V)",
      worst_err <= sqrt(V) * (1 + 1e-9), "max error %.7f vs sqrt V %.7f" % (worst_err, sqrt(V)))

# Hostile search: coordinate-pair vertices, with the noise chosen to cancel the signal.
worst_err2 = 0.0
for i, j in itertools.combinations(range(K + 1), 2):
    for _ in range(40):
        t1 = random.random()
        x = [0.0] * (K + 1)
        x[i] = sqrt(random.random() / a[i])
        x[j] = sqrt(random.random() / a[j])
        s = sum(a[q] * x[q] ** 2 for q in range(K + 1))
        if s > 1:
            x = [v / sqrt(s) for v in x]
        eta = [-sig[q] * x[q] if q < K else 0.0 for q in range(K + 1)]
        t = sum(e * e for e in eta) / eps ** 2
        if t > 1:
            eta = [v / sqrt(t) for v in eta]
        worst_err2 = max(worst_err2, decode_error(x, eta))
check("noise chosen to cancel the signal on every mode pair stays below sqrt(V)",
      worst_err2 <= sqrt(V) * (1 + 1e-9), "max error %.7f" % worst_err2)

# Lower bound: the witness x* and its opposite give the same (zero) record.
xs = [0.0] * (K + 1)
xs[8], xs[9] = sqrt(z9), sqrt(z10)
eta_plus = [-sig[q] * xs[q] if q < K else 0.0 for q in range(K + 1)]
eta_minus = [sig[q] * xs[q] if q < K else 0.0 for q in range(K + 1)]
noise_ok = sum(e * e for e in eta_plus) / eps ** 2 <= 1 + 1e-9
source_ok = sum(a[q] * xs[q] ** 2 for q in range(K + 1)) <= 1 + 1e-9
rec_plus = [sig[q] * xs[q] + eta_plus[q] for q in range(K)]
rec_minus = [-sig[q] * xs[q] + eta_minus[q] for q in range(K)]
check("x* and -x* are both consistent with the all-zero record",
      noise_ok and source_ok and max(map(abs, rec_plus + rec_minus)) < 1e-18)
check("decoder error on the zero record equals sqrt(V) (bound is attained)",
      abs(decode_error(xs, eta_plus) - sqrt(V)) < 1e-12,
      "%.9f vs %.9f" % (decode_error(xs, eta_plus), sqrt(V)))

# ---------------------------------------------------------------- [6]
print("\n[6] Backward Euler on the first mode, tau = h^2, T = 1/8")
prev = None
errs = []
for N in (7, 15, 31, 63, 127, 255):
    n = (N + 1) ** 2 // 8
    tau = 1 / (N + 1) ** 2
    num = (1 + mu(1, N) * tau) ** (-n)
    e = abs(num - exp(-pi ** 2 / 8))
    errs.append(e)
    print("      N=%3d  steps=%5d  error %.4e  ratio %s" % (N, n, e, "-" if prev is None else "%.3f" % (prev / e)))
    prev = e
rs = [errs[i] / errs[i + 1] for i in range(len(errs) - 1)]
check("error ratio under N -> 2N+1 tends to 4 (second order in h with tau = h^2)",
      abs(rs[-1] - 4) < 0.02 and all(r > 3.8 for r in rs[1:]), str([round(r, 3) for r in rs]))

# ---------------------------------------------------------------- [7]
print("\n[7] Controls: the checks above must be able to fail")
expect_fail("claim best cutoff is m=9",
            min(bound, key=bound.get) == 9)
expect_fail("claim condition number is tan^2(pi/(2(N+1))) at N=7",
            abs(mu(7, 7) / mu(1, 7) - math.tan(pi / 16) ** 2) < 1e-6)
expect_fail("claim 14 modes in the square",
            counts[2] == 14)
expect_fail("claim decoder error 0.0357985 is optimal",
            abs(sqrt(V) - 0.0357985) < 5e-8)
expect_fail("claim backward Euler error ratio tends to 2 (first order)",
            abs(rs[-1] - 2) < 0.02)
bad = sqrt(V) * 0.9
expect_fail("claim worst sampled error stays below 0.9 sqrt(V)",
            worst_err2 <= bad)

# ---------------------------------------------------------------- end
print("\n[HONESTY]")
print("This script establishes the arithmetic the page quotes: the grid spectrum and")
print("condition number, the lattice counts, the cutoff table, the optimum of the finite")
print("linear program with its dual and primal certificates (in double and 60-digit")
print("arithmetic), and that the stated decoder is never worse than sqrt(V) on 60,000")
print("random and several thousand adversarial admissible pairs, and attains sqrt(V)")
print("on the zero record. The sampled upper bound is evidence; the proof is the identity")
print("d(A x^2 + B eta^2) - (A x - B s eta)^2 = A B (s x + eta)^2 in the Heat book.")
print()
print("It does NOT check: the Lean theorems, the sensor theorems (interval, cube,")
print("rectangle), the stationary-PDE fold, the PHAT/SLU record, any claim about Volume I,")
print("or that a real instrument has the deterministic error ball the model assumes.")
print("The optimum is for diagonal measurements and a spectral ellipsoid, nothing wider.")

if FAILS:
    print("\n%d FAIL:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("\nall checks passed")
