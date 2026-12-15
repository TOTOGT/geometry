#!/usr/bin/env python3
"""contact_check.py -- is the reduced coupled flow on (r,z,eps) a contact vector field for eta = dz - f(r) deps ?
X = (F, B, -k sin eps),  F = r(1-r^2)+2(r-1)u,  B = r^2 - 2(r-1)^2 u,  u = exp(-z).
Scope: ONLY this family of forms (and the 4-D dimension argument).  This is not a classification of all contact forms.
"""
import sympy as sp, sys
r,z,e,k=sp.symbols('r z e k',real=True); f=sp.Function('f')
u=sp.exp(-z); F=r*(1-r**2)+2*(r-1)*u; B=r**2-2*(r-1)**2*u; E=-k*sp.sin(e)
X=sp.Matrix([F,B,E]); x=[r,z,e]
eta=sp.Matrix([0,1,-f(r)])                      # eta = dz - f(r) de
# Lie derivative of a 1-form: (L_X eta)_i = X^j d_j eta_i + eta_j d_i X^j
L=sp.Matrix([sum(X[j]*sp.diff(eta[i],x[j]) for j in range(3))+sum(eta[j]*sp.diff(X[j],x[i]) for j in range(3)) for i in range(3)])
L=L.applyfunc(sp.simplify)
lam=sp.simplify(L[1])                           # eta_z = 1  => lambda = (L eta)_z
res=(L-lam*eta).applyfunc(sp.simplify)          # must vanish for X to be a contact vector field
print("lambda =",lam); print("dr-residual =",sp.simplify(res[0])); print("de-residual =",sp.simplify(res[2]))
ok=True
# contact condition for eta = dz - f deps :  eta ^ d eta = ...  nonzero iff f'(r) != 0
dEta=sp.Matrix(3,3,lambda i,j: sp.diff(eta[j],x[i])-sp.diff(eta[i],x[j]))
vol=sp.simplify(eta[0]*dEta[1,2]-eta[1]*dEta[0,2]+eta[2]*dEta[0,1])
print("eta ^ d eta (coefficient of dr dz de) =",vol)
# 1. the dr residual is independent of f's value only through f': solve for f
dr=sp.simplify(res[0]); print("dr residual, expanded:",sp.expand(dr))
# Claim: for NO f(r) with f'!=0 is dr-residual identically zero in (r,z,e).
# test: set e=0 and e=pi/2 and subtract: any f-dependent part carries sin(e) and must cancel separately
d0=sp.simplify(dr.subs(e,0)); print("dr residual at e=0:",d0)
# at e=0 the f-terms vanish (sin 0 = 0): residual is B_r - B_z*0 ... must be zero for contact; test numerically at a point
import random
vals=[sp.N(d0.subs({r:random.uniform(0.5,3),z:random.uniform(-1,1),k:3})) for _ in range(5)]
print("sample values at e=0 (should all be 0 for a contact field):",[float(v) for v in vals])
fails=any(abs(float(v))>1e-9 for v in vals)
print("RESULT: dr residual at e=0 is nonzero => no f(r) makes X a contact vector field for this family" if fails else "RESULT: residual vanishes -- inspect")
# control: the pure translation X = d/de preserves eta = dz - f(r) de for every f, so the machinery must report zero residual
Xc=sp.Matrix([0,0,1]); Lc=sp.Matrix([sum(Xc[j]*sp.diff(eta[i],x[j]) for j in range(3))+sum(eta[j]*sp.diff(Xc[j],x[i]) for j in range(3)) for i in range(3)]).applyfunc(sp.simplify)
lamc=sp.simplify(Lc[1]); resc=(Lc-lamc*eta).applyfunc(sp.simplify)
print("CONTROL (X = d/de, must be contact): residual =",list(resc))
if any(sp.simplify(c)!=0 for c in resc): print("FAIL: control not accepted"); sys.exit(1)
print("CONTROL passed: the test can report zero.")
print("[HONESTY] scope: one family of forms, symbolic; plus the dimension argument for (r,z,theta1,theta2) (even dimension: no contact form).")
sys.exit(0 if fails else 1)
