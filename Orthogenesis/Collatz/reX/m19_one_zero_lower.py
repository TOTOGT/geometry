#!/usr/bin/env python3
"""Exact one-zero folded endpoints using inverse-3 recurrence modulo 2^(n+m)."""
from math import gcd
def c_for(M):
    c=1
    while 3**c<2*M:c+=1
    return c
def onezero(m,n):
    B=n-1; K=1<<(n+m); mask=K-1; p2=1<<n; M=1<<m
    Pmod=pow(3,B,K); Pinv=pow(Pmod,-1,K)
    const=(1-p2*Pinv)&mask; PM=Pmod%M
    x=1; invK=pow(K%3,-1,3)
    for i in range(n):
        Q=(const+x)&mask
        r=(-Q)&(p2-1)
        t=(PM*((Q+r)>>n))%M
        yield i,r,t
        x=(2*x)&mask
        x=(x+K*((-x*invK)%3))//3
def direct(n,r):
    b=0;x=r
    for _ in range(n):
        if x&1:b+=1;x=(3*x+1)//2
        else:x//=2
    return b,x
def scan(m):
    M=1<<m;d=M//4;c=c_for(M);b=c-1;n=d+c
    missing={r for r in range(M) if (r if r%3 else r+M)>=3**b}
    total=len(missing); got=set()
    for i,r,t in onezero(m,n):
        if m<=7:
            bb,v=direct(n,r);assert bb==n-1 and v%M==t
        got.add(t)
    residual=missing-got
    print(m,c,n,total,len(got),len(residual),min(residual) if residual else '-',flush=True)
    return bool(residual)
if __name__=='__main__':
    print('m c k low_missing one_zero_distinct union_missing first_missing',flush=True)
    for m in range(19,20):scan(m)
