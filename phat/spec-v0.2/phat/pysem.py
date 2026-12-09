"""Independent Python semantics for the demo symbols, used ONLY as a local arithmetic sanity check.
This is not a proof and does not replace Lean elaboration (status of validity stays NOT TESTED until CI)."""
from .ast import *

def _prime(n): return n >= 2 and all(n % d for d in range(2, n))
SEM = {'PhatDemo.dbl': lambda n: n + n, 'PhatDemo.sq': lambda n: n * n, 'PhatDemo.cube': lambda n: n ** 3,
       'PhatDemo.piApprox': 3, 'PhatDemo.primeCount': lambda n: sum(_prime(k) for k in range(n + 1))}
OPS = {'=': lambda a, b: a == b, '>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b, '<': lambda a, b: a < b, '>': lambda a, b: a > b}

def ev(a, env):
    t = type(a)
    if t is Num: return a.v
    if t is Var: return env[a.n]
    if t is Sym: return SEM[a.key]
    if t is App: return ev(a.f, env)(ev(a.arg, env))
    if t is Bin: return (ev(a.l, env) + ev(a.r, env)) if a.op == '+' else ev(a.l, env) * ev(a.r, env)
    if t is Rel: return OPS[a.op](ev(a.l, env), ev(a.r, env))
    if t is Forall: return all(ev(a.body, {**env, a.var: n}) for n in range(0, 41))   # bounded sample, not a proof
    raise TypeError(a)

def check(reg, a): return ev(reg.to_lean(a), {})
