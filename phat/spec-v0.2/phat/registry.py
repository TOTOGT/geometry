"""Identity registry, namespaces (contexts) and context-dependent symbol resolution."""
from dataclasses import dataclass
from .ast import *
from .errors import PhatError

@dataclass(frozen=True)
class Symbol:
    name: str; ctx: str; kind: str; lean: str; slu: str
    @property
    def cid(self): return f"{self.ctx}.{self.name}"

class Registry:
    def __init__(self):
        self.contexts = {}      # name -> tuple(parents)
        self.symbols = {}       # cid -> Symbol
    # ---- declarations ----
    def add_context(self, name, parents=(), line=None):
        for p in parents:
            if p not in self.contexts: raise PhatError('E_UNRESOLVED', f"context {p!r} not declared", line)
        if name in self.contexts and self.contexts[name] != tuple(parents):
            raise PhatError('E_IDENTITY_COLLISION', f"context {name!r} redeclared with different parents", line)
        self.contexts[name] = tuple(parents)
    def add_symbol(self, s, line=None):
        if s.ctx not in self.contexts: raise PhatError('E_UNRESOLVED', f"context {s.ctx!r} not declared", line)
        old = self.symbols.get(s.cid)
        if old is not None:
            if old == s: return                      # identical redeclaration: same identity, idempotent
            raise PhatError('E_IDENTITY_COLLISION', f"{s.cid} redeclared with different definition "
                            f"(lean {old.lean!r} vs {s.lean!r}, kind {old.kind}/{s.kind}, slu {old.slu!r}/{s.slu!r})", line)
        for o in self.symbols.values():
            if o.ctx == s.ctx and o.kind == s.kind and o.slu == s.slu:
                raise PhatError('E_IDENTITY_COLLISION', f"SLU phrase {s.slu!r} used by {o.cid} and {s.cid} in one context", line)
        self.symbols[s.cid] = s
    # ---- visibility ----
    def visible(self, ctxs):
        seen, stack = [], list(ctxs)
        for c in ctxs:
            if c not in self.contexts: raise PhatError('E_UNRESOLVED', f"context {c!r} not declared")
        while stack:
            c = stack.pop()
            if c in seen: continue
            seen.append(c); stack.extend(self.contexts[c])
        return seen
    def by_name(self, text, ctxs):
        vis = self.visible(ctxs)
        if '.' in text:
            q, n = text.split('.', 1)
            if q not in vis: raise PhatError('E_UNRESOLVED', f"qualifier {q!r} not visible for {text!r}")
            vis, text = [q], n
        found = sorted({c.cid for c in (self.symbols.get(f"{v}.{text}") for v in vis) if c})
        return found
    # ---- resolution ----
    def resolve(self, a, ctxs, bound=()):
        t = type(a)
        if t is Num: return a
        if t is Name:
            if a.text in bound: return Var(a.text)
            return Sym(self._one(a.text, ctxs, 'const'))
        if t is App:
            if not isinstance(a.f, Name): raise PhatError('E_SYNTAX', "application head must be a name")
            if a.f.text in bound: raise PhatError('E_ARITY', f"bound variable {a.f.text!r} applied")
            return App(Sym(self._one(a.f.text, ctxs, 'fun1')), self.resolve(a.arg, ctxs, bound))
        if t in (Bin, Rel): return t(a.op, self.resolve(a.l, ctxs, bound), self.resolve(a.r, ctxs, bound))
        if t is Forall: return Forall(a.var, a.typ, self.resolve(a.body, ctxs, bound + (a.var,)))
        raise TypeError(a)
    def _one(self, text, ctxs, kind):
        c = self.by_name(text, ctxs)
        if not c: raise PhatError('E_UNRESOLVED', f"symbol {text!r} not visible in contexts {list(ctxs)}")
        if len(c) > 1: raise PhatError('E_AMBIGUOUS', f"symbol {text!r} is ambiguous in contexts {list(ctxs)}: {c}; qualify it (ctx.name)")
        s = self.symbols[c[0]]
        if s.kind != kind: raise PhatError('E_ARITY', f"{c[0]} is a {s.kind}; used as {kind}")
        return c[0]
    # ---- Lean space ----
    def to_lean(self, a):
        t = type(a)
        if t is Sym: return Sym(self.symbols[a.key].lean)
        if t in (Num, Var): return a
        if t is App: return App(self.to_lean(a.f), self.to_lean(a.arg))
        if t in (Bin, Rel): return t(a.op, self.to_lean(a.l), self.to_lean(a.r))
        if t is Forall: return Forall(a.var, a.typ, self.to_lean(a.body))
        raise TypeError(a)
    def lean_raw(self, a, bound=()):
        """Lean-parsed AST (Names) -> lean-space AST (Var / Sym(lean name))."""
        t = type(a)
        if t is Name: return Var(a.text) if a.text in bound else Sym(a.text)
        if t is Num: return a
        if t is App: return App(self.lean_raw(a.f, bound), self.lean_raw(a.arg, bound))
        if t in (Bin, Rel): return t(a.op, self.lean_raw(a.l, bound), self.lean_raw(a.r, bound))
        if t is Forall: return Forall(a.var, a.typ, self.lean_raw(a.body, bound + (a.var,)))
        raise TypeError(a)
    def lean_to_cid(self, a, ctxs):
        t = type(a)
        if t is Sym:
            vis = self.visible(ctxs)
            c = sorted({s.cid for s in self.symbols.values() if s.ctx in vis and s.lean == a.key})
            if not c: raise PhatError('E_UNRESOLVED', f"Lean name {a.key!r} has no visible PHAT symbol")
            if len(c) > 1: raise PhatError('E_AMBIGUOUS', f"Lean name {a.key!r} maps to several symbols {c}")
            return Sym(c[0])
        if t in (Num, Var): return a
        if t is App: return App(self.lean_to_cid(a.f, ctxs), self.lean_to_cid(a.arg, ctxs))
        if t in (Bin, Rel): return t(a.op, self.lean_to_cid(a.l, ctxs), self.lean_to_cid(a.r, ctxs))
        if t is Forall: return Forall(a.var, a.typ, self.lean_to_cid(a.body, ctxs))
        raise TypeError(a)
