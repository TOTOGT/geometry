"""sat_j2_belt.py -- GTCT-SAT-01 items 4,5,6: capacity-weighted lambda2, J2 propagation, belts, LOS, eclipse."""
import numpy as np, json
from scipy.integrate import solve_ivp
from scipy.spatial.distance import cdist
mu=3.986004418e14; Re=6378137.0; J2=1.08262668e-3; a=Re+650e3; n=np.sqrt(mu/a**3); Torb=2*np.pi/n
ok=True
def chk(m,c,i=""):
    global ok; ok&=bool(c); print(("PASS " if c else "FAIL ")+m+(" | "+i if i else ""))
exec(open('sat_hcw.py').read().split("# 1. closed form")[0].split("ok=True")[1].split("mu=")[0]) if False else None
def pos(xi0,t):
    c,s=np.cos(n*t),np.sin(n*t); return np.stack([xi0[:,0]*c+xi0[:,1]*s,2*(xi0[:,1]*c-xi0[:,0]*s)],1)
G=[(i,j) for i in range(-12,13) for j in range(-12,13)]
def take(p,N=81):
    p=np.array(p); r=np.linalg.norm(p,axis=1); ang=np.arctan2(p[:,1],p[:,0]); return p[np.lexsort((np.round(ang,6),np.round(r,6)))[:N]]
def mk(kind):
    if kind=="sq_xi": return take([(i,j) for i,j in G])
    if kind=="hex_xi": return take([(i+.5*j,np.sqrt(3)/2*j) for i,j in G])
def scaled(kind,d0=100.):
    x=mk(kind); D=cdist(x,x); np.fill_diagonal(D,np.inf); x=x*(d0/D.min()); return x-x.mean(0)
# ---- item 4: capacity-weighted lambda2 over a full orbit (step model from Fig.1 caption: 2x2@2.5km, 4x4@0.63km, 8x8@0.15km)
def cap(d): return np.where(d<=150,64.,np.where(d<=630,16.,np.where(d<=2500,4.,0.)))
def lam2W(D,W):
    L=np.diag(W.sum(1))-W; e=np.linalg.eigvalsh(L); return e[1]
tt=np.linspace(0,Torb,241)[:-1]; out={}
for kind in ("sq_xi","hex_xi"):
    xi=scaled(kind); l=[];lk=[]
    for t in tt:
        q=pos(xi,t); D=cdist(q,q); np.fill_diagonal(D,np.inf); W=cap(D); np.fill_diagonal(W,0)
        l.append(lam2W(D,W)); 
        # sparse variant: links only <=150 m (8x8 tier), i.e. first-shell+ only
        W2=np.where(D<=150,64.,0.); lk.append(lam2W(D,W2))
    out[kind]=dict(min_lam2_stepcap=min(l),max_lam2_stepcap=max(l),min_lam2_150m_only=min(lk),max_lam2_150m_only=max(lk))
    print(kind,out[kind])
# first-shell persistence: link range L vs 2*rho_first
for kind in ("sq_xi","hex_xi"):
    xi=scaled(kind); D0=cdist(xi,xi); np.fill_diagonal(D0,np.inf); first=np.argwhere(D0<=100*1.0001)
    mx=0
    for t in tt:
        q=pos(xi,t); D=cdist(q,q); mx=max(mx,max(D[i,j] for i,j in first))
    print(f"{kind}: first-shell edges {len(first)//2}, max length over orbit {mx:.2f} m (=2*d0 -> persist iff range>=200 m)")
    chk(f"{kind} first-shell max = 2 d0",abs(mx-200)<0.5)
