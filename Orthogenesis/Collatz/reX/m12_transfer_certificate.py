#!/usr/bin/env python3
"""m=12 witness shortcut: all-odd block transfer + targeted sparse-zero samples."""
from random import Random
from hashlib import sha256
from math import comb
from itertools import combinations
M=4096; m=12;k=1034;d=1024
def low_dp(B,K):
    # Direct endpoint recurrence for all classes up to B.
    E=[{0}]+[set() for _ in range(B)]
    for _ in range(K):
        N=[set() for _ in E]
        for b,S in enumerate(E):
            P=3**b
            for t in S:
                N[b].add((t+P*(t%2))//2)
                if b<B:N[b+1].add((3*(t+P*(1-t%2))+1)//2)
        E=N
    for b,S in enumerate(E):
        assert S==({0} if b==0 else {x for x in range(1,3**b) if x%3})
    return E
def witness_search(b,need,budget=200000):
    z=k-b; P=3**b; mask=(1<<k)-1; inv=pow(P,-1,1<<k)
    p3=[3**j for j in range(b+1)]; p2=[1<<i for i in range(k+1)]
    rng=Random(20261223+b); got={}; initial=len(need)
    def take(zs):
        D=0;start=0
        for j in (*zs,k):
            L=j-start
            D=p3[L]*D+p2[start]*(p3[L]-p2[L])
            start=j+1
        r=(-D*inv)&mask
        t=((P*r+D)>>k)%M
        if t in need:
            # independent direct replay
            x=r;c=0
            for _ in range(k):
                if x&1:c+=1;x=(3*x+1)//2
                else:x//=2
            assert c==b and x%M==t and 0<=r<1<<k
            need.remove(t);got[t]=r
    if comb(k,z)<=budget:
        itr=combinations(range(k),z)
    else:
        itr=(sorted(rng.sample(range(k),z)) for _ in range(budget))
    for i,zs in enumerate(itr,1):
        take(zs)
        if not need:break
    digest=sha256(''.join(f'{t},{r}\n' for t,r in sorted(got.items())).encode()).hexdigest()
    print(f'b={b} zeros={z} targeted={initial} found={len(got)} remaining={len(need)} attempts={i} sha256={digest}',flush=True)
    return not need
def main():
    E=low_dp(9,22)
    # t+1 mod 3^9 is all residues other than residue 1 mod 3.
    # For each L, multiplication by 2^-L and 3^L (mod M) preserves the asserted coverage.
    P=3**9
    assert P>=2*M
    print('base E[22,9]=V9 verified; all-odd transfer covers b=9..1021',flush=True)
    ok=True
    for s in list(range(9))+[1022,1023]:
        need=set(range(M))
        if s<9:
            need-={t%M for t in E[s]}
            b=s+d
        else:b=s
        ok=witness_search(b,need) and ok
    print('all 1024 slope classes covered:',ok,flush=True)
if __name__=='__main__':main()

def lower():
    # At k=1033 class 8 has only b=8 and b=1032.
    n=1033; b=1032; P=3**b; inv=pow(P,-1,1<<n); mask=(1<<n)-1
    low={t%M for t in range(1,3**8) if t%3}
    lifted=set()
    for j in range(n):
        D=(3**j-2**j)*3**(b-j)+(1<<(j+1))*(3**(b-j)-2**(b-j))
        r=(-D*inv)&mask
        t=((P*r+D)>>n)%M
        x=r;c=0
        for _ in range(n):
            if x&1:c+=1;x=(3*x+1)//2
            else:x//=2
        assert c==b and x%M==t
        lifted.add(t)
    missing=sorted(set(range(M))-low-lifted)
    assert missing
    print(f'k=1033 class8 low={len(low)} one_zero={len(lifted)} missing={len(missing)} first_missing={missing[:16]}',flush=True)
if __name__=='__main__':lower()
