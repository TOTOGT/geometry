"""Lexer, parser, loader, expander and encoder for .ckfu files."""
import re
from dataclasses import dataclass, field
from .ast import *
from .errors import PhatError
from . import expr, slu
from .registry import Registry, Symbol

LEX = re.compile(r'\s*(?:(?P<c>--[^\n]*)|(?P<s>"(?:[^"\\]|\\.)*")|(?P<n>\d+)|(?P<i>[^\W\d][\w\']*)|(?P<p>[;:=,(){}~]))')
KW = {'context', 'extends', 'symbol', 'in', 'lean', 'slu', 'object', 'math', 'proof', 'family', 'rows', 'ids',
      'relate', 'const', 'fun1', 'syntactic', 'definitional', 'proved_equivalence', 'analogy'}

def lex(text):
    pos, line, last, out = 0, 1, 0, []
    while True:
        m = LEX.match(text, pos)
        if not m:
            if text[pos:].strip(): raise PhatError('E_SYNTAX', f"unexpected {text[pos:].strip()[:12]!r}", text[:pos].count('\n') + 1)
            return out
        line += text.count('\n', last, m.end()); last = m.end()      # incremental: v0.1 re-counted from the start (quadratic)
        pos = m.end()
        if m.group('c'): continue
        if m.group('s'): out.append(('s', re.sub(r'\\(.)', r'\1', m.group('s')[1:-1]), line))
        elif m.group('n'): out.append(('n', int(m.group('n')), line))
        elif m.group('i'): out.append(('i', m.group('i'), line))
        else: out.append(('p', m.group('p'), line))

class FP:
    def __init__(self, text): self.t, self.i = lex(text), 0
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None, None)
    def line(self): return self.peek()[2] or (self.t[-1][2] if self.t else 1)
    def eat(self, k=None, v=None):
        kk, vv, ln = self.peek()
        if kk is None or (k and kk != k) or (v is not None and vv != v):
            raise PhatError('E_SYNTAX', f"expected {v or k}, got {vv!r}", ln or self.line())
        self.i += 1; return vv
    def ident(self): return self.eat('i')
    def ctxlist(self):
        c = [self.ident()]
        while self.peek()[1] == ',': self.eat(); c.append(self.ident())
        return tuple(c)
    def decls(self):
        out = []
        while self.peek()[0] is not None:
            ln = self.line(); kw = self.ident()
            if kw == 'context':
                n = self.ident(); par = ()
                if self.peek()[1] == 'extends': self.eat(); par = self.ctxlist()
                self.eat('p', ';'); out.append(('context', n, par, ln))
            elif kw == 'symbol':
                n = self.ident(); self.eat('p', ':'); k = self.ident()
                if k not in ('const', 'fun1'): raise PhatError('E_SYNTAX', f"unknown kind {k!r}", ln)
                self.eat('i', 'in'); c = self.ident(); self.eat('i', 'lean'); le = self.eat('s'); self.eat('i', 'slu'); sl = self.eat('s'); self.eat('p', ';')
                out.append(('symbol', Symbol(n, c, k, le, sl), ln))
            elif kw == 'object':
                n = self.ident(); self.eat('i', 'in'); cs = self.ctxlist(); self.eat('p', '{'); f = {}
                while self.peek()[1] != '}':
                    k = self.ident()
                    if k not in ('slu', 'math', 'lean', 'proof'): raise PhatError('E_SYNTAX', f"unknown field {k!r}", self.line())
                    if k in f: raise PhatError('E_SYNTAX', f"duplicate field {k!r}", self.line())
                    self.eat('p', ':'); f[k] = self.eat('s'); self.eat('p', ';')
                self.eat('p', '}'); out.append(('object', n, cs, f, ln))
            elif kw == 'family':
                n = self.ident(); self.eat('i', 'in'); cs = self.ctxlist(); self.eat('p', ':'); tpl = self.eat('s'); self.eat('i', 'rows'); rows = []
                while self.peek()[1] == '(':
                    self.eat(); cells = [str(self.eat() if self.peek()[0] in ('n', 's') else self.eat('n'))]
                    while self.peek()[1] == ',':
                        self.eat(); cells.append(str(self.eat()))
                    self.eat('p', ')'); rows.append(cells)
                if not rows: raise PhatError('E_SYNTAX', "family needs at least one row", ln)
                ids = None
                if self.peek()[1] == 'ids':
                    self.eat(); ids = []
                    while self.peek()[0] == 's': ids.append(self.eat('s'))
                    if len(ids) != len(rows): raise PhatError('E_SYNTAX', f"family has {len(rows)} rows but {len(ids)} ids", ln)
                self.eat('i', 'proof'); pf = self.eat('s'); self.eat('p', ';'); out.append(('family', n, cs, tpl, rows, pf, ln, ids))
            elif kw == 'relate':
                n = self.ident(); self.eat('p', ':'); lv = self.ident()
                if lv not in ('syntactic', 'definitional', 'proved_equivalence', 'analogy'): raise PhatError('E_SYNTAX', f"unknown level {lv!r}", ln)
                self.eat('i', 'in'); cs = self.ctxlist(); self.eat('p', ':'); a = self.eat('s'); self.eat('p', '~'); b = self.eat('s'); pf = None
                if self.peek()[1] == 'proof': self.eat(); pf = self.eat('s')
                self.eat('p', ';'); out.append(('relate', n, lv, cs, a, b, pf, ln))
            else: raise PhatError('E_SYNTAX', f"unknown declaration {kw!r}", ln)
        return out

