#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Pablo Nogueira Grossi / G6 LLC
"""
ch04-verify.py -- Book XXXI, Chapter IV: share conservation (Phase I statement L7) in a pure model.

Run before the chapter's sentences were written (R24). Evidence class of every block: AUTHOR-RUN exact
replay (Fractions, no floats, seeded). It checks finite MODELS of allocation rules. It says nothing about
what any statute or court provides, and it is not Lean-checked.

  [1] L7a  fixed shares summing to 1:        sum of allocations == E, exactly
  [2] L7b  fixed shares summing to T > 1:    proportional abatement a_i = E f_i / T conserves E, a_i <= E f_i,
                                             preserves ratios, is scale-invariant and idempotent, and is the
                                             ONLY proportional allocation that sums to E
  [3] L7c  fixed shares summing to T < 1:    conservation needs an explicit residue recipient (control: without
                                             one the sum is short by E(1-T))
  [4] L7d  whole cents, largest remainder:   sum == E exactly, each part within one cent of its exact share;
                                             NEGATIVE: not permutation-invariant under ties; control: naive
                                             per-share rounding loses conservation
  [5] L7e  per-stirpes tree split:           sum of allocations + unallocated == E; each leaf equals E times the
                                             product of 1/k along its path (flow conservation)
  [4b] regression cases (CJ-05): zero estate, zero weights, all-integral quotas, exhaustive small grid
  [6] pages: chapter and index exist, links resolve, tags balance, no private-project names, no Lean claim
Standard library only. Exit 0 iff every block holds. --control plants bugs; the planted run must exit 1.
"""
import hashlib, random, re, sys
from fractions import Fraction as F
from html.parser import HTMLParser
from pathlib import Path
from math import floor

H = Path(__file__).resolve().parent
CONTROL = "--control" in sys.argv
SEED = 20261226
fails = []
def ok(c, msg):
    print(("  ok   " if c else "  FAIL ") + msg)
    if not c: fails.append(msg)

def rnd_fracs(r, n, lo=1, hi=12):
    return [F(r.randint(lo, hi), r.randint(lo, hi)) for _ in range(n)]
def normalise(f):
    T = sum(f); return [x / T for x in f]
def abate(E, f):
    T = sum(f)
    if CONTROL: T = T + 1          # planted bug
    return [E * x / T for x in f]

def b1():
    print("[1] L7a: shares sum to 1")
    r = random.Random(SEED); bad = 0; N = 20000
    for _ in range(N):
        n = r.randint(1, 9); f = normalise(rnd_fracs(r, n)); E = F(r.randint(0, 10**7), r.randint(1, 97))
        bad += (sum(E * x for x in f) != E)
    ok(bad == 0, f"{N} random cases, sum of E*s_i == E exactly in all")

