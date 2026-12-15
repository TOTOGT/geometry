#!/usr/bin/env python3
"""general_check.py -- numerical evidence for the general synchronisation law
    eps' = -k sin(eps),  k = b + 2a,
on the torus R/2piZ, with controls.  Standard library only.  R24: this runs before the sentence is written.
Evidence only: a run is not a proof.  Exit 1 on any FAIL.
"""
import math, sys, random
fails = 0
def check(name, ok, detail=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + ("  " + detail if detail else ""))
    if not ok: fails += 1
def wrap(e):                       # representative in (-pi, pi]
    e = (e + math.pi) % (2*math.pi) - math.pi
    return math.pi if e <= -math.pi + 1e-15 else e
def rk4(f, y, t, h):
    for _ in range(int(round(t/h))):
        k1=f(y); k2=f(y+h*k1/2); k3=f(y+h*k2/2); k4=f(y+h*k3)
        y += h*(k1+2*k2+2*k3+k4)/6
    return y
def closed(e0, k, t):              # e(t) = 2 arctan(tan(e0/2) e^{-kt}), e0 in (-pi, pi)
    return 2*math.atan(math.tan(e0/2)*math.exp(-k*t))
random.seed(7)
# 1. closed form matches RK4 for several k and starts (also negative k)
for k in (3.0, 1.0, 0.25, -1.0, -3.0):
    worst = 0.0
    for _ in range(40):
        e0 = random.uniform(-3.1, 3.1)
        t = 1.5 if k > 0 else 1.2
        a = rk4(lambda e: -k*math.sin(e), e0, t, 1e-3)
        worst = max(worst, abs(a - closed(e0, k, t)))
    check(f"closed form vs RK4, k={k}", worst < 1e-9, f"worst {worst:.2e}")
# 2. regimes on the torus: k>0 -> 0 except pi; k<0 -> pi except 0; k=0 stays
def reaches(k, e0, T, target):
    e = rk4(lambda e: -k*math.sin(e), e0, T, 1e-3)
    d = abs(wrap(e - target)); return d
for k, tgt, ex in ((3.0, 0.0, math.pi), (0.5, 0.0, math.pi), (-3.0, math.pi, 0.0), (-0.5, math.pi, 0.0)):
    T = 60/abs(k)
    starts = [random.uniform(-math.pi, math.pi) for _ in range(60)]
    starts = [s for s in starts if abs(wrap(s - ex)) > 0.05]
    worst = max(reaches(k, s, T, tgt) for s in starts)
    check(f"k={k}: every start >0.05 from the exceptional point ends at {tgt:.3f}", worst < 1e-6, f"worst distance {worst:.2e}")
e = rk4(lambda e: 0.0, 1.234, 5, 1e-3); check("k=0: phase is neutral (constant)", abs(e-1.234) < 1e-15)
# 3. exceptional equilibrium: pi is fixed (sin pi ~ 1e-16 so RK4 leaves slowly); repulsion rate = +k
for k in (3.0, 1.0):
    d0 = 1e-9; T = 3.0
    e = rk4(lambda e: -k*math.sin(e), math.pi - d0, T, 1e-3)
    rate = math.log(abs(math.pi - e)/d0)/T
    check(f"k={k}: antipode repels at rate +k", abs(rate - k) < 5e-3, f"measured {rate:.4f}")
# 4. full torus: theta1' = 1 + a sin(eps), theta2' = 2 - b sin(eps), eps = theta2 - 2 theta1, any (a,b) with b+2a = k
def torus(a, b, e0, T):
    h=1e-3
    def f(y):
        t1,t2=y; s=math.sin(t2-2*t1); return (1+a*s, 2-b*s)
    y=(0.3, 0.3*0+e0+2*0.3)        # eps(0) = e0
    for _ in range(int(T/h)):
        k1=f(y); k2=f((y[0]+h*k1[0]/2,y[1]+h*k1[1]/2)); k3=f((y[0]+h*k2[0]/2,y[1]+h*k2[1]/2)); k4=f((y[0]+h*k3[0],y[1]+h*k3[1]))
        y=(y[0]+h*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6, y[1]+h*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6)
    return wrap(y[1]-2*y[0])
