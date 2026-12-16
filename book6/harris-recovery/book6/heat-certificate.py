"""Enclose the heat radius using rational numbers. No floating-point decisions."""
from fractions import Fraction as Q
from math import factorial, isqrt
import sys
if not __debug__: sys.exit('Run without -O')
D=10**32
def down(q): return Q(q*D//1,D)
def up(q): return -down(-q)
def atan(m,n): return sum(Q((-1)**i,(2*i+1)*m**(2*i+1)) for i in range(n))
# Machin identity, even partial sums below, odd above.
lo=down(16*atan(5,32)-4*atan(239,33))
hi=up(16*atan(5,33)-4*atan(239,32))
def series(t,n):
    assert 0<t<1
    return sum((-t)**i/factorial(i) for i in range(n+1))
def coefficients(j,K):
    l=down((j*lo)**2); u=up((j*hi)**2)
    # b = 10^10 exp(-lambda/50), range reduced before taking the 32nd power.
    if j>K:return l,u,Q(0),Q(0)
    L=down(series(u/1600,35)); U=up(series(l/1600,36))
    assert 0<L<U
    return l,u,down(10**10*L**32),up(10**10*U**32)
def solve(K,p,q):
    C={j:coefficients(j,K) for j in range(1,K+2)}
    a,A,b,B=C[p]; c,F,d,G=C[q]
    # Primal with upper weights, dual with lower weights
    z=(G-F)/(A*G-F*B); w=(A-B)/(A*G-F*B)
    alpha=(d-b)/(a*d-c*b); beta=(a-c)/(a*d-c*b)
    assert min(z,w,alpha,beta)>0
    assert A*z+F*w==B*z+G*w==1
    assert all(alpha*x+beta*y>=1 for x,_,y,_ in C.values())
    # Bound the actual intersection with unrounded weights, including all inactive rows.
    assert b>F and G<a and c>A and c*b>A*G
    al=(b-G)/(F*B-a*d); be=(c-A)/(F*B-a*d)
    assert all(al*x+be*y>1 for j,(x,_,y,_) in C.items() if j not in (p,q))
    if K>=10: assert al*C[11][0]>1
    low=z+w; high=alpha+beta
    assert 0<=high-low<Q(1,10**22)
    scale=10**12
    i=isqrt(low*scale**2//1)
    assert Q(i,scale)**2<low<=high<Q(i+1,scale)**2
    print(K,p,q,'radius between 0.%012d and 0.%012d'%(i,i+1))
    if K==12:
        assert alpha*C[9][0]+beta*C[9][2]*Q(99,100)<1
        assert A*z+F*w*Q(101,100)>1
        print('Two infeasible mutations rejected')
        print('Rounded for display only')
        for t in (z,w,alpha,beta):print('%.13f'%float(t))
        for j in (8,9,10,11,13):
            x,_,y,_=C[j];print(j, float(alpha*x+beta*y),float(beta*y/(alpha*x+beta*y)))
for K in (8,9,10,11,12):solve(K,min(9,K),min(10,K+1))