# ---- recursive expansion of compressed structures ----
def expand_template(tpl, cells, line=None):
    """{0},{1}.. positional cells, then {iter F K X} = F(F(..F(X)..)) expanded recursively."""
    def sub(m):
        i = int(m.group(1))
        if i >= len(cells): raise PhatError('E_SYNTAX', f"template cell {{{i}}} missing", line)
        return cells[i]
    s = re.sub(r"\{(\d+)\}", sub, tpl)
    def iter_(f, k, x): return x if k == 0 else f"{f}({iter_(f, k - 1, x)})"
    pat = re.compile(r"\{iter (\w+) (\d+) ([^{}]*)\}")
    while pat.search(s): s = pat.sub(lambda m: iter_(m.group(1), int(m.group(2)), m.group(3)), s)
    if '{' in s and '}' in s: raise PhatError('E_SYNTAX', f"unexpanded braces in {s!r}", line)
    return s

@dataclass
class Obj:
    id: str; ctxs: tuple; proof: str; canon: object; authored: dict; texts: dict; line: int = 0; origin: str = None
@dataclass
class Rel_:
    id: str; level: str; ctxs: tuple; a: object; b: object; proof: str; sa: str; sb: str
    stmt: bool = False

class Corpus:
    def __init__(self):
        self.reg = Registry(); self.objects = {}; self.relations = {}; self.sources = []
    def sig(self, o): return (o.ctxs, sexpr(o.canon), o.proof)

    def load_text(self, text, name='<text>'):
        self.sources.append((name, len(text.encode('utf8'))))
        for d in FP(text).decls(): self._decl(d)
        return self
    def load_file(self, path):
        with open(path, encoding='utf8') as f: return self.load_text(f.read(), str(path))

    def _decl(self, d):
        k = d[0]
        if k == 'context': self.reg.add_context(d[1], d[2], d[3])
        elif k == 'symbol': self.reg.add_symbol(d[1], d[2])
        elif k == 'object': self._object(d[1], d[2], d[3], d[4])
        elif k == 'family':
            _, n, cs, tpl, rows, pf, ln, ids = d
            for i, cells in enumerate(rows):
                self._object(ids[i] if ids else f"{n}_{i}", cs, {'math': expand_template(tpl, cells, ln), 'proof': pf}, ln, origin=n)
        elif k == 'relate': self._relate(*d[1:])

    def _object(self, id, ctxs, f, line, origin=None):
        reg = self.reg
        if 'proof' not in f: raise PhatError('E_MISSING_PROOF', f"object {id!r} has no proof", line)
        if not any(x in f for x in ('math', 'slu', 'lean')): raise PhatError('E_SYNTAX', f"object {id!r} has no dimension", line)
        try:
            asts = {}
            if 'math' in f: asts['math'] = reg.resolve(expr.parse(f['math'], 'math'), ctxs)
            if 'slu' in f: asts['slu'] = slu.parse(f['slu'], reg, ctxs)
            if 'lean' in f: asts['lean'] = reg.lean_to_cid(reg.lean_raw(expr.parse(f['lean'], 'lean')), ctxs)
            canon = asts.get('math') or asts.get('slu') or asts['lean']
            ref = reg.to_lean(canon)
            for dim, code in (('slu', 'E_SLU_MISMATCH'), ('lean', 'E_LEAN_MISMATCH'), ('math', 'E_MATH_MISMATCH')):
                if dim in asts and reg.to_lean(asts[dim]) != ref:
                    raise PhatError(code, f"{dim} dimension of {id!r} decodes to a different statement than the canonical one:\n"
                                    f"    {dim}: {expr.render(reg.to_lean(asts[dim]), 'lean')}\n    canonical: {expr.render(ref, 'lean')}")
        except PhatError as e:
            if e.line is None: e.line = line
            e.msg = f"[object {id}] {e.msg}"; raise
        texts = {'math': expr.render(canon, 'math', lambda c: reg.symbols[c].name),
                 'slu': slu.render(canon, reg),
                 'lean': expr.render(ref, 'lean')}
        o = Obj(id, tuple(ctxs), f['proof'], canon, {k: f[k] for k in ('slu', 'math', 'lean') if k in f}, texts, line, origin)
        old = self.objects.get(id)
        if old is not None:
            if self.sig(old) == self.sig(o): return
            raise PhatError('E_IDENTITY_COLLISION', f"object id {id!r} redeclared with a different statement or proof", line)
        self.objects[id] = o

    def _relate(self, id, level, ctxs, sa, sb, proof, line):
        reg = self.reg
        try:
            a = reg.resolve(expr.parse(sa, 'math'), ctxs); b = reg.resolve(expr.parse(sb, 'math'), ctxs)
            if is_stmt(a) != is_stmt(b): raise PhatError('E_RELATION_CLAIM', "one side is a statement, the other a term")
            same = reg.to_lean(a) == reg.to_lean(b)
            if level == 'syntactic' and not same: raise PhatError('E_RELATION_CLAIM', "claimed syntactic identity but the resolved expressions differ")
            if level != 'syntactic' and same: raise PhatError('E_RELATION_CLAIM', f"claimed {level} but the expressions are syntactically identical (use 'syntactic')")
            if level == 'analogy' and proof is not None: raise PhatError('E_RELATION_CLAIM', "analogy carries no proof; it is not an identity")
            if level == 'proved_equivalence' and proof is None: raise PhatError('E_RELATION_CLAIM', "proved_equivalence requires a proof")
        except PhatError as e:
            if e.line is None: e.line = line
            e.msg = f"[relate {id}] {e.msg}"; raise
        r = Rel_(id, level, tuple(ctxs), a, b, proof, sa, sb, is_stmt(a))
        if id in self.relations and (self.relations[id].level, sexpr(self.relations[id].a), sexpr(self.relations[id].b)) != (level, sexpr(a), sexpr(b)):
            raise PhatError('E_IDENTITY_COLLISION', f"relation {id!r} redeclared differently", line)
        self.relations[id] = r