def b2():
    print("[2] L7b: shares sum to T > 1, proportional abatement")
    r = random.Random(SEED + 1); N = 20000; c = dict(sum=0, le=0, ratio=0, scale=0, idem=0, uniq=0, uniq2=0, used=0); r2 = random.Random(SEED + 101)
    for _ in range(N):
        n = r.randint(2, 8); f = rnd_fracs(r, n, 1, 9)
        if sum(f) <= 1: continue
        c["used"] += 1; E = F(r.randint(1, 10**6), r.randint(1, 50)); a = abate(E, f)
        c["sum"] += (sum(a) != E)
        c["le"] += any(a[i] > E * f[i] for i in range(n))
        c["ratio"] += any(a[i] * f[j] != a[j] * f[i] for i in range(n) for j in range(n))
        k = F(r.randint(1, 9), r.randint(1, 9)); c["scale"] += (abate(E, [k * x for x in f]) != abate(E, f))
        g = [x / sum(f) for x in f]; c["idem"] += (abate(E, g) != abate(E, f))     # normalising first changes nothing
        lam = E / sum(f); c["uniq"] += (sum(lam * x for x in f) != E)
        lam2 = lam + F(r2.choice([-5, -3, -2, -1, 1, 2, 3, 5]), r2.randint(1, 9)); c["uniq2"] += (sum(lam2 * x for x in f) == E)               # witness: lambda=E/T gives sum E; the next line tests rivals
    z = abate(F(0), [F(3), F(2)]); ok(z == [0, 0] and sum(z) == 0, "regression E = 0: abated allocations are all 0 and conserve E (CJ-01)")
    fz = [F(3), F(2), F(5)]; az = abate(F(0), fz)
    ok(all(az[i] * fz[j] == az[j] * fz[i] for i in range(3) for j in range(3)), "regression E = 0: ratio preservation holds in the cross-multiplied form a_i f_j = a_j f_i")
    ok(c["used"] > 1000, f"{c['used']} cases with T > 1")
    ok(c["sum"] == 0, "sum of abated allocations == E exactly")
    ok(c["le"] == 0, "no recipient receives more than E*f_i")
    ok(c["ratio"] == 0, "cross-multiplied ratios a_i*f_j == a_j*f_i for all pairs")
    ok(c["scale"] == 0, "scale invariance: abating k*f equals abating f")
    ok(c["idem"] == 0, "idempotence: pre-normalising shares changes nothing")
    ok(c["uniq"] == 0, "witness: lambda = E/T gives sum(lambda*f) == E in every case (existence)")
    ok(c["uniq2"] == 0, "rival lambda != E/T never gives sum(lambda*f) == E (finite check of uniqueness; the proof is GPT-ANALYTICAL, CJ-09)")

def b3():
    print("[3] L7c: shares sum to T < 1")
    r = random.Random(SEED + 2); N = 10000; used = short = withres = 0
    for _ in range(N):
        n = r.randint(1, 7); f = rnd_fracs(r, n, 1, 9); T = sum(f)
        if T >= 1: f = [x / (T + F(r.randint(1, 5), r.randint(1, 5))) for x in f]; T = sum(f)
        if T >= 1: continue
        used += 1; E = F(r.randint(1, 10**6), r.randint(1, 50)); a = [E * x for x in f]
        short += (E - sum(a) == E * (1 - T) and E * (1 - T) > 0 and E * T < E)           # the shortfall is exactly the residue
        withres += (sum(a) + E * (1 - T) == E)
    ok(used > 1000 and short == used, f"{used} cases: without a residue recipient the sum is short by exactly E(1-T) in all")
    ok(withres == used, "with an explicit residue recipient of E(1-T), conservation holds in all")
    ok(not (F(0) * F(1, 2) < F(0)) and F(0) * F(1, 2) <= F(0), "regression E = 0, T = 1/2: E*T < E is false and E*T <= E is true, so the statement needs <= (strict only for E > 0) (CJ-02)")

def lr_cents(E, w, tie="index"):
    W = sum(w); q = [F(E * x, 1) / W for x in w]; a = [floor(x) for x in q]; left = E - sum(a)
    order = sorted(range(len(w)), key=lambda i: (-(q[i] - a[i]), i)); 
    for i in order[:left]: a[i] += 1
    return a, q
def b4():
    print("[4] L7d: whole cents, largest remainder")
    r = random.Random(SEED + 3); N = 20000; c = dict(sum=0, near=0, det=0, naive=0, naive_n=0)
    for _ in range(N):
        n = r.randint(1, 9); w = [r.randint(1, 20) for _ in range(n)]; E = r.randint(0, 10**6)
        a, q = lr_cents(E, w)
        c["sum"] += (sum(a) != E); c["near"] += any(abs(a[i] - q[i]) >= 1 for i in range(n))
        c["det"] += (lr_cents(E, w)[0] != a)
        nv = [int(q[i] + F(1, 2)) for i in range(n)]; c["naive_n"] += 1; c["naive"] += (sum(nv) != E)   # naive round-half-up
    ok(c["sum"] == 0, f"{N} random cases: sum of allocations == E cents exactly")
    ok(c["near"] == 0, "every part is within one cent of its exact share (strictly less than 1)")
    ok(c["det"] == 0, "deterministic: same input, same output")
    ok(c["naive"] > 0, f"CONTROL: naive per-share rounding loses conservation in {c['naive']} of {c['naive_n']} cases (so the check can fail)")
    ok(3 * int(F(100, 3) + F(1, 2)) != 100, "CONTROL: 100 cents in three equal parts, rounded separately (exact arithmetic), gives 99")
    # negative result: with tied remainders the outcome depends on position, so the allocation is not permutation-invariant
    x, _ = lr_cents(4, [3, 5]); y, _ = lr_cents(4, [5, 3])
    ok(x == [2, 2] and y == [3, 1] and sum(x) == sum(y) == 4, "NEGATIVE: E=4 cents, weights (3,5) gives (2,2) but (5,3) gives (3,1): tied remainders make the result depend on order, so a tie-break rule must be part of the model")
    t1, _ = lr_cents(5, [1, 1, 1, 1]); ok(sorted(t1) == [1, 1, 1, 2], "E=5, four equal weights: one recipient gets 2 cents; the model must name who (here: lowest index)")

