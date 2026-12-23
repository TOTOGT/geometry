#!/usr/bin/env python3
"""Exact finite-prefix coefficient survival counts for generalized prime shortcuts."""
from fractions import Fraction
def coeff_survival(p,q,n):
    # state b: weighted number of p-ary words with b expanding symbols
    counts={0:1}; pp=1
    qp=[q**b for b in range(n+1)]
    for j in range(1,n+1):
        pp*=p; nxt={}
        for b,c in counts.items():
            if qp[b]>=pp: nxt[b]=nxt.get(b,0)+c
            if qp[b+1]>=pp: nxt[b+1]=nxt.get(b+1,0)+(p-1)*c
        counts=nxt
    return Fraction(sum(counts.values()),p**n)
def step(x,p,q):
    return x//p if x%p==0 else (q*x+p-1)//p
def replay(p,q,n):
    count=0
    for x in range(p**n):
        y=x;b=0;good=True
        for j in range(1,n+1):
            b+=y%p!=0;y=step(y,p,q)
            if q**b<p**j:good=False
        if good:
            count+=1
            assert y>=x
    assert Fraction(count,p**n)==coeff_survival(p,q,n)
if __name__=='__main__':
    for p,q in [(2,3),(3,5),(5,7),(7,11),(37,41),(43,47)]:
        replay(p,q,3)
        print(p,q, ' '.join(f'{float(coeff_survival(p,q,n)):.9g}' for n in [10,50,100,250,500]))
    print("Columns: p q survival at n=10,50,100,250,500; brute replay n=3 passed.")
