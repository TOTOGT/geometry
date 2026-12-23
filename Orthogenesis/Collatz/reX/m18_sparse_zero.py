#!/usr/bin/env python3
"""Compact m=18 full-key upper certificate using x+1 zero-offset recurrence."""
from random import Random
from hashlib import sha256
from math import comb
from itertools import combinations
m=18;M=1<<m;d=M//4;k=65549;c=12;a=29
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
        x=(pow(3,L)*((x+1)>>L)-1)&((1<<(k-j+m))-1);b+=L
        if j<k:assert x%2==0;x//=2
        start=j+1
    assert b==B and x%M==tar and 0<=r<1<<k
# Independently bound the same exact sum at two guard widths.
g1=48;g2=64
def build_high(A,mask,maxz,g):
    shift=k-g
    return [[((3**h*x)&mask)>>shift for x in A] for h in range(maxz)]
def bounds(lo,z,g):
    G=1<<g
    return (lo+G-1)>>g,(lo+z+1+G-1)>>g
def search(B,need,A,K,p3,budget=12000000):
    z=k-B;mask=K-1;N=1<<k;P=pow(3,B,K);inv=pow(P,-1,K);const=(1-N*inv)&mask;PM=P%M
    C1=const>>(k-g1);C2=const>>(k-g2);H1=high1[:z];H2=high2[:z]
    rng=Random(20261223+B);found={};initial=len(need);fallback=0;direct_checks=0
    def exact(zs):
        Q=(const+sum(p3[h]*A[j] for h,j in enumerate(zs)))&mask
        r=(-Q)&(N-1);return r,(PM*((Q+r)>>k))%M
    if comb(k,z)<=budget:itr=combinations(range(k),z)
    else:itr=(sorted(rng.sample(range(k),z)) for _ in range(budget))
    for i,zs in enumerate(itr,1):
        qlo,qhi=bounds(C1+sum(row[j] for row,j in zip(H1,zs)),z,g1)
        if qlo!=qhi:
            fallback+=1;_,t=exact(zs)
        else:t=(PM*qlo)%M
        if t in need:
            rlo,rhi=bounds(C2+sum(row[j] for row,j in zip(H2,zs)),z,g2)
            if rlo!=rhi:
                fallback+=1;_,tt=exact(zs);assert tt==t
            else:assert (PM*rlo)%M==t
            if len(found)<64 or len(found)%2048==0:
                r,tt=exact(zs);assert tt==t
                verify(r,zs,B,t,p3);direct_checks+=1
            need.remove(t);found[t]=tuple(zs)
            if not need:break
    digest=sha256()
    for t,zs in sorted(found.items()):
        digest.update((str(t)+":"+",".join(map(str,zs))+"\n").encode())
    print(f'b={B} zeros={z} targeted={initial} found={len(found)} remaining={len(need)} attempts={i} fallback={fallback} direct_subset={direct_checks} sha256={digest.hexdigest()}',flush=True)
    return not need
from multiprocessing import get_context
def worker(s):
    need=set(range(M))
    if s<c:need-={t%M for t in E[s]}
    return search(s+d if s<c else s,need,A,K,p3)
if __name__=='__main__':
    E=base_dp();A,K=table()
    end=k-a+c; exceptions=list(range(c))+list(range(end+1,d))
    maxz=max(k-(s+d if s<c else s) for s in exceptions)
    p3=[3**i for i in range(maxz+1)]
    high1=build_high(A,K-1,maxz,g1);high2=build_high(A,K-1,maxz,g2)
    assert 3**c>=2*M
    print(f'base E[{a},{c}]=V{c}; transfer covers b={c}..{end} ({end-c+1} slope classes); exceptions={exceptions}',flush=True)
    with get_context('fork').Pool(8) as pool:
        flags=pool.map(worker,exceptions,chunksize=1)
    print(f'all {d} slope classes covered:',all(flags),flush=True)