# ---- item 6a: J2 nonlinear propagation vs two-body, N=81 sats, 10 orbits
def acc(r,j2):
    rn=np.linalg.norm(r,axis=-1,keepdims=True); a_=-mu*r/rn**3
    if j2:
        z=r[...,2:3]; f=1.5*J2*mu*Re**2/rn**5
        k=5*z**2/rn**2
        a_=a_+f*r*(k-1)*np.concatenate([np.ones_like(z),np.ones_like(z),np.ones_like(z)*0],-1)*0  # placeholder replaced below
        ax=f*r[...,0:1]*(k-1); ay=f*r[...,1:2]*(k-1); az=f*r[...,2:3]*(k-3)
        a_=-mu*r/rn**3+np.concatenate([ax,ay,az],-1)
    return a_
def rhs_factory(j2,N):
    def rhs(t,s):
        s=s.reshape(N,6); r=s[:,:3]; v=s[:,3:]; return np.concatenate([v,acc(r,j2)],1).ravel()
    return rhs
def ssoinc(a_):
    # dOmega/dt = -1.5 J2 (Re/p)^2 n cos i = 2pi/365.2422/86400
    wsun=2*np.pi/(365.2422*86400); return np.degrees(np.arccos(-wsun/(1.5*J2*(Re/a_)**2*np.sqrt(mu/a_**3))))
inc=np.radians(ssoinc(a)); print(f"INFO SSO inclination at 650 km: {np.degrees(inc):.3f} deg")
def frame(inc):
    # chief at ascending node-ish: r along X, h along (0,-sin i... ) build: r=[1,0,0], v dir=[0,cos i,sin i]
    rh=np.array([1,0,0.]); vh=np.array([0,np.cos(inc),np.sin(inc)]); hh=np.cross(rh,vh); return rh,vh,hh
def initial(xi,inc):
    rh,vh,hh=frame(inc); rc=a*rh; vc=np.sqrt(mu/a)*vh
    x=xi[:,0]; y=2*xi[:,1]; vx=n*xi[:,1]; vy=-2*n*xi[:,0]
    # LVLH: x radial (rh), y along-track (vh), z cross-track (hh)
    rel=x[:,None]*rh+y[:,None]*vh; relv=vx[:,None]*rh+vy[:,None]*vh+np.cross(n*hh,rel)
    return np.vstack([rc+0*rel[0],]) ,rc,vc,rel,relv
def run(xi,j2,norb=10,npts=None):
    _,rc,vc,rel,relv=initial(xi,inc); N=len(xi)+1
    s0=np.vstack([np.concatenate([rc,vc])]+[np.concatenate([rc+rel[i],vc+relv[i]]) for i in range(len(xi))])
    T=np.linspace(0,norb*Torb,norb*60+1)
    sol=solve_ivp(rhs_factory(j2,N),[0,norb*Torb],s0.ravel(),t_eval=T,method='DOP853',rtol=1e-11,atol=1e-9)
    Y=sol.y.reshape(N,6,-1); return T,Y
def metrics(T,Y):
    N=Y.shape[0]; P=Y[:,:3,:]
    dmin=np.inf;dmax=0.; per=[]
    for k in range(P.shape[2]):
        D=cdist(P[1:,:,k],P[1:,:,k]); np.fill_diagonal(D,np.inf); dmin=min(dmin,D.min()); np.fill_diagonal(D,0); dmax=max(dmax,D.max())
    return dmin,dmax
res={}
xi=scaled("hex_xi"); xs=scaled("sq_xi")
for nm,x in (("hex_xi",xi),("sq_xi",xs)):
    for j2 in (False,True):
        T,Y=run(x,j2,norb=10)
        dmin,dmax=metrics(T,Y)
        # distance from chief at end (does the cluster stay bounded?)
        rel=Y[1:,:3,:]-Y[0:1,:3,:]; Rm=np.linalg.norm(rel,axis=1).max(axis=0)
        res[(nm,j2)]=dict(dmin=dmin,dmax=dmax,Rmax0=Rm[:60].max(),Rmax_end=Rm[-60:].max())
        print(f"J2={j2!s:5} {nm:7s}: min pair sep over 10 orbits {dmin:7.2f} m (HCW ideal 100)  max pair sep {dmax:7.1f} m  cluster radius first orbit {Rm[:60].max():7.1f} m  last orbit {Rm[-60:].max():7.1f} m")
