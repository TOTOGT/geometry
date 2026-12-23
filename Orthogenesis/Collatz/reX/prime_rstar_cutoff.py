#!/usr/bin/env python3
"""Explicit cutoff for finite-horizon survival equivalence in generalized shortcut."""
from fractions import Fraction
def cutoff(p,q,n):
    best=0
    for j in range(1,n+1):
        for b in range(1,j+1):
            P=p**j;Q=q**b
            if Q<P:
                D=(p-1)*p**(j-b)*(Q-p**b)//(q-p)
                best=max(best,D//(P-Q))
    return best
def replay(p,q,n):
    C=cutoff(p,q,n)
    count=0
    for x in range(C+1,C+1+p**n):
        y=x;b=0;aff=True;actual=True
        for j in range(1,n+1):
            if y%p==0:y//=p
            else:b+=1;y=(q*y+p-1)//p
            aff &= q**b>=p**j
            actual &= y>=x
        assert actual==aff,(p,q,n,C,x)
        count+=actual
    return C,count,p**n
if __name__=='__main__':
    print("p q horizon cutoff survival_count window")
    for p,q in [(2,3),(3,5),(5,7),(7,11),(37,41),(43,47)]:
        for n in range(1,5 if p<10 else 3):
            print(p,q,n,*replay(p,q,n))
    print("p q cutoffs at n=10,50,100,250,500 (bit lengths, not floating point)")
    for p,q in [(2,3),(3,5),(5,7),(7,11),(37,41),(43,47)]:
        print(p,q,*(cutoff(p,q,n).bit_length() for n in [10,50,100,250,500]))
