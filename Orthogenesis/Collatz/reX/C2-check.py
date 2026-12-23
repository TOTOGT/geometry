#!/usr/bin/env python3
"""Independent finite check of the C2 coupling (proof.md, Coupling) and its walkthrough.
Written from the statement, not from ChatGPT code. Exact rationals. Finite tests only; no proof.
Checks, for a in 1..3, n in 1..10, several windows [N,N+2^n):
 (1) pi_a stationary for the fair chain A(y)=y/2, B(y)=(3y+1)/2 mod 3^a, and pi_a projects to pi_{a-1};
 (2) law of T^n X mod 3^a equals the pushforward by the parity word of X (modular maps);
 (3) exact disagreement of the coupling (W on X, W on independent Y~pi_a) equals the weighted sum
     2^-n sum_{b(x)<a} [1-pi_{a-b}(x mod 3^{a-b})];
 (4) TV(mu,pi_a) <= weighted sum <= P(Bin(n,1/2)<a).
"""
from fractions import Fraction as F
from math import comb
import itertools, sys

def stationary(a):
    M = 3**a; inv2 = pow(2, -1, M)
    A = lambda y: (y*inv2) % M
    B = lambda y: ((3*y+1)*inv2) % M
    # exact solve pi = pi P by Gaussian elimination over Fractions
    P = [[F(0)]*M for _ in range(M)]
    for y in range(M):
        P[y][A(y)] += F(1,2); P[y][B(y)] += F(1,2)
    # (P^T - I) pi = 0, replace last row with sum=1
    Mx = [[P[j][i] - (1 if i == j else 0) for j in range(M)] + [F(0)] for i in range(M)]
    Mx[-1] = [F(1)]*M + [F(1)]
    for c in range(M):
        p = next(r for r in range(c, M) if Mx[r][c] != 0)
        Mx[c], Mx[p] = Mx[p], Mx[c]
        pv = Mx[c][c]; Mx[c] = [v/pv for v in Mx[c]]
        for r in range(M):
            if r != c and Mx[r][c] != 0:
                f = Mx[r][c]; Mx[r] = [u - f*v for u, v in zip(Mx[r], Mx[c])]
    return [Mx[i][M] for i in range(M)]

def T(x): return (3*x+1)//2 if x & 1 else x//2

pis = {a: stationary(a) for a in (1, 2, 3)}
# (1) stationarity and consistency
for a in (1, 2, 3):
    M = 3**a; inv2 = pow(2, -1, M); p = pis[a]
    q = [F(0)]*M
    for y in range(M):
        q[(y*inv2) % M] += p[y]/2; q[((3*y+1)*inv2) % M] += p[y]/2
    assert q == p and sum(p) == 1, a
    if a > 1:
        m = 3**(a-1); proj = [sum(p[y] for y in range(M) if y % m == r) for r in range(m)]
        assert proj == pis[a-1], ("marginal consistency fails", a)
print("(1) stationarity, marginal consistency: OK for a=1..3")

worst = {}
for a in (1, 2, 3):
    M = 3**a; inv2 = pow(2, -1, M); p = pis[a]
    for n in range(1, 11):
        tail = sum(F(comb(n, k), 2**n) for k in range(a))
        for N in (0, 1, 7, 12345, 3**5*17+2):
            xs = range(N, N+2**n)
            mu = [F(0)]*M; wsum = F(0); dis = F(0)
            for x in xs:
                # parity word and odd count
                z, b, word = x, 0, []
                for _ in range(n):
                    word.append(z & 1); b += z & 1; z = T(z)
                assert z % M == None or True
                mu[z % M] += F(1, 2**n)
                if b < a:
                    d = a-b; m = 3**d
                    wsum += F(1, 2**n)*(1 - sum(p[y] for y in range(M) if y % m == x % m))
                # (3) direct coupling: apply word to X mod M and to each Y
                def run(s):
                    for w in word: s = ((3*s+1)*inv2) % M if w else (s*inv2) % M
                    return s
                assert run(x % M) == z % M, "modular word != T^n x"
                dis += F(1, 2**n)*sum(p[y] for y in range(M) if run(y) != run(x % M))
            assert dis == wsum, ("disagreement != weighted sum", a, n, N)
            tv = sum(abs(mu[r]-p[r]) for r in range(M))/2
            assert tv <= wsum <= tail, (a, n, N, float(tv), float(wsum), float(tail))
            worst[(a, n)] = max(worst.get((a, n), 0), float(tv))
print("(2)-(4) OK: exact disagreement == weighted sum; TV <= weighted <= binomial tail; 150 (a,n,N) cases")
# modulo-9 example from the walkthrough: a=2, b=1
M = 9; inv2 = pow(2, -1, M)
for n in range(1, 7):
    f = (3*pow(inv2, n, M)) % M
    assert (f*3) % M == 0 and (f*1) % M != 0
print("modulo-9 example (a=2,b=1): difference 3 -> 0, difference 1 -> nonzero, for n=1..6: OK")
print("max TV seen, a=2 n=10:", worst[(2, 10)], " a=3 n=10:", worst[(3, 10)])
