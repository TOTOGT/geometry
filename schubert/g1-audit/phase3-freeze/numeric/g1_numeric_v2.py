# G1 numeric audit v2. Sampled-rank evidence, NOT a certified Hilbert-function computation.
# Independent of the Lean corpus. Usage: python3 -I g1_numeric_v2.py <p> <seed> <mmax> <jmax_for_m> ...  (see __main__)
import itertools, random, sys, json, time
import numpy as np
from math import comb
from fractions import Fraction
def is_prime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1
    return True
class F:
    def __init__(s,p): s.p=p
    def inv(s,a): return pow(a%s.p,s.p-2,s.p)
def det_mod(M,p):
    n=len(M); M=[r[:] for r in M]; d=1
    for c in range(n):
        piv=None
        for r in range(c,n):
            if M[r][c]%p: piv=r;break
        if piv is None: return 0
        if piv!=c: M[c],M[piv]=M[piv],M[c]; d=-d
        d=d*M[c][c]%p; iv=pow(M[c][c],p-2,p)
        for r in range(c+1,n):
            f=M[r][c]*iv%p
            if f:
                for k in range(c,n): M[r][k]=(M[r][k]-f*M[c][k])%p
    return d%p
def rank_np(A,p):
    A=A.copy()%p; nr,nc=A.shape; rk=0
    for c in range(nc):
        if rk==nr: break
        col=A[rk:,c]; nz=np.nonzero(col)[0]
        if nz.size==0: continue
        piv=rk+nz[0]
        if piv!=rk: A[[rk,piv]]=A[[piv,rk]]
        iv=pow(int(A[rk,c]),p-2,p); A[rk]=(A[rk]*iv)%p
        below=np.nonzero(A[rk+1:,c])[0]+rk+1
        if below.size: A[below]=(A[below]-(A[below,c][:,None]*A[rk][None,:])%p)%p
        rk+=1
    return rk
