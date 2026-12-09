"""SLU: the spoken-language dimension. A controlled, prefix-structured fragment: parse and render are exact inverses.
It is NOT unrestricted natural language; the decoder rejects anything outside this fragment."""
import re
from .ast import *
from .errors import PhatError

RELP = {'=': 'is equal to', '>=': 'is at least', '<=': 'is at most', '<': 'is less than', '>': 'is greater than'}
RELP_INV = {tuple(v.split()): k for k, v in RELP.items()}
TYPEW = {'Nat': 'natural number'}

def render(a, reg):
    def r(x):
        t = type(x)
        if t is Num: return str(x.v)
        if t is Var: return x.n
        if t is Sym: return reg.symbols[x.key].slu
        if t is App: return f"the {reg.symbols[x.f.key].slu} of {r(x.arg)}"
        if t is Bin: return f"the {'sum' if x.op == '+' else 'product'} of {r(x.l)} and {r(x.r)}"
        if t is Rel: return f"{r(x.l)} {RELP[x.op]} {r(x.r)}"
        if t is Forall: return f"for every {TYPEW[x.typ]} {x.var}, {r(x.body)}"
        raise TypeError(x)
    return r(a)

def toks(s): return re.findall(r"[^\s,]+|,", s)

class S:
    def __init__(self, text, reg, ctxs):
        self.t, self.i, self.reg = toks(text), 0, reg
        vis = reg.visible(ctxs)
        self.const, self.fun = {}, {}
        for sy in reg.symbols.values():
            if sy.ctx in vis:
                d = self.const if sy.kind == 'const' else self.fun
                d.setdefault(tuple(sy.slu.split()), set()).add(sy.cid)
    def err(self, m): raise PhatError('E_SLU_SYNTAX', f"{m} at token {self.i} ({self.t[self.i] if self.i < len(self.t) else 'end'!r})")
    def at(self, *w): return tuple(self.t[self.i:self.i + len(w)]) == w
    def eat(self, *w):
        if not self.at(*w): self.err(f"expected {' '.join(w)!r}")
        self.i += len(w)
    def phrase(self, table):
        best = None
        for ph in table:
            if self.at(*ph) and (best is None or len(ph) > len(best)): best = ph
        return best
    def stmt(self, bound):
        if self.at('for', 'every', 'natural', 'number'):
            self.eat('for', 'every', 'natural', 'number')
            v = self.t[self.i]; self.i += 1; self.eat(',')
            return Forall(v, 'Nat', self.stmt(bound + (v,)))
        l = self.term(bound)
        for ph, op in RELP_INV.items():
            if self.at(*ph):
                self.eat(*ph); return Rel(op, l, self.term(bound))
        self.err("expected a relation phrase")
    def pick(self, table, ph):
        c = table[ph]
        if len(c) > 1: raise PhatError('E_AMBIGUOUS', f"SLU phrase {' '.join(ph)!r} names several symbols {sorted(c)}")
        return Sym(next(iter(c)))
    def term(self, bound):
        if self.i >= len(self.t): self.err("unexpected end")
        w = self.t[self.i]
        if w.isdigit(): self.i += 1; return Num(int(w))
        if w == 'the':
            for word, op in (('sum', '+'), ('product', '*')):
                if self.at('the', word, 'of'):
                    self.eat('the', word, 'of'); l = self.term(bound); self.eat('and')
                    return Bin(op, l, self.term(bound))
            self.eat('the'); ph = self.phrase(self.fun)
            if ph is None: self.err("unknown function phrase")
            self.eat(*ph); self.eat('of')
            return App(self.pick(self.fun, ph), self.term(bound))
        if w in bound: self.i += 1; return Var(w)
        ph = self.phrase(self.const)
        if ph is None: self.err("unknown term")
        self.eat(*ph); return self.pick(self.const, ph)

def parse(text, reg, ctxs):
    p = S(text, reg, ctxs); a = p.stmt(())
    if p.i != len(p.t): p.err("trailing words")
    return a
