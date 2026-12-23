#!/usr/bin/env python3
"""Exact endpoint-set DP, based on the lifted canonical representative.
No enumeration of 2^k starts. Seed-cover proof gives k_b<=4b-2.
"""
def step_sets(E,B):
    N=[set() for _ in range(B+1)]
    for b,S in enumerate(E):
        P=3**b
        for t in S:
            u=t+P*(t%2) # even lift
            N[b].add(u//2)
            if b<B:
                v=t+P*(1-t%2) # odd lift
                N[b+1].add((3*v+1)//2)
    return N
def brute(k,B):
    S=[set() for _ in range(B+1)]
    for r in range(1<<k):
        x=r;b=0
        for _ in range(k):
            if x%2:b+=1;x=(3*x+1)//2
            else:x//=2
        if b<=B:S[b].add(x)
    return S
def main(B=11):
    E=[{0}]+[set() for _ in range(B)]
    first={}
    for k in range(1,4*B-1):
        E=step_sets(E,B)
        if k<=10:assert E==brute(k,B)
        for b,S in enumerate(E[1:],1):
            assert len(S)<=2*3**(b-1)
            if b not in first and len(S)==2*3**(b-1):
                first[b]=k
                print("b",b,"first",k,"linear_bound",4*b-2,"size",len(S),flush=True)
                assert k<=4*b-2
        if len(first)==B:break
    assert len(first)==B
    print("DP matches exhaustive enumeration for k<=10.")
    for b in range(2,B+1):
        P=3**(b-1); M=3*P
        S={(3*(t+P*(1-t%2))+1)//2 for t in range(1,P) if t%3}
        assert S=={v for v in range(1,M) if v%9 in (2,8)}
        union=set()
        for j in range(4):
            union|=S
            S={((v+M*(v%2))//2) for v in S}
        assert len(union)==2*P
    print("Seed characterization and four-shift cover checked through b=",B)
if __name__=='__main__':main()
