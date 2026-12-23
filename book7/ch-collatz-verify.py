#!/usr/bin/env python3
"""ch-collatz-verify.py -- verify script for book7/ch-collatz.html (Lothar Collatz, "The path chosen by an integer").

Blocks (the page quotes nothing this script does not print):
  [1] the permutation L and the shortcut map T (bijection, merging, the orbit of 8)
  [2] the selection identity: common prefix length = v_q(x - y), q = 2 for T and q = 3 for L
  [3] mean logarithmic slopes of L and T
  [4] the cut-rank bound: endpoint counts for k = 4, 8, 12, 16, the fixed-b bounds, the offset lemma
  [5] the ternary-tower stationary law: c_a = 2^a * pi_a(-1), argmax at -1, c_1 = 4/3, c_2 = 88/63,
      the public Lean window  2^-a <= M_a <= (22/63)(11/21)^(a-2),  submultiplicativity M_{a+b} <= M_a M_b
  [6] deterministic population versus stationary law: TV <= 2^-n * sum_{j<a} C(n,j)
  [7] the Lean receipt for the two-sided enclosure 1462/1000 <= C <= 1497/1000 (read from a text file)
  [8] the data embedded in the page equals what this script recomputes

Primary sources: J. C. Lagarias, "The 3x+1 problem and its generalizations" (history); R. Terras, "A stopping
time problem on the positive integers", Acta Arith. 30 (1976); Arithmetic Tensor Geometry I Def. 5.30 and II 4.3.
Standard library only. Block [5] uses numpy for a > 7 only if it is installed, and prints SKIP otherwise.
Usage: python3 ch-collatz-verify.py            (run from the folder holding the page)
       python3 ch-collatz-verify.py --emit     (print the JSON the page embeds)
"""
import sys, os, re, json, math, itertools
from math import comb, log

FAIL = []
def check(label, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + label + (("  | " + detail) if detail else ""))
    if not ok:
        FAIL.append(label)

def vq(n, q):
    n = abs(n); k = 0
    while n % q == 0:
        n //= q; k += 1
    return k

def T(x):  return x // 2 if x % 2 == 0 else (3 * x + 1) // 2
def L(x):
    r = x % 3
    return 2 * x // 3 if r == 0 else ((4 * x - 1) // 3 if r == 1 else (4 * x + 1) // 3)

def itinerary(f, q, x, n):
    out = []
    for _ in range(n):
        out.append(x % q); x = f(x)
    return out

def common_prefix(a, b):
    c = 0
    while c < len(a) and a[c] == b[c]:
        c += 1
    return c

