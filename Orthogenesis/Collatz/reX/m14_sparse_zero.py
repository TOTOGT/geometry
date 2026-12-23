#!/usr/bin/env python3
"""Compact m=14 full-key upper certificate using x+1 zero-offset recurrence."""
from random import Random
from hashlib import sha256
from math import comb
from itertools import combinations
m=14;M=1<<m;d=M//4;k=4107;c=10;a=25
def base_dp():
    E=[{0}]+[set() for _ in range(c)]
    for _ in range(a):
        N=[set() for _ in E]
        for b,S in enumerate(E):
            P=3**b
            for t in S:
                N[b].add((t+P*(t%2))//2)
                if b<c:N[b+1].add((3*(t+P*(1-t%2))+1)//2)
        E=N
    for b,S in enumerate(E):
        assert S==({0} if b==0 else {t for t in range(1,3**b) if t%3})
    return E
def table():
    K=1<<(k+m);mask=K-1;x=1;iv=pow(K%3,-1,3); A=[]
    for j in range(k):
        A.append(x)
        x=(2*x)&mask
        x=(x+K*((-x*iv)%3))//3
    return A,K
def verify(r,zs,B,tar,p3):
    # independent batched direct iteration: an odd run of L is legal iff
    # 2^L divides x+1, then x <- 3^L*((x+1)/2^L)-1.
    x=r;start=0;b=0
    for j in (*zs,k):
        L=j-start
        assert (x+1)%(1<<L)==0
        x=p3[L]*((x+1)>>L)-1;b+=L
        if j<k:assert x%2==0;x//=2
        start=j+1
    assert b==B and x%M==tar and 0<=r<1<<k
def search(B,need,A,K,p3,budget=350000):
    z=k-B;mask=K-1;N=1<<k; P=pow(3,B,K); inv=pow(P,-1,K);const=(1-N*inv)&mask; PM=P%M
    rng=Random(20261223+B);found={}
    initial=len(need)
    if comb(k,z)<=budget:itr=combinations(range(k),z)
    else:itr=(sorted(rng.sample(range(k),z)) for _ in range(budget))
    for i,zs in enumerate(itr,1):
        Q=(const+sum(p3[h]*A[j] for h,j in enumerate(zs)))&mask
        r=(-Q)&(N-1);t=(PM*((Q+r)>>k))%M
        if t in need:
            verify(r,zs,B,t,p3)
            need.remove(t);found[t]=r
            if not need:break
    h=sha256(''.join(f'{t},{r}\n' for t,r in sorted(found.items())).encode()).hexdigest()
    print(f'b={B} zeros={z} targeted={initial} found={len(found)} remaining={len(need)} attempts={i} sha256={h}',flush=True)
    return not need
if __name__=='__main__':
    E=base_dp();A,K=table();p3=[1]
    for i in range(k):p3.append(p3[-1]*3)
    assert 3**c>=2*M
    print('base E[25,10]=V10; transfer covers b=10..4092 (4083 slope classes)',flush=True)
    ok=True
    for s in list(range(c))+list(range(4093,4096)):
        need=set(range(M))
        if s<c:need-={t%M for t in E[s]}
        ok=search(s+d if s<c else s,need,A,K,p3) and ok
    print('all 4096 slope classes covered:',ok,flush=True)