for a, b in ((0,3),(1,1),(1.5,0),(6/5,3/5),(-1,5),(2,-1)):
    k=b+2*a; assert abs(k-3)<1e-12
    worst=max(abs(torus(a,b,e0,6.0)-closed(e0,k,6.0)) for e0 in (-3.0,-1.0,0.7,2.5))
    check(f"torus, (a,b)=({a},{b}), k=3: eps(6) equals 2 arctan(tan(e0/2) e^-18)", worst < 1e-9, f"worst gap {worst:.2e}")
for a, b in ((0,-2),(1,-4),(-1,0)):
    k=b+2*a
    d=max(abs(wrap(torus(a,b,e0,30.0)-math.pi)) for e0 in (-3.0,-1.0,0.7,2.5))
    check(f"torus, (a,b)=({a},{b}), k={k}<0: eps -> pi", d < 1e-9, f"max distance to pi {d:.2e}")
# 5. Lyapunov V = 1 - cos(eps): Vdot = -k sin^2 <= 0 iff k >= 0
worst=0
for _ in range(20000):
    e0=random.uniform(-math.pi,math.pi); k=random.uniform(0,5)
    Vdot=math.sin(e0)*(-k*math.sin(e0)); worst=max(worst,Vdot+k*math.sin(e0)**2)
check("Vdot = -k sin^2(eps) (20000 samples)", worst < 1e-12)
# 6. controls: false claims must be rejected by the same machinery
bad = lambda e0,k,t: math.atan(math.tan(e0/2)*math.exp(-k*t))      # missing the factor 2
w = max(abs(rk4(lambda e:-3*math.sin(e),e0,1.0,1e-3)-bad(e0,3,1.0)) for e0 in (0.5,1.5,2.5))
check("CONTROL: closed form without factor 2 is rejected", w > 0.1, f"gap {w:.3f}")
w = max(abs(wrap(rk4(lambda e:3*math.sin(e),e0,40.0,1e-3))) for e0 in (0.5,1.5,2.5))
check("CONTROL: 'k<0 converges to 0' is rejected", w > 3.0, f"ends at {w:.3f}")
w = abs(rk4(lambda e:-3*math.sin(e), math.pi-1e-9, 3.0, 1e-3) - math.pi)
check("CONTROL: 'the antipode attracts for k>0' is rejected (distance must have shrunk below 1e-9)", w > 1e-9*100, f"distance grew from 1e-9 to {w:.3e}")
# 7. locked phases: theta1(t)-t -> theta1(0) + a e0/k and theta2(t)-2t -> theta2(0) - b e0/k   (integral of sin(eps) = e0/k)
def torus_full(a,b,t10,e0,T,h=1e-3):
    def f(y):
        t1,t2=y; s=math.sin(t2-2*t1); return (1+a*s, 2-b*s)
    y=(t10, e0+2*t10)
    for _ in range(int(T/h)):
        k1=f(y); k2=f((y[0]+h*k1[0]/2,y[1]+h*k1[1]/2)); k3=f((y[0]+h*k2[0]/2,y[1]+h*k2[1]/2)); k4=f((y[0]+h*k3[0],y[1]+h*k3[1]))
        y=(y[0]+h*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6, y[1]+h*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6)
    return y
for a,b in ((0,3),(1,1),(2,-1),(1.5,0)):
    k=b+2*a; t10=0.4; e0=1.9; T=12.0
    t1,t2=torus_full(a,b,t10,e0,T)
    g1=abs((t1-T)-(t10+a*e0/k)); g2=abs((t2-2*T)-((e0+2*t10)-b*e0/k))
    check(f"phase shift, (a,b)=({a},{b}): theta1-t -> theta1(0)+a e0/k, theta2-2t -> theta2(0)-b e0/k", max(g1,g2)<1e-9, f"gaps {g1:.1e}, {g2:.1e}")
w=abs((torus_full(1,1,0.4,1.9,12.0)[0]-12.0)-(0.4+1.0*1.9/3.0+0.2))
check("CONTROL: a shifted limit (a e0/k + 0.2) is rejected", w>0.1, f"gap {w:.3f}")
print("[HONESTY] numerical evidence only; it does not replace the proofs in GENERAL.md, and floating point cannot show an equilibrium is exactly invariant.")
sys.exit(1 if fails else 0)
