#!/usr/bin/env python3
"""Generalized prime shortcut: exact drift sign and first-orbit diagnostics."""
from math import log,isqrt
def step(x,p,q):
    return x//p if x%p==0 else (q*x+p-1)//p
def prime(n):
    return n>=2 and all(n%d for d in range(2,isqrt(n)+1))
def orbit(p,q,x=1,steps=5000,maxbits=4096):
    seen={}
    for i in range(steps):
        if x in seen: return f"cycle(length={i-seen[x]},entry={seen[x]})"
        if x.bit_length()>maxbits:return f"bit-limit({i})"
        seen[x]=i;x=step(x,p,q)
    return "step-limit"
ps=[p for p in range(2,102) if prime(p)]
print("p q gap critical_q drift exact_sign orbit_from_1")
for p,q in zip(ps,ps[1:]):
    A=q**(p-1); B=p**p
    sign=(A>B)-(A<B)
    print(f"{p} {q} {q-p} {p**(p/(p-1)):.8f} {(p-1)/p*log(q)-log(p):+.9f} {sign:+d} {orbit(p,q)}")
