#!/usr/bin/env python3
from math import log
def count(m):
    M=1<<m
    c=0;P=1
    while P<2*M: P*=3;c+=1
    P//=3
    L=M-2*(P//3) if P<=M else (M-1)//3+M//3-P//3+1
    return M,c,P,L
for m in range(4,17):
    M,c,P,L=count(m)
    assert L==sum((r if r%3 else r+M)>=P for r in range(M))
# Increment P across levels, avoiding floating-point estimates of c.
P=1;c=0;hits=0
for m in range(4,10001):
    M=1<<m
    while P<2*M: P*=3;c+=1
    q=P//3
    assert q<2*M<=P
    L=M-2*(q//3) if q<=M else (M-1)//3+M//3-q//3+1
    hits+=L>M//4+c
print(hits,9997,hits/9997,log(15/8,3))