def mm(A,B,p):
    n=len(A); return [[sum(A[i][k]*B[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
def Jform(m):
    n=2*m; J=[[0]*n for _ in range(n)]
    for i in range(m): J[i][n-1-i]=1; J[n-1-i][i]=-1
    return J
def borel_basis(m,p):
    n=2*m; J=Jform(m); idx=[(i,j) for i in range(n) for j in range(i+1,n)]; S=set(idx); eqs=[]
    for a in range(n):
        for b in range(n):
            row={}
            for k in range(n):
                if J[k][b]!=0 and (k,a) in S: row[(k,a)]=row.get((k,a),0)+J[k][b]
                if J[a][k]!=0 and (k,b) in S: row[(k,b)]=row.get((k,b),0)+J[a][k]
            if row: eqs.append(row)
    M=[[Fraction(r.get(c,0)) for c in idx] for r in eqs]; piv=[]; r0=0
    for c in range(len(idx)):
        pr=next((r for r in range(r0,len(M)) if M[r][c]!=0),None)
        if pr is None: continue
        M[r0],M[pr]=M[pr],M[r0]; M[r0]=[x/M[r0][c] for x in M[r0]]
        for r in range(len(M)):
            if r!=r0 and M[r][c]!=0:
                f=M[r][c]; M[r]=[x-f*y for x,y in zip(M[r],M[r0])]
        piv.append(c); r0+=1
    free=[c for c in range(len(idx)) if c not in piv]; basis=[]
    for fc in free:
        v=[Fraction(0)]*len(idx); v[fc]=Fraction(1)
        for i,pc in enumerate(piv): v[pc]=-M[i][fc]
        X=[[0]*n for _ in range(n)]
        for (i,j),val in zip(idx,v): X[i][j]=(val.numerator*pow(val.denominator%p,p-2,p))%p
        basis.append(X)
    return basis   # dim = m^2 = number of positive roots of C_m
def expm_nil(X,n,p):
    res=[[int(i==j) for j in range(n)] for i in range(n)]; term=[r[:] for r in res]
    for k in range(1,n+1):
        term=mm(term,X,p); f=pow(k,p-2,p); term=[[x*f%p for x in r] for r in term]
        res=[[(a+b)%p for a,b in zip(r1,r2)] for r1,r2 in zip(res,term)]
    return res
# ---- Demazure side (separate code path; shares only the coset label mu with the geometry) ----
def pair_c(mu,i,m): return mu[i]-mu[i+1] if i<m-1 else mu[m-1]
def refl(mu,i,m):
    mu=list(mu)
    if i<m-1: mu[i],mu[i+1]=mu[i+1],mu[i]
    else: mu[m-1]=-mu[m-1]
    return tuple(mu)
def alpha(i,m):
    a=[0]*m
    if i<m-1: a[i]=1;a[i+1]=-1
    else: a[m-1]=2
    return tuple(a)
def Dop(i,f,m):
    out={}; al=alpha(i,m)
    for mu,cf in f.items():
        c=pair_c(mu,i,m)
        if c>=0:
            for k in range(c+1):
                nu=tuple(x-k*y for x,y in zip(mu,al)); out[nu]=out.get(nu,0)+cf
        elif c<=-2:
            for k in range(1,-c):
                nu=tuple(x+k*y for x,y in zip(mu,al)); out[nu]=out.get(nu,0)-cf
    return {k:v for k,v in out.items() if v}
def aug_D(word,j,m):
    f={tuple([j]*m):1}
    for i in reversed(word): f=Dop(i,f,m)
    return sum(f.values())
def cosets(m):
    om=tuple([1]*m); words={om:[]}; fr=[om]
    while fr:
        nf=[]
        for mu in fr:
            for i in range(m):
                nu=refl(mu,i,m)
                if nu not in words: words[nu]=[i]+words[mu]; nf.append(nu)
        fr=nf
    return words
# ---- geometry side ----
def pluckers(g,S,m,N,p): return [det_mod([[g[r][S[c]] for c in range(m)] for r in rr],p) for rr in N]
def orbit_dim(X_basis,S,m,N,p):
    # dim of B-orbit of the T-fixed point at the affine-cone level minus 1: rank of {x0, X.x0} - 1, via derivation action on wedge^m
    n=2*m
    def pl_of(cols): return [det_mod([[cols[c][r] for c in range(m)] for r in rr],p) for rr in N]
    base=[[1 if r==S[c] else 0 for r in range(n)] for c in range(m)]
    vecs=[pl_of(base)]
    for X in X_basis:
        v=[0]*len(N)
        for s in range(m):
            cols=[col[:] for col in base]; cols[s]=[X[r][S[s]]%p for r in range(n)]
            pv=pl_of(cols); v=[(a+b)%p for a,b in zip(v,pv)]
        vecs.append(v)
    return rank_np(np.array(vecs,dtype=np.int64),p)-1
def run(m,jmax,p,seed):
    rng=random.Random(seed); n=2*m; words=cosets(m); B=borel_basis(m,p); J=Jform(m)
    N=list(itertools.combinations(range(n),m)); out=[]
    for mu,word in sorted(words.items(),key=lambda kv:(len(kv[1]),kv[0])):
        S=[i if mu[i]==1 else n-1-i for i in range(m)]
        dimgeo=orbit_dim(B,S,m,N,p)
        for j in range(1,jmax+1):
            exp=aug_D(word,j,m); nmon=comb(len(N)+j-1,j); npts=min(exp+60,nmon+60)
            mons=np.array(list(itertools.combinations_with_replacement(range(len(N)),j)),dtype=np.int64)
            rows=np.zeros((npts,len(mons)),dtype=np.int64); symp_ok=True
            for r in range(npts):
                X=[[0]*n for _ in range(n)]
                for b in B:
                    t=rng.randrange(p)
                    for a in range(n):
                        for c in range(n):
                            if b[a][c]: X[a][c]=(X[a][c]+t*b[a][c])%p
                g=expm_nil(X,n,p)
                if r<3:   # check g in Sp(J): g^T J g = J
                    gT=[[g[c][a] for c in range(n)] for a in range(n)]
                    if mm(mm(gT,[[x%p for x in rr] for rr in J],p),g,p)!=[[x%p for x in rr] for rr in J]: symp_ok=False
                pl=np.array(pluckers(g,S,m,N,p),dtype=np.int64)
                v=np.ones(len(mons),dtype=np.int64)
                for k in range(j): v=(v*pl[mons[:,k]])%p
                rows[r]=v
            rk=rank_np(rows,p)
            out.append(dict(m=m,mu=list(mu),length_demazure=len(word),dim_geometric=dimgeo,j=j,rank=rk,aug_demazure=exp,npts=npts,
                            match=(rk==exp),rank_saturated=(rk==npts),in_Sp=symp_ok,dim_matches_length=(dimgeo==len(word)),p=p,seed=seed))
    return out
if __name__=="__main__":
    p=int(sys.argv[1]); seed=int(sys.argv[2]); plan=[tuple(map(int,a.split(":"))) for a in sys.argv[3:]]  # m:jmax
    assert is_prime(p)
    t0=time.time(); allr=[]
    for m,jm in plan:
        if p<=2*m: print("skip m",m,"p too small"); continue
        allr+=run(m,jm,p,seed)
    json.dump(allr,open(f"g1v2_p{p}_s{seed}.json","w"))
    print(f"p={p} seed={seed} cases={len(allr)} all_match={all(r['match'] for r in allr)} any_saturated={any(r['rank_saturated'] for r in allr)} all_in_Sp={all(r['in_Sp'] for r in allr)} dim_ok={all(r['dim_matches_length'] for r in allr)} {time.time()-t0:.0f}s",flush=True)
