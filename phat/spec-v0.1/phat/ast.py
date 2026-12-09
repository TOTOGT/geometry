from dataclasses import dataclass

@dataclass(frozen=True)
class Num: v: int
@dataclass(frozen=True)
class Var: n: str
@dataclass(frozen=True)
class Name: text: str            # unresolved identifier
@dataclass(frozen=True)
class Sym: key: str              # resolved: canonical id (ctx.name) or, in lean space, a Lean name
@dataclass(frozen=True)
class App: f: object; arg: object
@dataclass(frozen=True)
class Bin: op: str; l: object; r: object      # '+' '*'
@dataclass(frozen=True)
class Rel: op: str; l: object; r: object      # '=' '>=' '<=' '<' '>'
@dataclass(frozen=True)
class Forall: var: str; typ: str; body: object

RELS = {'=', '>=', '<=', '<', '>'}

def is_stmt(a): return isinstance(a, (Rel, Forall))

def sexpr(a):
    """Compact canonical encoding (the 'encoded' form used for size accounting)."""
    t = type(a)
    if t is Num: return str(a.v)
    if t is Var: return a.n
    if t in (Sym, Name): return getattr(a, 'key', None) or a.text
    if t is App: return f"({sexpr(a.f)} {sexpr(a.arg)})"
    if t in (Bin, Rel): return f"({a.op} {sexpr(a.l)} {sexpr(a.r)})"
    if t is Forall: return f"(A {a.var} {a.typ} {sexpr(a.body)})"
    raise TypeError(a)
