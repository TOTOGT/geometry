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
  [6] pages: chapter and index exist, links resolve, tags balance, no private-project names, no Lean claim
Standard library only. Exit 0 iff every block holds. --control plants bugs; the planted run must exit 1.
"""
import random, re, sys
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
    r = random.Random(SEED + 1); N = 20000; c = dict(sum=0, le=0, ratio=0, scale=0, idem=0, uniq=0, used=0)
    for _ in range(N):
        n = r.randint(2, 8); f = rnd_fracs(r, n, 1, 9)
        if sum(f) <= 1: continue
        c["used"] += 1; E = F(r.randint(1, 10**6), r.randint(1, 50)); a = abate(E, f)
        c["sum"] += (sum(a) != E)
        c["le"] += any(a[i] > E * f[i] for i in range(n))
        c["ratio"] += any(a[i] * f[j] != a[j] * f[i] for i in range(n) for j in range(n))
        k = F(r.randint(1, 9), r.randint(1, 9)); c["scale"] += (abate(E, [k * x for x in f]) != abate(E, f))
        g = [x / sum(f) for x in f]; c["idem"] += (abate(E, g) != abate(E, f))     # normalising first changes nothing
        lam = E / sum(f); c["uniq"] += (sum(lam * x for x in f) != E)               # lambda*f sums to E only at lambda=E/T
    ok(c["used"] > 1000, f"{c['used']} cases with T > 1")
    ok(c["sum"] == 0, "sum of abated allocations == E exactly")
    ok(c["le"] == 0, "no recipient receives more than E*f_i")
    ok(c["ratio"] == 0, "ratios a_i/a_j == f_i/f_j for all pairs")
    ok(c["scale"] == 0, "scale invariance: abating k*f equals abating f")
    ok(c["idem"] == 0, "idempotence: pre-normalising shares changes nothing")
    ok(c["uniq"] == 0, "lambda = E/T is the value with sum(lambda*f) == E (unique, since sum(f) > 0)")

def b3():
    print("[3] L7c: shares sum to T < 1")
    r = random.Random(SEED + 2); N = 10000; used = short = withres = 0
    for _ in range(N):
        n = r.randint(1, 7); f = rnd_fracs(r, n, 1, 9); T = sum(f)
        if T >= 1: f = [x / (T + F(r.randint(1, 5), r.randint(1, 5))) for x in f]; T = sum(f)
        if T >= 1: continue
        used += 1; E = F(r.randint(1, 10**6), r.randint(1, 50)); a = [E * x for x in f]
        short += (E - sum(a) == E * (1 - T) and E * (1 - T) > 0)           # the shortfall is exactly the residue
        withres += (sum(a) + E * (1 - T) == E)
    ok(used > 1000 and short == used, f"{used} cases: without a residue recipient the sum is short by exactly E(1-T) in all")
    ok(withres == used, "with an explicit residue recipient of E(1-T), conservation holds in all")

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
    ok(sum(round(100 / 3) for _ in range(3)) != 100, "CONTROL: 100 cents in three equal parts, rounded separately, gives 99")
    # negative result: with tied remainders the outcome depends on position, so the allocation is not permutation-invariant
    x, _ = lr_cents(4, [3, 5]); y, _ = lr_cents(4, [5, 3])
    ok(x == [2, 2] and y == [3, 1] and sum(x) == sum(y) == 4, "NEGATIVE: E=4 cents, weights (3,5) gives (2,2) but (5,3) gives (3,1): tied remainders make the result depend on order, so a tie-break rule must be part of the model")
    t1, _ = lr_cents(5, [1, 1, 1, 1]); ok(sorted(t1) == [1, 1, 1, 2], "E=5, four equal weights: one recipient gets 2 cents; the model must name who (here: lowest index)")

def tree(r, depth):
    alive = r.random() < 0.5
    kids = [] if depth == 0 else [tree(r, depth - 1) for _ in range(r.randint(0, 3))]
    return dict(alive=alive, kids=kids)
def has_alive(n): return n["alive"] or any(has_alive(k) for k in n["kids"])
def split(n, amt, out, path):
    if n["alive"]: out.append((tuple(path), amt)); return F(0)
    ks = [k for k in n["kids"] if has_alive(k)]
    if not ks: return amt
    un = F(0)
    for k in ks: un += split(k, amt / (len(ks) + (1 if CONTROL else 0)), out, path + [len(ks)])
    return un
def b5():
    print("[5] L7e: per-stirpes tree")
    r = random.Random(SEED + 4); N = 5000; bad = badprod = 0; nonempty = 0; unall = 0
    for _ in range(N):
        t = tree(r, 4); t["alive"] = False; E = F(r.randint(1, 10**6), r.randint(1, 20)); out = []
        un = split(t, E, out, [])
        bad += (sum(a for _, a in out) + un != E)
        nonempty += bool(out); unall += (un > 0)
        for path, amt in out:
            p = F(1)
            for k in path: p /= k
            badprod += (amt != E * p)
    ok(bad == 0, f"{N} random trees: sum of allocations + unallocated == E exactly in all")
    ok(badprod == 0, "each allocation equals E times the product of 1/k over the ancestors on its path")
    ok(nonempty > 1000 and unall > 0, f"non-vacuous: {nonempty} trees with at least one recipient; {unall} trees where nobody is alive and E stays unallocated")

class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
def b6():
    print("[6] pages")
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
        ok(not re.search(r"LAW3M|CADASTRO|AI4[- ]?ME", txt, re.I), f"{page.name} names no private project")
        claims = [m for m in re.finditer(r"Lean[- ](checked|verified|compiled)", txt, re.I) if not re.search(r"\b(nothing|not|no|never|none|neither)\b", txt[max(0, m.start() - 60):m.start()], re.I)]
        ok(not claims, f"{page.name} makes no unnegated Lean-checked claim")
    c = ch.read_text(encoding="utf8")
    ok(("not legal advice" in c.lower()) and ("model" in c.lower()), "chapter carries the not-legal-advice and model-only statements")
    ok("al-Khw" not in re.sub(r"<[^>]+>", " ", c) or "unverified" in c.lower(), "any al-Khwarizmi mention is marked unverified")

def main():
    for b in (b1, b2, b3, b4, b5, b6): b()
    print("\nall blocks hold." if not fails else f"\n{len(fails)} block(s) failed.")
    sys.exit(1 if fails else 0)
main()
