#!/usr/bin/env python3
"""Symbolic and exact-rational check of the Book VI per-mode algebra (stdlib only).
Polynomials in A,B,s,x,e are dicts {exponent-tuple: Fraction}.  This is evidence for the identity as a polynomial identity,
independent of Lean; it does not prove the inequality chain, which is the Lean file's job."""
import random, sys
from fractions import Fraction as F
V = 5
def P(i): return {tuple(1 if k == i else 0 for k in range(V)): F(1)}
def add(p, q, c=1):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + c * v
        if r[k] == 0: del r[k]
    return r
def mul(p, q):
    r = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2)); r[k] = r.get(k, 0) + v1 * v2
            if r[k] == 0: del r[k]
    return r
def pw(p, n):
    r = {tuple([0] * V): F(1)}
    for _ in range(n): r = mul(r, p)
    return r
A, B, s, x, e = (P(i) for i in range(V))
d = add(A, mul(B, pw(s, 2)))
lhs = add(mul(d, add(mul(A, pw(x, 2)), mul(B, pw(e, 2)))), pw(add(mul(A, x), mul(mul(B, s), e), -1), 2), -1)
rhs = mul(mul(A, B), pw(add(mul(s, x), e), 2))
ok_id = add(lhs, rhs, -1) == {}
print("polynomial identity d(Ax^2+Be^2)-(Ax-Bse)^2 = AB(sx+e)^2:", ok_id)
random.seed(0); bad = 0; n = 20000
for _ in range(n):
    a, b, ss, xx, ee = (F(random.randint(-9, 9), random.randint(1, 9)) for _ in range(5))
    a, b = abs(a), abs(b); dd = a + b * ss * ss
    if dd <= 0: continue
    xh = b * ss * (ss * xx + ee) / dd; err2 = (xh - xx) ** 2; q = a * xx * xx + b * ee * ee
    if xh - xx != (b * ss * ee - a * xx) / dd or err2 > q / dd or (dd >= 1 and err2 > q): bad += 1
print("exact-rational random checks (error closed form, err^2<=Q/d, err^2<=Q if d>=1): %d samples, %d violations" % (n, bad))
sys.exit(0 if ok_id and bad == 0 else 1)
