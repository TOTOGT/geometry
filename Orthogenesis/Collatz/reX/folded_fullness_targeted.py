#!/usr/bin/env python3
"""Targeted folded full-family witness search. No enumeration of 2^k starts.
All positive claims are witnessed by exact parity-word arithmetic.
Incomplete samples are not evidence of impossibility.
"""
from math import comb
from random import Random
from itertools import combinations
import hashlib, sys

def endpoint(k, positions, modulus):
    b=len(positions); P=3**b; D=0
    for j in positions: D=3*D+(1<<j)
    r=(-D*pow(P,-1,1<<k))%(1<<k)
    t=(P*r+D)//(1<<k)
    assert (P*r+D)%(1<<k)==0
    return r,t%modulus

def test_word(k,r,b,t,M):
    x=r; c=0
    for _ in range(k):
        e=x&1; c+=e; x=(3*x+1)//2 if e else x//2
    assert c==b and x%M==t

def necessary(m,k,half):
    d=2 if m==2 else 1<<(m-2); target=(1<<(m-1)) if half else 1<<m
    return all(sum(min(comb(k,b),target,3**b+(3**b+2**b-1)//2**b-1)
                   for b in range(s,k+1,d))>=target for s in range(d))

def search(m,k,budget,seed):
    M=1<<m; d=2 if m==2 else 1<<(m-2); rng=Random(seed)
    witnesses={}; missing=[]
    for s in range(d):
        got={}
        bs=sorted(range(s,k+1,d),key=lambda b: (comb(k,b),b),reverse=True)
        # Exhaust genuinely small strata and sample larger strata; a high b
        # can have broader endpoint support even when its stratum is smaller.
        small=[b for b in bs if comb(k,b)<=budget]
        large=[b for b in bs if comb(k,b)>budget]
        for b in small:
            for pos in combinations(range(k),b):
                r,t=endpoint(k,pos,M); got.setdefault(t,(b,r))
                if len(got)==M: break
            if len(got)==M: break
        if len(got)<M and large:
            for i in range(budget):
                b=large[i%len(large)]
                pos=sorted(rng.sample(range(k),b))
                r,t=endpoint(k,pos,M); got.setdefault(t,(b,r))
                if len(got)==M: break
        for t,(b,r) in got.items():
            test_word(k,r,b,t,M); witnesses[s,t]=(b,r)
        if len(got)<M: missing.append((s,M-len(got)))
    # Each witness directly verifies by iteration; the hash binds the
    # deterministic canonical encoding, not a probabilistic rank claim.
    digest=hashlib.sha256(''.join(f'{s},{t},{b},{r}\n' for (s,t),(b,r) in sorted(witnesses.items())).encode()).hexdigest()
    print(f'm={m} k={k} witnessed={len(witnesses)}/{d*M} missing={missing} sha256={digest}',flush=True)
    return len(witnesses)==d*M

if __name__=='__main__':
    m=int(sys.argv[1]); k=int(sys.argv[2]); budget=int(sys.argv[3]) if len(sys.argv)>3 else 5000
    # The optional starting k is respected, including excluded levels.
    for half in (True,False):
        j=0
        while not necessary(m,j,half): j+=1
        print(f'm={m} necessary lower bound k={j} (half={half})',flush=True)
    stop=int(sys.argv[4]) if len(sys.argv)>4 else k+10
    for j in range(k,stop+1):
        if search(m,j,budget,20261223+j): break