# ---------------------------------------------------------------- [1]
print("[1] the permutation L and the shortcut map T")
img = sorted(L(x) for x in range(3, 3 * 2000 + 3))   # inputs 3..6002
check("L sends 3j,3j+1,3j+2 to 2j,4j+1,4j+3 (spot)", all((L(3*j), L(3*j+1), L(3*j+2)) == (2*j, 4*j+1, 4*j+3) for j in range(1, 500)))
check("L is injective on 1..30000", len({L(x) for x in range(1, 30001)}) == 30000)
check("L image of 1..3N covers all of 1..N (partition)", set(range(1, 2001)) <= {L(x) for x in range(1, 6001)})
check("T merges: T(16) = T(5) = 8", T(16) == 8 == T(5))
orbT = [8];
while orbT[-1] != 1: orbT.append(T(orbT[-1]))
orbL = [8]
for _ in range(3): orbL.append(L(orbL[-1]))
check("orbit of 8 under T is 8,4,2,1", orbT == [8, 4, 2, 1], str(orbT))
check("orbit of 8 under L starts 8,11,15,10", orbL == [8, 11, 15, 10], str(orbL))
def U(n):   # Lagarias (2010): U(2n)=3n, U(4n+1)=3n+1, U(4n+3)=3n+2
    if n % 2 == 0: return 3 * (n // 2)
    return 3 * ((n - 1) // 4) + 1 if n % 4 == 1 else 3 * ((n - 3) // 4) + 2
check("U = L inverse: U(L(x)) = x and L(U(x)) = x on 1..30000", all(U(L(x)) == x for x in range(1, 30001)) and all(L(U(x)) == x for x in range(1, 30001)))
orbU = [8]
for _ in range(7): orbU.append(U(orbU[-1]))
check("orbit of 8 under U is 8,12,18,27,20,30,45,34", orbU == [8, 12, 18, 27, 20, 30, 45, 34], str(orbU))
check("U(2)=3 and U(3)=2: the cycle 2,3 (Burkardt's 2 -> 3 -> 2 under L, reversed)", U(2) == 3 and U(3) == 2 and L(2) == 3 and L(3) == 2)

# ---------------------------------------------------------------- [2]
print("[2] selection identity: common prefix length = v_q(x - y)")
bad = 0; tot = 0
for x in range(1, 400):
    for y in range(x + 1, 400):
        a, b = itinerary(T, 2, x, 20), itinerary(T, 2, y, 20); tot += 1
        if common_prefix(a, b) != min(vq(y - x, 2), 20): bad += 1
check("T, all pairs below 400, 20 steps", bad == 0, "%d pairs, %d exceptions" % (tot, bad))
bad = 0; tot = 0
for x in range(1, 300):
    for y in range(x + 1, 300):
        a, b = itinerary(L, 3, x, 12), itinerary(L, 3, y, 12); tot += 1
        if common_prefix(a, b) != min(vq(y - x, 3), 12): bad += 1
check("L, all pairs below 300, 12 steps", bad == 0, "%d pairs, %d exceptions" % (tot, bad))
for q, f, n in ((2, T, 10), (3, L, 7)):
    words = {tuple(itinerary(f, q, x, n)) for x in range(q ** n)}
    check("q=%d: the %d residues mod q^%d give %d distinct words" % (q, q ** n, n, q ** n), len(words) == q ** n)
check("all-odd word of length n occurs at 2^n - 1 (n=1..20)", all(itinerary(T, 2, 2 ** n - 1, n) == [1] * n for n in range(1, 21)))

# ---------------------------------------------------------------- [3]
print("[3] mean logarithmic slopes")
sL = (log(2/3) + 2 * log(4/3)) / 3
sT = (log(1/2) + log(3/2)) / 2
check("L: mean log slope = (1/3) log(32/27) = %.5f > 0" % sL, abs(sL - log(32/27) / 3) < 1e-15 and sL > 0)
check("T: mean log slope = (1/2) log(3/4) = %.5f < 0" % sT, abs(sT - log(3/4) / 2) < 1e-15 and sT < 0)

# ---------------------------------------------------------------- [4]
print("[4] cut-rank bound for T")
def endpoints(k):
    s = set()
    for r in range(2 ** k):
        t = r
        for _ in range(k): t = T(t)
        s.add(t)
    return s
tab = {}
for k in (4, 8, 12, 16):
    e = endpoints(k)
    fixed_b = max(-(-comb(k, b) // 2 ** (k - b)) for b in range(k + 1))
    avg = 1.5 ** k / (k + 1)
    tab[k] = (len(e), fixed_b, avg)
    check("k=%d: endpoints %d >= fixed-b bound %d >= (3/2)^k/(k+1) = %.2f; max endpoint < 3^k" % (k, len(e), fixed_b, avg),
          len(e) >= fixed_b >= avg and max(e) < 3 ** k)
check("table values 10, 88, 1024, 12867", [tab[k][0] for k in (4, 8, 12, 16)] == [10, 88, 1024, 12867])
for k in (6, 10):
    seen = {}; ok = True
    for w in itertools.product((0, 1), repeat=k):
        b = sum(w); D = 0; bb = 0
        for s in reversed(w):
            D = 2 * D if s == 0 else 3 ** bb + 2 * D
            bb += s
        ok &= 0 <= D < 2 ** (k - b) * 3 ** b and (b, D) not in seen
        seen[(b, D)] = w
    check("offset lemma 0 <= D < 2^(k-b) 3^b, distinct for fixed b, k=%d" % k, ok)
# the identity 2^k t = 3^b r + D for actual r
ok = True
for r in range(2 ** 10):
    t = r; w = []
    for _ in range(10): w.append(t % 2); t = T(t)
    b = sum(w); D = 0; bb = 0
    for s in reversed(w):
        D = 2 * D if s == 0 else 3 ** bb + 2 * D
        bb += s
    ok &= 2 ** 10 * t == 3 ** b * r + D
check("2^k T^k(r) = 3^b r + D for all r < 2^10", ok)

# ---------------------------------------------------------------- [5]
print("[5] the ternary tower: stationary law of the averaging operator on Z/3^a")
def stationary(a, tol=1e-15, cap=20000):
    m = 3 ** a; i2 = pow(2, -1, m)
    ev = [(r * i2) % m for r in range(m)]; od = [((3 * r + 1) * i2) % m for r in range(m)]
    pi = [1.0 / m] * m
    for it in range(cap):
        new = [0.0] * m
        for r in range(m):
            h = 0.5 * pi[r]; new[ev[r]] += h; new[od[r]] += h
        d = sum(abs(new[i] - pi[i]) for i in range(m)); pi = new
        if d < tol: break
    return pi, d
PI = {}; C = {}; AM = {}
for a in range(1, 8):
    pi, resid = stationary(a)
    PI[a] = pi; m = 3 ** a
    M = max(pi); am = pi.index(M); C[a] = M * 2 ** a; AM[a] = am
    check("a=%d  c_a = 2^a * M_a = %.12f, argmax = %d (= -1 mod %d: %s), residual %.1e" % (a, C[a], am, m, am == m - 1, resid), am == m - 1 and abs(sum(pi) - 1) < 1e-12 and resid < 1e-12)
check("marginal consistency: pushing pi_{a+1} down to Z/3^a gives pi_a, a = 1..6",
      all(max(abs(sum(PI[a + 1][r + j * 3 ** a] for j in range(3)) - PI[a][r]) for r in range(3 ** a)) < 1e-12 for a in range(1, 7)))
RAT = {a: sorted(PI[a], reverse=True)[1] / max(PI[a]) for a in PI}
check("second/first ratio, a = 6, 7: %.5f, %.5f (about 0.752)" % (RAT[6], RAT[7]), abs(RAT[6] - 0.751961) < 1e-5 and abs(RAT[7] - 0.751993) < 1e-5)
check("increments c_a - c_(a-1) shrink, a = 2..7", all(C[a + 1] - C[a] < C[a] - C[a - 1] for a in range(2, 7)))
check("c_1 = 4/3", abs(C[1] - 4 / 3) < 1e-12)
check("c_2 = 88/63", abs(C[2] - 88 / 63) < 1e-12)
check("c_a increasing, a = 1..7", all(C[a] < C[a + 1] for a in range(1, 7)))
check("public Lean window 2^-a <= M_a, and M_a <= (22/63)(11/21)^(a-2) for a >= 2",
      all(2.0 ** -a <= C[a] * 2.0 ** -a * (1 + 1e-12) and C[a] * 2.0 ** -a <= (22 / 63) * (11 / 21) ** (a - 2) * (1 + 1e-12) for a in range(2, 8)))
check("c_a below the enclosure upper bound 1.497 for a <= 7", all(C[a] <= 1.497 for a in C))
Mm = {a: C[a] * 2.0 ** -a for a in C}
check("submultiplicativity M_{a+b} <= M_a M_b for a+b <= 7", all(Mm[a + b] <= Mm[a] * Mm[b] * (1 + 1e-12) for a in range(1, 7) for b in range(1, 7 - a + 1) if a + b <= 7))
try:
    import numpy as np
    def stat_np(a, iters=600):
        m = 3 ** a; i2 = pow(2, -1, m); r = np.arange(m)
        ev = (r * i2) % m; od = ((3 * r + 1) * i2) % m
        pi = np.full(m, 1.0 / m)
        for _ in range(iters):
            new = np.bincount(ev, weights=0.5 * pi, minlength=m) + np.bincount(od, weights=0.5 * pi, minlength=m)
            d = np.abs(new - pi).sum(); pi = new
        return pi, d
    ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ch-collatz-data.json")))["c"]
    CN = {}
    for a in range(1, 13):
        pi, d = stat_np(a); CN[a] = (pi.max() * 2 ** a, int(pi.argmax()) == 3 ** a - 1, d)
    check("numpy, a = 8..12: argmax at -1 and c_a matches the embedded series",
          all(CN[a][1] and abs(CN[a][0] - ref[a - 1]) < 1e-9 for a in range(8, 13)),
          "c_12 = %.12f" % CN[12][0])
except ImportError:
    print("SKIP  numpy not installed: a = 8..12 not re-run here")
except FileNotFoundError:
    print("SKIP  ch-collatz-data.json not beside this script")

# ---------------------------------------------------------------- [6]
print("[6] deterministic population versus the stationary law")
def det_dist(n, a, start=1):
    m = 3 ** a; cnt = [0] * m
    for x in range(start, start + 2 ** n):
        y = x
        for _ in range(n): y = T(y) if y else 0
        cnt[y % m] += 1
    return [c / 2 ** n for c in cnt]
TVS = {}
for n, a, st in ((16, 3, 1), (16, 3, 12345), (18, 4, 1), (20, 4, 1)):
    d = det_dist(n, a, st); p = PI[a] if a in PI else stationary(a)[0]
    tv = 0.5 * sum(abs(x - y) for x, y in zip(d, p)); bd = sum(comb(n, j) for j in range(a)) / 2 ** n
    TVS[(n, a, st)] = (tv, bd, max(d), max(p), d.index(max(d)))
    check("n=%d a=%d start=%d: TV %.8f <= bound %.8f" % (n, a, st, tv, bd), tv <= bd)
tv, bd, mx, ps, am = TVS[(20, 4, 1)]
check("n=20 a=4: deterministic max %.8f at residue %d, stationary max %.8f" % (mx, am, ps), am == 80 and abs(ps - 0.08973505) < 1e-8 and abs(mx - 0.08970833) < 1e-8)
check("bound for n=20, a=4 is 1351/1048576", abs(bd - 1351 / 1048576) < 1e-15)

# ---------------------------------------------------------------- [9]
print("[9] sampling cost: lazy chain 0.9 I + 0.1 P against P, same stationary law")
try:
    import numpy as np
    def iat(a, lazy):
        m = 3 ** a; i2 = pow(2, -1, m); r = np.arange(m); ev = (r * i2) % m; od = ((3 * r + 1) * i2) % m
        pi = np.full(m, 1.0 / m)
        for _ in range(4000):
            pi = np.bincount(ev, weights=.5 * pi, minlength=m) + np.bincount(od, weights=.5 * pi, minlength=m)
        s = int(pi.argmax()); f = np.zeros(m); f[s] = 1; f -= pi[s]
        var = (pi * f * f).sum(); g = f.copy(); tau = 1.0
        for k in range(1, 6000):
            Pg = .5 * g[ev] + .5 * g[od]
            g = (0.9 * g + 0.1 * Pg) if lazy else Pg
            term = (pi * f * g).sum() / var; tau += 2 * term
            if abs(term) < 1e-13: break
        return tau
    ref = {2: (1.14, 20.42), 4: (2.25, 31.45), 6: (2.73, 36.27), 8: (2.91, 38.09)}
    for a, (o, sl) in ref.items():
        to, ts = iat(a, False), iat(a, True)
        check("a=%d: tau_int %.2f (chain) and %.2f (lazy), ratio %.1f" % (a, to, ts, ts / to), abs(to - o) < 0.01 and abs(ts - sl) < 0.01)
except ImportError:
    print("SKIP  numpy not installed: block 9 not run")

# ---------------------------------------------------------------- [7]
print("[7] Lean receipt for the two-sided enclosure (private workspace)")
here = os.path.dirname(os.path.abspath(__file__))
rp = os.path.join(here, "ch-collatz-lean-receipt.txt")
if os.path.exists(rp):
    txt = open(rp).read()
    check("receipt states C_enclosure with 1462/1000 and 1497/1000", "1462 / 1000" in txt and "1497 / 1000" in txt)
    ax = re.findall(r"depends on axioms: \[([^\]]*)\]", txt)
    check("every audited declaration depends only on propext, Classical.choice, Quot.sound",
          len(ax) >= 4 and all(set(x.replace(" ", "").split(",")) <= {"propext", "Classical.choice", "Quot.sound"} for x in ax), "%d declarations" % len(ax))
    check("receipt names no native_decide use", "ofReduceBool" not in txt)
else:
    print("SKIP  ch-collatz-lean-receipt.txt not beside this script")

# ---------------------------------------------------------------- [8]
print("[8] the data embedded in the page")
pg = os.path.join(here, "ch-collatz.html")
if os.path.exists(pg):
    m = re.search(r'window\.CH_DATA=(\{.*?\});</script>', open(pg).read(), re.S)
    if m:
        emb = json.loads(m.group(1))
        check("embedded pi_a, a = 1..5, equal to the recomputation", all(max(abs(x - y) for x, y in zip(emb["pi"][str(a)], PI[a])) < 1e-12 for a in range(1, 6)))
        check("embedded c_a, a = 1..7, equal to the recomputation", all(abs(emb["c"][a - 1] - C[a]) < 1e-12 for a in range(1, 8)))
        check("embedded second/first ratios, a = 1..7, equal the recomputation", all(abs(emb["ratio"][a - 1] - RAT[a]) < 1e-6 for a in range(1, 8)))
        check("embedded rank table equals [4]", emb["rank"] == [[k, 2 ** k, tab[k][0], tab[k][1]] for k in (4, 8, 12, 16)])
    else:
        check("page carries the data block", False)
else:
    print("SKIP  ch-collatz.html not beside this script")

print("[HONESTY]")
print("  Established here: the selection identity on finite boxes, the cut-rank table and its proof checks, the")
print("  stationary laws to a = 7 by iteration with residual below 1e-12, the block TV bound on four cases, and the")
print("  receipt text for the enclosure. None of this is proof except where the page cites a Lean declaration.")
print("  Not established: the Collatz conjecture; lambda = 1/2 and the limit constant are not proved here; the")
print("  1462/1000 <= C <= 1497/1000 enclosure is checked by a Lean file in the private workspace, not in the public")
print("  repository, and this script only reads its receipt. The hand proofs (selection, cut-rank, block TV) are not")
print("  formalized and not independently reviewed. Iteration to a = 7 is evidence, not an exact rational computation.")

if "--emit" in sys.argv:
    out = {"pi": {str(a): PI[a] for a in range(1, 6)}, "c": [C[a] for a in range(1, 8)],
           "rank": [[k, 2 ** k, tab[k][0], tab[k][1]] for k in (4, 8, 12, 16)]}
    print("EMIT " + json.dumps(out))
print("\n%d failure(s)" % len(FAIL) if FAIL else "\nall checks passed")
sys.exit(1 if FAIL else 0)
