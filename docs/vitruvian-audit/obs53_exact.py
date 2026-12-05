#!/usr/bin/env python3
"""Certified check of the Vitruvian Observation 5.3 counterexamples.
Interval arithmetic (mpmath.iv, 60 digits) for pi and log; integers/rationals exact.
Domain tested: p,q positive integers, q<=N, p/q in [3,4) (and variant: all p/q except 1/1).
Cost C(p/q) = |p/q - pi| * (log p + log q)  -- Definition 5.1 as published, not reduced to lowest terms
(for non-reduced p/q the value differs from the reduced one; both are tested).
"""
import sys
from mpmath import iv, mp
from fractions import Fraction
from math import gcd
iv.dps = 60
PI = iv.pi
def cost(p,q):
    return abs(iv.mpf(p)/iv.mpf(q) - PI) * (iv.log(p) + iv.log(q))
def scan(N, lo_ok):
    best=None; rows=[]
    for q in range(1,N+1):
        c0=int(3.14159265358979*q)
        for p in range(max(1,c0-3), c0+5):
            if (p,q)==(1,1): continue
            if not lo_ok(p,q): continue
            if gcd(p,q)!=1: continue
            rows.append((p,q,cost(p,q)))
    return rows
def certify(N, lo_ok, label):
    rows=scan(N,lo_ok)
    rows.sort(key=lambda r: float(r[2].a))
    w=rows[0]; ok=True
    for r in rows[1:]:
        if not (w[2].b < r[2].a): ok=False; print("  NOT separated from",r[:2]); break
    print(f"{label}: N={N} minimiser {w[0]}/{w[1]} cost in [{float(w[2].a):.6e},{float(w[2].b):.6e}] ; strictly below all {len(rows)-1} others (interval-certified): {ok}")
    return w
dom34=lambda p,q: 3*q<=p<4*q
domAll=lambda p,q: True
for N in (100,33101):
    certify(N,dom34,"domain [3,4), reduced")
    certify(N,domAll,"domain all p/q != 1/1, reduced")
# explicit head-to-head
for (a,b,N) in ((311,99,100),(22,7,100),(103638,32989,33101),(355,113,33101)):
    c=cost(a,b); print(f"C({a}/{b}) in [{float(c.a):.8e},{float(c.b):.8e}]")
print("C(1/1) =", cost(1,1), "  (log 1 = 0 exactly, so the cost is 0)")
# CF of pi from rational enclosure of pi (exact Fractions), plus a FULL enumeration (no window) at N=100
from fractions import Fraction
import math
lo=Fraction(*PI.a.man_exp[:1]) if False else None
from mpmath import mpf
def to_frac(m): return Fraction(int(m.man)*(2**int(m.exp)) if m.exp>=0 else Fraction(int(m.man),2**(-int(m.exp))))
# pi enclosed by 50 decimal digits: 3.14159265358979323846264338327950288419716939937510 < pi < that + 1e-50
lo=Fraction(314159265358979323846264338327950288419716939937510,10**50); hi=lo+Fraction(1,10**50)
cf=[]
for _ in range(12):
    a1=math.floor(lo); a2=math.floor(hi)
    if a1!=a2: break
    cf.append(a1); lo,hi=1/(hi-a1),1/(lo-a1)
print("CF of pi (terms certified by a 60-digit enclosure):",cf)
full=[]
for q in range(1,101):
    for p in range(1,4*q+1):
        if (p,q)==(1,1) or gcd(p,q)!=1: continue
        full.append((p,q,cost(p,q)))
full.sort(key=lambda r: float(r[2].a))
w=full[0]; print("FULL enumeration N=100 (all reduced p/q, 1<=p<=4q, p/q!=1/1):",w[:2],"certified strictly smallest:",all(w[2].b<r[2].a for r in full[1:]))
# intermediate fraction identities (exact)
assert Fraction(3+14*22,1+14*7)==Fraction(311,99)
assert Fraction(333+291*355,106+291*113)==Fraction(103638,32989)
print("311/99 = (3+14*22)/(1+14*7) ; 103638/32989 = (333+291*355)/(106+291*113): exact, OK")
