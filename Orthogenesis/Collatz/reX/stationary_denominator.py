#!/usr/bin/env python3
"""Exact integer numerator lift with canonical denominator upper bound.
Run: python3 stationary_denominator.py [max_level] (default 9).
"""
from math import gcd
import sys

def lift(prev, a):
    M=3**a; m=M//3; d=2*m
    Dprev=1 if a==1 else (1<<(d//3))-1
    D=(1<<d)-1
    assert D%Dprev==0
    C=D//Dprev
    assert sum(prev)==Dprev
    def q(y):
        return prev[((2*y-1)//3)%m] if (2*y-1)%3==0 else 0
    cycle=[]; y=1
    for _ in range(d):
        cycle.append(y); y=2*y%M
    assert y==1 and len(set(cycle))==d and all(y%3 for y in cycle)
    S=0
    for y in cycle: S=2*S+q(y)
    assert S%Dprev==0, (a,"denominator upper bound failed")
    N0=S//Dprev; N=N0; out=[0]*M
    for y in cycle:
        out[y]=N
        N=2*N-C*q(y)
    assert N==N0 and min(out)>=0 and sum(out)==D
    assert all(2*out[y]==out[(2*y)%M]+C*q(y) for y in range(M))
    proj=[0]*m
    for y,n in enumerate(out): proj[y%m]+=n
    assert all(x==C*n for x,n in zip(proj,prev))
    # For a parent with exact denominator, any common divisor of D
    # and all numerators divides C, by projection. The doubling
    # recurrence mod C shows that the entire cancellation factor is
    # exactly gcd(C,N0).
    gp=Dprev
    for n in prev: gp=gcd(gp,n)
    g=D
    for n in out: g=gcd(g,n)
    if gp==1: assert g==gcd(C,N0)
    assert all((n>0)==(y%3!=0) for y,n in enumerate(out))
    return out,g,C,N0,D

def main(limit):
    prev=[1]
    for a in range(1,limit+1):
        prev,g,C,N0,D=lift(prev,a); M=3**a
        mx=max(prev); maximizers=[i for i,n in enumerate(prev) if n==mx]
        print(f'a={a} M={M} stationary=PASS marginal=PASS denom_divides=PASS cancellation={g} gcd_C_N1={gcd(C,N0)} max_at={maximizers} N1_mod3={N0%3} reduced_denominator_bits={(D//g).bit_length()}',flush=True)
if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 9)
