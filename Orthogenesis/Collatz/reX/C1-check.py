"""Exact finite tests of the modular graph-row certificate."""
from fractions import Fraction
from math import gcd

def trajectory(x, k):
    b = 0
    w = 0
    for i in range(k):
        c = x % 2
        b += c
        w += c << i
        x = ((1 + 2*c)*x + c)//2
    return b, x, w

def pairing(p, q, M):
    s, t = p
    u, v = q
    g = gcd(s-u, M)
    return g*((v-t) % g == 0)-g*((v-t+M//2) % g == 0)

def pairing_direct(p, q, M):
    s,t=p
    u,v=q
    return sum(((t+s*h-v-u*h)%M == 0) -
               ((t+s*h-v-u*h-M//2)%M == 0) for h in range(M))

def rank(rows):
    basis = {}
    for row in rows:
        row = {j: Fraction(v) for j,v in row.items()}
        while row:
            i = min(row)
            if i not in basis:
                basis[i] = {j:v/row[i] for j,v in row.items()}
                break
            a = row[i]
            for j,v in basis[i].items():
                row[j] = row.get(j, 0)-a*v
                if not row[j]:
                    del row[j]
    return len(basis)

def graph_row(p, M, signed=False):
    s,t=p
    row={}
    for h in range(M):
        y=(t+s*h)%M
        row[(h,y)] = 1
        if signed:
            row[(h,(y+M//2)%M)] = -1
    return row

checks=0
for k in range(8):
    P=[trajectory(r,k)[:2] for r in range(2**k)]
    assert all(0<=t<3**b for b,t in P)
    for m in range(1,7):
        M=2**m
        H=M//2
        # Direct verification against the actual itinerary cut columns.
        suffix_rep={trajectory(y,m)[2]:y for y in range(M)}
        assert len(suffix_rep)==M
        for r,(b,t) in enumerate(P):
            w=trajectory(r,k)[2]
            for h in range(M):
                bb, tt, ww=trajectory(r+2**k*h,k)
                assert (bb,tt,ww)==(b,t+3**b*h,w)
                assert suffix_rep[trajectory(tt,m)[2]]==(t+3**b*h)%M
        rows=list(dict.fromkeys((3**b%M,t%M) for b,t in P))
        folded={}
        for p in rows:
            folded[(p[0],p[1]%H)]=p
        reps=list(folded.values())
        for p in reps:
            for q in reps:
                a=pairing(p,q,M)
                assert a == pairing_direct(p,q,M) == (M if p==q else 0)
                checks+=1
        if m<=4:
            assert rank(graph_row(p,M,True) for p in rows)==len(reps)
            assert rank(graph_row(p,M) for p in rows)>=len(reps)
print("short suffix: 48 (k,m) cases; direct mixed entries checked:",checks)

for k in range(11):
    M=1<<(3**k-1).bit_length()
    P=set(trajectory(r,k)[:2] for r in range(2**k))
    assert all(0<=t<3**b for b,t in P)
    if k==0:
        assert len(P)==1
        print(k,0,len(P),1)
        continue
    H=M//2
    rows=[(3**b%M,t%M) for b,t in P]
    assert len({(s,t%H) for s,t in rows})==len(P)
    for p in rows:
        for q in rows:
            assert pairing(p,q,M)==(M if p==q else 0)
    assert len(P)*2**k>=3**k
    print(k,M.bit_length()-1,len(P),M)
print("long suffix: k=0..10; columns k,m,distinct pairs,certificate diagonal")

# The short-suffix lower bound need not be an equality for the unprojected matrix.
k,m=2,1
M=2**m
rows=set((3**b%M,t%M) for b,t,_ in (trajectory(r,k) for r in range(2**k)))
folded=len(set((s,t%(M//2)) for s,t in rows))
full=rank(graph_row(p,M) for p in rows)
assert (full,folded)==(2,1)
print("strict short-suffix example k,m,full rank,folded count:",k,m,full,folded)
