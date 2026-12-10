# Independent numerical test of G1 for small m. Not a proof. Does not import or read the Lean corpus.
# Geometric side: Hilbert function of Schubert variety X_w in LG(m,2m) in the Plucker embedding,
#   = dim of degree-j part of the homogeneous coordinate ring, computed as the rank of degree-j monomials
#   evaluated at random points of the B-orbit (mod a large prime p; char p >> j).
# Algebraic side: aug(D_w e^{j omega}) with Demazure operators of type C_m, computed here from scratch.
import itertools, random, sys, json
from math import comb
p=2147483629  # prime < 2^31
def inv(a): return pow(a,p-2,p)
def det_mod(M):
    n=len(M); M=[r[:] for r in M]; d=1
    for c in range(n):
        piv=None
        for r in range(c,n):
            if M[r][c]%p: piv=r;break
        if piv is None: return 0
        if piv!=c: M[c],M[piv]=M[piv],M[c]; d=-d
        d=d*M[c][c]%p; iv=inv(M[c][c])
        for r in range(c+1,n):
            f=M[r][c]*iv%p
            if f:
                for k in range(c,n): M[r][k]=(M[r][k]-f*M[c][k])%p
    return d%p
def rank_mod(rows):
    rows=[r[:] for r in rows]; rk=0; ncol=len(rows[0]); 
    for c in range(ncol):
        piv=None
        for r in range(rk,len(rows)):
            if rows[r][c]%p: piv=r;break
        if piv is None: continue
        rows[rk],rows[piv]=rows[piv],rows[rk]; iv=inv(rows[rk][c])
        rows[rk]=[x*iv%p for x in rows[rk]]
        for r in range(len(rows)):
            if r!=rk and rows[r][c]%p:
                f=rows[r][c]; rows[r]=[(x-f*y)%p for x,y in zip(rows[r],rows[rk])]
        rk+=1
        if rk==len(rows): break
    return rk
