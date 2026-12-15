import numpy as np
from math import sin, cos, exp, pi, log, atan2
def rk4(f,y,h,n):
    out=[y]
    for _ in range(n):
        k1=f(y);k2=f(y+h/2*k1);k3=f(y+h/2*k2);k4=f(y+h*k3);y=y+h/6*(k1+2*k2+2*k3+k4);out.append(y)
    return np.array(out)
def mk(a,b): return lambda y: np.array([1+a*sin(y[1]-2*y[0]), 2-b*sin(y[1]-2*y[0])])
wrap=lambda x:(x+pi)%(2*pi)-pi
print("uncoupled deposited field: eps and delta along orbit (cover)")
Y=rk4(mk(0,0),np.array([0.3,0.1]),0.01,300);t=0.01*300
e=Y[:,1]-2*Y[:,0]; d=Y[:,0]-2*Y[:,1]
print(" eps(0)=%.4f eps(3)=%.4f (neutral)   delta(0)=%.4f delta(3)=%.4f (drift -3t: %.4f)"%(e[0],e[-1],d[0],d[-1],d[0]-3*t))
print("\ncoupled, eps' = -(b+2a) sin(eps); small-eps decay rate from log slope")
for a,b in ((0,3),(1,1),(1.5,0),(0,2),(0,4)):
    y0=np.array([0.0,1e-4]);Y=rk4(mk(a,b),y0,0.002,2500)  # t=5
    e=np.abs(Y[:,1]-2*Y[:,0]);ts=0.002*np.arange(len(e))
    i0,i1=500,2000;rate=(log(e[i1])-log(e[i0]))/(ts[i1]-ts[i0])
    print(" a=%.1f b=%.1f  b+2a=%.1f  measured rate %.6f  predicted %.1f"%(a,b,b+2*a,rate,-(b+2*a)))
print("\nglobal: eps0 over (-pi,pi), master-slave (0,3): V=1-cos(eps) nonincreasing; |eps(5)|")
mx=0;worstV=0
for e0 in np.linspace(-3.1,3.1,63):
    Y=rk4(mk(0,3),np.array([0.0,e0]),0.002,2500)
    e=Y[:,1]-2*Y[:,0];V=1-np.cos(e); worstV=max(worstV,np.max(np.diff(V)));mx=max(mx,abs(wrap(e[-1])))
print(" max V increase along orbits: %.2e   max |eps(5)| over starts: %.3e"%(worstV,mx))
print(" unstable point eps=pi: staying near? eps0=pi-1e-9 ->",abs(wrap((rk4(mk(0,3),np.array([0.0,pi-1e-9]),0.002,500)[-1,1]))))
print("\nexact lock with detuned frequencies: Adler  delta' = D - k sin(delta)")
for D,k in ((-3,3*2**.5),):
    ds=np.arcsin(D/k); print(" D=%d k=%.4f lock sin d*=%.4f, exponent -k cos d* = %.6f"%(D,k,D/k,-k*cos(ds)))
