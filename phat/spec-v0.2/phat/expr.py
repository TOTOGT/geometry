"""Tokenizer and parser for the math and lean dimensions (shared grammar, two application styles)."""
import re
from .ast import *
from .errors import PhatError

TOK = re.compile(r"\s*(?:(?P<num>\d+)|(?P<id>[^\W\d][\w'.]*)|(?P<op>>=|<=|≥|≤|=|<|>|\+|\*|·|\(|\)|,|:|∀))")
OPN = {'≥': '>=', '≤': '<=', '·': '*'}

def tokenize(s):
    pos, out = 0, []
    s = s.rstrip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m: raise PhatError('E_SYNTAX', f"unexpected character at {s[pos:pos+10]!r}")
        pos = m.end()
        if m.group('num'): out.append(('num', int(m.group('num'))))
        elif m.group('id'):
            t = m.group('id'); out.append(('op', '∀') if t == 'forall' else ('id', t))
        else:
            o = m.group('op'); out.append(('op', OPN.get(o, o)))
    return out

TYPES = {'ℕ': 'Nat', 'Nat': 'Nat'}

class P:
    def __init__(self, text, style):
        self.t, self.i, self.style = tokenize(text), 0, style
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None)
    def eat(self, kind=None, val=None):
        k, v = self.peek()
        if k is None or (kind and k != kind) or (val is not None and v != val):
            raise PhatError('E_SYNTAX', f"expected {val or kind}, got {v!r}")
        self.i += 1; return v
    def top(self):
        a = self.stmt()
        if self.peek()[0] is not None: raise PhatError('E_SYNTAX', f"trailing input {self.peek()[1]!r}")
        return a
    def stmt(self):
        if self.peek() == ('op', '∀'):
            self.eat(); v = self.eat('id'); self.eat('op', ':'); ty = self.eat('id'); self.eat('op', ',')
            if ty not in TYPES: raise PhatError('E_UNRESOLVED', f"unknown type {ty!r}")
            return Forall(v, TYPES[ty], self.stmt())
        l = self.sum()
        k, v = self.peek()
        if k == 'op' and v in RELS:
            self.eat(); return Rel(v, l, self.sum())
        return l
    def sum(self):
        a = self.prod()
        while self.peek() == ('op', '+'):
            self.eat(); a = Bin('+', a, self.prod())
        return a
    def prod(self):
        a = self.atom()
        while self.peek() == ('op', '*'):
            self.eat(); a = Bin('*', a, self.atom())
        return a
    def starts_atom(self):
        k, v = self.peek()
        return k in ('num', 'id') or (k == 'op' and v == '(')
    def atom(self, arg=False):
        k, v = self.peek()
        if k == 'num': self.eat(); return Num(v)
        if k == 'op' and v == '(':
            self.eat(); a = self.sum(); self.eat('op', ')'); return a
        if k == 'id':
            self.eat(); f = Name(v)
            if arg: return f
            if self.style == 'math':
                if self.peek() == ('op', '('):
                    self.eat(); x = self.sum(); self.eat('op', ')'); return App(f, x)
                return f
            while self.starts_atom():           # lean: juxtaposition, left nested
                f = App(f, self.atom(arg=True))
            return f
        raise PhatError('E_SYNTAX', f"unexpected {v!r}")

def parse(text, style): return P(text, style).top()

# ---- rendering (deterministic inverse of parse) ----
def _arg(a, r):
    return r(a) if isinstance(a, (Num, Var, Sym, Name)) else f"({r(a)})"

def render(a, style, name=lambda s: s):
    def r(x):
        t = type(x)
        if t is Num: return str(x.v)
        if t is Var: return x.n
        if t in (Sym, Name): return name(x.key if t is Sym else x.text)
        if t is App:
            f = r(x.f)
            return f"{f}({r(x.arg)})" if style == 'math' else f"{f} {_arg(x.arg, r)}"
        if t is Bin:
            if x.op == '+':
                rgt = f"({r(x.r)})" if isinstance(x.r, Bin) and x.r.op == '+' else r(x.r)
                return f"{r(x.l)} + {rgt}"
            l = f"({r(x.l)})" if isinstance(x.l, Bin) and x.l.op == '+' else r(x.l)
            rt = f"({r(x.r)})" if isinstance(x.r, Bin) else r(x.r)
            return f"{l} {'·' if style == 'math' else '*'} {rt}"
        if t is Rel:
            o = {'>=': '≥', '<=': '≤'}.get(x.op, x.op)
            return f"{r(x.l)} {o} {r(x.r)}"
        if t is Forall:
            ty = 'ℕ' if (style == 'math' and x.typ == 'Nat') else x.typ
            return f"∀ {x.var} : {ty}, {r(x.body)}"
        raise TypeError(x)
    return r(a)