def load(paths):
    c = Corpus()
    for p in paths: c.load_file(p)
    return c

# ---- encoder (full -> compressed) and expander (compressed -> explicit) ----
def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

def symbols_text(reg):
    out = []
    for c, par in reg.contexts.items(): out.append(f"context {c}" + (f" extends {', '.join(par)}" if par else '') + ";")
    for s in reg.symbols.values(): out.append(f"symbol {s.name} : {s.kind} in {s.ctx} lean {q(s.lean)} slu {q(s.slu)};")
    return "\n".join(out) + "\n"

def relations_text(c):
    out = []
    for r in c.relations.values():
        out.append(f"relate {r.id} : {r.level} in {', '.join(r.ctxs)} : {q(r.sa)} ~ {q(r.sb)}" + (f" proof {q(r.proof)}" if r.proof else '') + ";")
    return "\n".join(out) + ("\n" if out else '')

def expand(c):
    """Explicit form: every object carries all three dimensions."""
    out = [symbols_text(c.reg)]
    for o in c.objects.values():
        out.append(f"object {o.id} in {', '.join(o.ctxs)} {{\n  slu: {q(o.texts['slu'])};\n  math: {q(o.texts['math'])};\n"
                   f"  lean: {q(o.texts['lean'])};\n  proof: {q(o.proof)};\n}}\n")
    out.append(relations_text(c))
    return "\n".join(out)

_ITER2 = re.compile(r"(?<![\w.])(\w+)\(\1\(([^(){}]*)\)\)")
_ITERN = re.compile(r"(?<![\w.])(\w+)\(\{iter \1 (\d+) ([^{}]*)\}\)")

def discover_iter(t):
    """f(f(x)) -> {iter f 2 x}; f({iter f k x}) -> {iter f k+1 x}  (automatic discovery of nested application)."""
    while True:
        n = _ITER2.sub(lambda m: "{iter %s 2 %s}" % (m.group(1), m.group(2)), t)
        n = _ITERN.sub(lambda m: "{iter %s %d %s}" % (m.group(1), int(m.group(2)) + 1, m.group(3)), n)
        if n == t: return t
        t = n

def encode(c, min_family=3, iter_discovery=True):
    """Compressed form. Preserves object identity: ids, contexts, proofs and statements are all recoverable.
    Repeated numeric structure is folded into families; ids ride along as an `ids` clause unless they follow NAME_i."""
    out = [symbols_text(c.reg)]
    groups, order = {}, []
    for o in c.objects.values():
        m = discover_iter(o.texts['math']) if iter_discovery else o.texts['math']
        key = (o.ctxs, re.sub(r"\d+", "\0", m), o.proof)
        if key not in groups: groups[key] = []; order.append(key)
        groups[key].append((o, m))
    n = 0
    for key in order:
        ctxs, tpl, pf = key; objs = groups[key]
        if len(objs) >= min_family and tpl.count("\0") >= 1:
            t = tpl; k = 0
            while "\0" in t: t = t.replace("\0", "{%d}" % k, 1); k += 1
            rows = " ".join("(" + ", ".join(re.findall(r"\d+", m)) + ")" for _, m in objs)
            ids = [o.id for o, _ in objs]
            pre = ids[0][:-2] if ids[0].endswith('_0') else None
            if pre and ids == [f"{pre}_{i}" for i in range(len(ids))]: name, idc = pre, ''
            else: name, idc = f"f{n}", " ids " + " ".join(q(i) for i in ids)
            n += 1
            out.append(f"family {name} in {', '.join(ctxs)} : {q(t)} rows {rows}{idc} proof {q(pf)};")
        else:
            for o, _ in objs:
                out.append(f"object {o.id} in {', '.join(o.ctxs)} {{ math: {q(o.texts['math'])}; proof: {q(pf)}; }}")
    out.append(relations_text(c))
    return "\n".join(out) + "\n"
