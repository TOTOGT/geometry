#!/usr/bin/env python3
"""m19 exact two-width interval table generator and sample verifier."""
import struct,subprocess,sys
from pathlib import Path
m=19;M=1<<m;d=M//4;k=131086;c=13;a=31;g=64
end=k-a+c;slopes=list(range(c))+list(range(end+1,d));K=1<<(k+m);mask=K-1;N=1<<k
def base_dp():
    E=[{0}]+[set() for _ in range(c)]
    for _ in range(a):
        nxt=[set() for _ in E]
        for b,S in enumerate(E):
            P=3**b
            for t in S:
                nxt[b].add((t+P*(t%2))//2)
                if b<c:nxt[b+1].add((3*(t+P*(1-t%2))+1)//2)
        E=nxt
    for b,S in enumerate(E):
        assert S==({0} if b==0 else {v for v in range(1,3**b) if v%3})
def terms():
    X=1;iv=pow(K%3,-1,3)
    for j in range(k):
        yield X
        X=(2*X)&mask;X=(X+K*((-X*iv)%3))//3
def pack128(n):return struct.pack('<QQ',n&((1<<64)-1),n>>64)
def generate():
    base_dp();assert 3**c>=2*M
    with open('m19_table.bin','wb') as f:
        f.write(struct.pack('<IIIIII',m,k,c,a,end,len(slopes)))
        for s in slopes:
            B=s+d if s<c else s;P=pow(3,B,K);C=(1-N*pow(P,-1,K))&mask
            f.write(struct.pack('<III',s,B,P%M));f.write(pack128(C>>(k-g)))
        for X in terms():f.write(pack128(X>>(k-g)))
    print(f'base E[{a},{c}]=V{c}; transfer covers b={c}..{end} ({end-c+1} classes); {len(slopes)} exceptions',flush=True)
def verify_samples():
    samples=[]
    for s in slopes:
        for l in Path(f'm19_sample_{s}.txt').read_text().splitlines():
            row=list(map(int,l.split()));samples.append((s,row[0],row[1:]))
    need={j for _,_,zs in samples for j in zs}
    A={j:X for j,X in enumerate(terms()) if j in need}
    consts={}
    for s in slopes:
        B=s+d if s<c else s; P=pow(3,B,K)
        consts[s]=((1-N*pow(P,-1,K))&mask,P%M,B)
    for s,t,zs in samples:
        C,PM,B=consts[s];Q=(C+sum(3**h*A[j] for h,j in enumerate(zs)))&mask
        r=(-Q)&(N-1);assert (PM*((Q+r)>>k))%M==t
        x=r;start=0;b=0
        for j in (*zs,k):
            L=j-start;assert (x+1)%(1<<L)==0
            x=(pow(3,L)*((x+1)>>L)-1)&((1<<(k-j+m))-1);b+=L
            if j<k:assert x%2==0;x//=2
            start=j+1
        assert b==B and x%M==t
    print(f'exact full precision and direct modular subset checks: {len(samples)} PASS',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='generate':generate()
    elif sys.argv[1]=='verify':verify_samples()
