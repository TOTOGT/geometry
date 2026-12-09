"""PHAT equivalence: D(E(X)) ≡ X requires preserved identity, context, formal statement, dependencies, proof text,
and the SLU / math / Lean renderings, plus the symbol table and relations. Returns a list of differences ([] = equivalent)."""
from .ast import *

def deps(o):
    out = set()
    def w(a):
        t = type(a)
        if t is Sym: out.add(a.key)
        elif t is App: w(a.f); w(a.arg)
        elif t in (Bin, Rel): w(a.l); w(a.r)
        elif t is Forall: w(a.body)
    w(o.canon); return sorted(out)

def diff(X, Y):
    d = []
    if X.reg.contexts != Y.reg.contexts: d.append('contexts differ')
    if X.reg.symbols != Y.reg.symbols: d.append('symbol tables differ')
    for i in sorted(set(X.objects) | set(Y.objects)):
        a, b = X.objects.get(i), Y.objects.get(i)
        if a is None or b is None: d.append(f"object {i}: present in {'X' if a else 'Y'} only"); continue
        if a.ctxs != b.ctxs: d.append(f"{i}: context")
        if a.canon != b.canon: d.append(f"{i}: statement")
        if deps(a) != deps(b): d.append(f"{i}: dependencies")
        if a.proof != b.proof: d.append(f"{i}: proof")
        for k in ('slu', 'math', 'lean'):
            if a.texts[k] != b.texts[k]: d.append(f"{i}: {k} rendering")
    ra = {r.id: (r.level, r.ctxs, sexpr(r.a), sexpr(r.b), r.proof) for r in X.relations.values()}
    rb = {r.id: (r.level, r.ctxs, sexpr(r.a), sexpr(r.b), r.proof) for r in Y.relations.values()}
    if ra != rb: d.append('relations differ')
    return d

def equivalent(X, Y): return not diff(X, Y)