def b4r():
    print("[4b] regression cases and exhaustive small grid (CJ-03, CJ-05)")
    a, q = lr_cents(0, [1, 2, 3]); ok(a == [0, 0, 0], "regression E = 0: all allocations are 0")
    a, q = lr_cents(7, [0, 3, 0, 4]); ok(a == [0, 3, 0, 4] and sum(a) == 7, "regression zero weights: zero-weight recipients get 0; the rest are exact here")
    a, q = lr_cents(6, [1, 2, 3]); ok(a == [1, 2, 3] and all(x.denominator == 1 for x in q), "regression all-integral quotas (m = 0, r = 0): no extra cent is awarded, conservation holds (CJ-03)")
    cases = bad = badbound = badneg = badextra = badzero = integral = 0
    for n in range(1, 6):
        for w in __import__("itertools").product(range(0, 5), repeat=n):
            if sum(w) == 0: continue
            for E in range(0, 13):
                a, q = lr_cents(E, list(w)); cases += 1
                fl = [floor(x) for x in q]
                bad += (sum(a) != E); badbound += any(abs(a[i] - q[i]) >= 1 for i in range(n)); badneg += any(x < 0 for x in a)
                badextra += any(a[i] > fl[i] and q[i] == fl[i] for i in range(n)); badzero += any(w[i] == 0 and a[i] != 0 for i in range(n))
                integral += all(x.denominator == 1 for x in q)
    ok(cases > 30000, f"{cases} exhaustive cases (n <= 5, weights 0..4 with positive total, E = 0..12)")
    ok(bad == 0 and badbound == 0 and badneg == 0, "conservation, strict one-cent bound and non-negativity hold in all")
    ok(badextra == 0, "an extra cent never goes to a recipient whose quota is an integer")
    ok(badzero == 0, "a zero weight always receives 0")
    ok(integral > 0, f"non-vacuous: {integral} of these cases have all quotas integral (m = 0)")

def tree(r, depth):
    alive = r.randint(0, 1) == 1
    kids = [] if depth == 0 else [tree(r, depth - 1) for _ in range(r.randint(0, 3))]
    return dict(alive=alive, kids=kids)
def has_alive(n): return n["alive"] or any(has_alive(k) for k in n["kids"])
def split(n, amt, out, path):
    if n["alive"]: out.append((tuple(path), amt, bool(n["kids"]))); return F(0)
    ks = [k for k in n["kids"] if has_alive(k)]
    if not ks: return amt
    un = F(0)
    for k in ks: un += split(k, amt / (len(ks) + (1 if CONTROL else 0)), out, path + [len(ks)])
    return un