def matmul(A,B):
    n=len(A); return [[sum(A[i][k]*B[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
def sp_borel_basis(m):
    n=2*m
    # form J: <f_i,f_{n-1-i}> = +1 for i<m, -1 for i>=m (0-indexed); X in sp iff X^T J + J X = 0
    J=[[0]*n for _ in range(n)]
    for i in range(m): J[i][n-1-i]=1; J[n-1-i][i]=-1
    # unknowns: upper triangular strictly (i<j) entries
    idx=[(i,j) for i in range(n) for j in range(i+1,n)]
    # linear conditions via sympy-free elimination over Q using fractions
    from fractions import Fraction
    eqs=[]
    for a in range(n):
        for b in range(n):
            row={}
            # (X^T J + J X)[a][b] = sum_k X[k][a] J[k][b] + sum_k J[a][k] X[k][b]
            for k in range(n):
                if J[k][b]!=0 and (k,a) in set_idx(idx): row[(k,a)]=row.get((k,a),0)+J[k][b]
                if J[a][k]!=0 and (k,b) in set_idx(idx): row[(k,b)]=row.get((k,b),0)+J[a][k]
            if row: eqs.append(row)
    # nullspace
    cols=idx; M=[[Fraction(r.get(c,0)) for c in cols] for r in eqs]
    # row reduce
    piv=[]; r0=0
    for c in range(len(cols)):
        pr=None
        for r in range(r0,len(M)):
            if M[r][c]!=0: pr=r;break
        if pr is None: continue
        M[r0],M[pr]=M[pr],M[r0]; M[r0]=[x/M[r0][c] for x in M[r0]]
        for r in range(len(M)):
            if r!=r0 and M[r][c]!=0:
                f=M[r][c]; M[r]=[x-f*y for x,y in zip(M[r],M[r0])]
        piv.append(c); r0+=1
    free=[c for c in range(len(cols)) if c not in piv]
    basis=[]
    for fcol in free:
        v=[Fraction(0)]*len(cols); v[fcol]=Fraction(1)
        for i,pc in enumerate(piv): v[pc]=-M[i][fcol]
        X=[[0]*n for _ in range(n)]
        for (i,j),val in zip(cols,v):
            X[i][j]=(val.numerator*inv(val.denominator%p))%p
        basis.append(X)
    return basis
_si={}
def set_idx(idx):
    k=id(idx)
    if k not in _si: _si[k]=set(idx)
    return _si[k]
def expm_nil(X,n):
    # exp of nilpotent matrix mod p
    res=[[int(i==j) for j in range(n)] for i in range(n)]; term=[r[:] for r in res]
    for k in range(1,n+1):
        term=matmul(term,X); f=inv(k)
        term=[[x*f%p for x in r] for r in term]
        res=[[(a+b)%p for a,b in zip(r1,r2)] for r1,r2 in zip(res,term)]
    return res
# --- Demazure side (type C_m, eps coordinates; alpha_i=e_i-e_{i+1} (i<m-1), alpha_{m-1}=2 e_{m-1}) ---
def pair_c(mu,i,m):
    return mu[i]-mu[i+1] if i<m-1 else mu[m-1]   # <mu,alpha_i^vee>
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
    out={}
    al=alpha(i,m)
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
    for i in reversed(word): f=Dop(i,f,m)   # D_{i1}...D_{ik}: i_k acts first
    return sum(f.values())
def cosets(m):
    om=tuple([1]*m); words={om:[]}; frontier=[om]
    while frontier:
        nf=[]
        for mu in frontier:
            for i in range(m):
                nu=refl(mu,i,m)
                if nu not in words: words[nu]=[i]+words[mu]; nf.append(nu)   # w = s_i * w_mu ; word is leftmost-first
        frontier=nf
    return words
def run(m,jmax):
    n=2*m; words=cosets(m); B=sp_borel_basis(m)
    N=list(itertools.combinations(range(n),m)); res=[]
    for mu,word in sorted(words.items(),key=lambda kv:(len(kv[1]),kv[0])):
        S=[i if mu[i]==1 else n-1-i for i in range(m)]   # T-fixed point: span f_i (weight +eps_i) or f_{n-1-i} (weight -eps_i)
        for j in range(1,jmax+1):
            exp=aug_D(word,j,m)
            nmon=comb(len(N)+j-1,j)
            npts=min(exp+60,nmon+60)
            mons=list(itertools.combinations_with_replacement(range(len(N)),j))
            rows=[]
            for _ in range(npts):
                X=[[0]*n for _ in range(n)]
                for b in B:
                    t=random.randrange(p)
                    for a in range(n):
                        for c in range(n):
                            if b[a][c]: X[a][c]=(X[a][c]+t*b[a][c])%p
                g=expm_nil(X,n)
                pl=[det_mod([[g[r][S[c]] for c in range(m)] for r in rr]) for rr in N]
                row=[]
                for mo in mons:
                    v=1
                    for k in mo: v=v*pl[k]%p
                    row.append(v)
                rows.append(row)
            rk=rank_mod(rows)
            res.append({"m":m,"coset_weight":list(mu),"length":len(word),"word":word,"j":j,"numeric_hilbert":rk,"aug_demazure":exp,"npoints":npts,"match":rk==exp,"saturated_sample":rk==npts})
            print(m,mu,len(word),j,rk,exp,rk==exp,flush=True)
    return res
if __name__=="__main__":
    random.seed(20261210)
    out=[]
    out+=run(2,3); out+=run(3,2)
    if len(sys.argv)>2: out=[r for r in run(3,3) if r["j"]==3]
    if len(sys.argv)>1: out+=run(3,3)
    json.dump(out,open("g1_numeric_results.json","w"),indent=1)
    print("ALL MATCH:",all(r["match"] for r in out),"any saturated:",any(r["saturated_sample"] for r in out),"n=",len(out))
