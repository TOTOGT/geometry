#!/usr/bin/env python3
"""Exact stationary tower via doubling cycles; no matrix solver or floating iteration.
Run: python3 stationary_cycle.py [max_level] (default 8).
"""
from math import gcd
from fractions import Fraction
import sys

def lift(prev, den, a):
    M = 3**a
    m = M//3
    # q = B_*pi has integer numerator against the old denominator.
    # B(x)=(3x+1)/2, and the parent law is the reduction of pi.
    q = [prev[((2*y-1)//3)%m] if (2*y-1)%3==0 else 0 for y in range(M)]
    out = [0]*M
    d = 2*m
    factor = (1<<d)-1
    D = den*factor
    # 2 generates the units modulo 3^a. Verify its whole orbit explicitly.
    y=1; cycle=[]; seen=set()
    while y not in seen:
        seen.add(y); cycle.append(y); y=2*y%M
    assert y==1 and len(cycle)==d and all(y%3 for y in cycle)
    # The exact cycle formula follows by unrolling 2p(y)=p(2y)+q(y).
    v=0
    for y in cycle:
        v=2*v+q[y]
    initial=v
    for y in cycle:
        out[y]=v
        v=2*v-q[y]*factor
    assert v==initial and all(n>=0 for n in out) and sum(out)==D
    # Check the complete stationarity equation, not just the construction.
    assert all(2*out[y]==out[(2*y)%M]+factor*q[y] for y in range(M))
    proj=[0]*m
    for y,n in enumerate(out): proj[y%m]+=n
    assert all(x==factor*n for x,n in zip(proj,prev))
    assert all((n>0)==(y%3!=0) for y,n in enumerate(out))
    # Reduce a single common denominator.
    g=D
    for n in out: g=gcd(g,n)
    return [n//g for n in out], D//g

def main(limit):
    p,D=[1],1
    for a in range(1,limit+1):
        p,D=lift(p,D,a); M=3**a
        mx=max(p); maximizers=[i for i,n in enumerate(p) if n==mx]
        assert sum(p)==D
        assert D == (1 << (2*3**(a-1)))-1  # observed through tested levels only
        if a==1: assert Fraction(mx,D)==Fraction(2,3)
        if a==2: assert Fraction(mx,D)==Fraction(22,63)
        print(f'a={a} M={M} exact_stationary=PASS marginal=PASS support=units max_at={maximizers} c_a={float(Fraction((1<<a)*mx,D)):.12f} denominator_bits={D.bit_length()}')
if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 8)