def b5():
    print("[5] L7e: per-stirpes tree")
    r = random.Random(SEED + 4); N = 5000; bad = badprod = 0; nonempty = 0; unall = 0; internal = 0
    for _ in range(N):
        t = tree(r, 4); t["alive"] = False; E = F(r.randint(1, 10**6), r.randint(1, 20)); out = []
        un = split(t, E, out, [])
        bad += (sum(x[1] for x in out) + un != E); internal += any(x[2] for x in out)
        nonempty += bool(out); unall += (un > 0)
        for path, amt, _int in out:
            p = F(1)
            for k in path: p /= k
            badprod += (amt != E * p)
    ok(bad == 0, f"{N} random trees: sum of allocations + unallocated == E exactly in all")
    ok(badprod == 0, "each allocation equals E times the product of 1/k over the ancestors on its path")
    ok(internal > 0, f"{internal} trees where a living INTERNAL node (one with children) is a recipient: recipients are not only structural leaves (CJ-04)")
    ok(nonempty > 1000 and unall > 0, f"non-vacuous: {nonempty} trees with at least one recipient; {unall} trees where nobody is alive and E stays unallocated")

PRIVATE_HASHES = set(['1b522736a9294392b1a6fb9bb012914eac0cfadf54cc57bfd06f91dcae8c5de1', 'a6541c8ce931876c9b2f6198f954e6624f5f7a165919fe55bc3d62df80f8d3e9', 'dd64642e2be56e71d55ef11c666ec426b80f44b641d27cbabc31d251e00a270f', 'de71292b22fa263f39fcc8a5816f7cd641ffc00604a8ba0463e9335452f09300', 'deb90661707704cfaba5ffeb115009fcc1015b0fa32f1042bb620690830c64b3'])
def private_hits(txt):
    """Hashed check: the confidential project names are kept as hashes so this file does not publish them."""
    t = txt.lower(); words = re.findall(r"[a-z0-9]+", t); toks = re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", t)
    cands = set(toks) | {x.replace("-", "").replace("_", "") for x in toks} | {a + " " + b for a, b in zip(words, words[1:])}
    return sorted(c for c in cands if hashlib.sha256(c.encode()).hexdigest() in PRIVATE_HASHES)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
def b6():
    print("[6] pages")
    planted = [("".join(["law", "3m"]) + " notes"), ("see " + "".join(["cad", "astro"])), ("the " + "-".join(["ai4", "me"]) + " code"), ("AI4 " + "ME")]
    ok(all(private_hits(x) for x in planted) and not private_hits("share conservation of an estate"), "CONTROL: the hashed check catches each planted private name and passes ordinary text")
    ch = H / "ch04-algebra-of-inheritance.html"; ix = H / "index.html"
    if not ch.exists(): ok(False, "ch04-algebra-of-inheritance.html missing"); return
    for page in (ix, ch):
        s = page.read_text(encoding="utf8"); p = P(); p.feed(s)
        ok(not p.st and not p.bad, f"{page.name} tags balance")
        for u in re.findall(r'href="([^"]+)"', s):
            if u.startswith(("http", "#", "mailto")): continue
            tgt = (page.parent / u.split("#")[0]).resolve()
            ok(tgt.exists(), f"{page.name} -> {u}")
        txt = re.sub(r"<[^>]+>", " ", s)
        ok(not private_hits(txt), f"{page.name} names no private project (hashed check)")
        claims = [m for m in re.finditer(r"Lean[- ](checked|verified|compiled)", txt, re.I) if not re.search(r"\b(nothing|not|no|never|none|neither)\b", txt[max(0, m.start() - 60):m.start()], re.I)]
        ok(not claims, f"{page.name} makes no unnegated Lean-checked claim")
    c = ch.read_text(encoding="utf8")
    ok(("not legal advice" in c.lower()) and ("model" in c.lower()), "chapter carries the not-legal-advice and model-only statements")
    ok("al-Khw" not in re.sub(r"<[^>]+>", " ", c) or ("not supported" in c.lower() and "source-checked" in c.lower()), "any al-Khwarizmi mention separates the source-checked purpose and patronage from the origin claim, which is marked not supported (CJ-16)")

def main():
    src = Path(__file__).read_text()
    ok(("r.rand" + "om()") not in src and ("rou" + "nd(") not in src, "script contains no floating-point sampling or rounding call (CJ-05)")
    for b in (b1, b2, b3, b4, b4r, b5, b6): b()
    print("\nall blocks hold." if not fails else f"\n{len(fails)} block(s) failed.")
    sys.exit(1 if fails else 0)
main()