chk("two-body nonlinear run stays near HCW: min sep within 5% of 100 m (curvature/second-order error)",res[("hex_xi",False)]["dmin"]>95)
J2eff=res[("hex_xi",True)]["dmin"]
print(f"INFO J2 effect on min separation over 10 orbits (uncontrolled, no station-keeping): {res[('hex_xi',False)]['dmin']:.2f} -> {J2eff:.2f} m")
# ---- item 5/6: belts, shear, LOS, eclipse
dA=np.array([0.,1e3,2e3,5e3,10e3,20e3])  # ring altitude offsets
for dA_ in dA[1:]:
    rate=1.5*n*dA_; Trel=Torb*2*a/(3*dA_)
    print(f"ring offset da={dA_/1e3:5.1f} km: relative along-track drift {rate:6.3f} m/s = {rate*Torb/1e3:6.2f} km/orbit; alignment repeat T_rel={Trel/86400:7.2f} days ({Trel/Torb:6.0f} orbits)")
for Nr in (10,20,40,100,500,1000,2000):
    rlim=Re/np.cos(np.pi/Nr)
    # ring radius for adjacent-sat LOS grazing Earth with margin: r cos(pi/N)>=Re+margin
    print(f"ring N={Nr:5d}: adjacent-pair LOS clear of Earth needs r >= {rlim/1e3:9.1f} km (Re={Re/1e3:.1f}); 650 km alt r={a/1e3:.1f} km -> {'clear' if a*np.cos(np.pi/Nr)>=Re else 'BLOCKED'}")
# critical N for adjacent LOS at r=a: cos(pi/N)>=Re/a
Ncrit=np.pi/np.arccos(Re/a); print(f"INFO adjacent-pair LOS at 650 km needs N >= {Ncrit:.2f} sats per ring (so rings of the Suncatcher altitude cannot be small closed polygons)")
Ncrit_k=lambda k:np.pi*k/np.arccos(Re/a)
print(f"INFO chord of k-th neighbors clears Earth iff N >= {Ncrit:.1f}*k")
# eclipse: beta critical
bcrit=np.degrees(np.arcsin(Re/a)); print(f"INFO eclipse-free for |beta| > {bcrit:.1f} deg at 650 km")
def ecl_frac(beta):
    b=np.radians(beta); 
    if abs(b)>=np.arcsin(Re/a): return 0.
    return np.arccos(np.sqrt(1-(Re/a)**2)/np.cos(b))/np.pi
for b in (0,30,60,65.2,70): print(f"  beta={b:5.1f}: eclipse fraction {ecl_frac(b):.3f}")
# SSO node drift check and J2 secular nodal precession, differential vs da
wdot=lambda a_,i: -1.5*J2*(Re/a_)**2*np.sqrt(mu/a_**3)*np.cos(i)
print(f"INFO SSO node rate at 650 km: {np.degrees(wdot(a,inc))*86400:.4f} deg/day (target 0.9856)")
chk("SSO node rate = 0.9856 deg/day",abs(np.degrees(wdot(a,inc))*86400-360/365.2422)<1e-3)
for dA_ in (1e3,10e3):
    d=(wdot(a+dA_,inc)-wdot(a,inc)); print(f"  differential nodal rate for da={dA_/1e3:.0f} km at same i: {np.degrees(d)*86400:.4f} deg/day -> rings decohere in plane orientation on {abs(np.pi/d)/86400:.0f} days (half-turn)")
json.dump({f"{k[0]}|J2={k[1]}":{kk:float(vv) for kk,vv in v.items()} for k,v in res.items()}|{"lam2":out},open('j2_belt_results.json','w'),indent=1)
print("ALL PASS" if ok else "SOME FAILED")
