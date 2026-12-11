#!/usr/bin/env python3
"""H4: cross-corpus duplicate detection. Three corpora state the same N statements: (X) math dimension, (Y) Lean dimension, (Z) SLU dimension,
with different object names. Indexes compared: name; raw text of the object line; normalised statement text per dimension (what an
optimised Lean-side index can do without a parser); canonical statement (PHAT: resolved AST). Uses the unchanged v0.2 loader on a sample."""
import sys, os, json, re, hashlib
V02 = os.path.abspath(os.path.dirname(__file__) + '/../../spec-v0.2'); sys.path.insert(0, V02); sys.path.insert(0, os.path.dirname(__file__))
from phat import ckfu
import wl
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; w = wl.W('new10', 1)
syms = []; objs = []; o = 0
while len(objs) < N:
    r = w.record(o)
    if r[0] == 0: syms.append(r[1])
    elif r[0] == 1: objs.append(r)
    o += 1
head = "context c;\n" + "".join(f'symbol d{k} : fun1 in c lean "D.d{k}" slu "quantity {k}";\n' for k in sorted({r[1] for r in objs}))
def corpus(dim, prefix):
    lines = []
    for i, (kd, k, a, v, _, _) in enumerate(objs):
        txt = {'math': f"d{k}({a}) = {v}", 'lean': f"D.d{k} {a} = {v}", 'slu': f"the quantity {k} of {a} is equal to {v}"}[dim]
        lines.append(f'object {prefix}{i} in c {{ {dim}: "{txt}"; proof: "by decide"; }}\n')
    return head + "".join(lines)
cs = {}
for dim, pre in (('math', 'x'), ('lean', 'y'), ('slu', 'z')): cs[dim] = ckfu.Corpus().load_text(corpus(dim, pre), dim)
def canon(c): return {ckfu.sexpr(o.canon) for o in c.objects.values()}
def norm_text(c, dim): return {re.sub(r'\s+', ' ', o.authored[dim]).strip() for o in c.objects.values()}
res = {'N': N, 'index': {}}
names = lambda c: set(c.objects)
res['index']['name'] = {'math_vs_lean': len(names(cs['math']) & names(cs['lean']))}
rawtext = lambda c: {hashlib.sha256(f"object {o.id} {o.authored}".encode()).hexdigest() for o in c.objects.values()}
res['index']['raw_object_text'] = {'math_vs_lean': len(rawtext(cs['math']) & rawtext(cs['lean']))}
res['index']['normalised_statement_text_same_dimension'] = {'math_vs_math(renamed copy)': len(norm_text(cs['math'], 'math') & norm_text(ckfu.Corpus().load_text(corpus('math', 'q'), 'q'), 'math'))}
res['index']['normalised_statement_text_cross_dimension'] = {'math_vs_lean': len(norm_text(cs['math'], 'math') & norm_text(cs['lean'], 'lean')), 'math_vs_slu': len(norm_text(cs['math'], 'math') & norm_text(cs['slu'], 'slu'))}
res['index']['canonical_statement_PHAT'] = {'math_vs_lean': len(canon(cs['math']) & canon(cs['lean'])), 'math_vs_slu': len(canon(cs['math']) & canon(cs['slu'])), 'lean_vs_slu': len(canon(cs['lean']) & canon(cs['slu']))}
res['note'] = ('Same-dimension renamed copies are found by any statement-text index, so an optimised Lean-side index matches PHAT there. Cross-dimension duplicates need the PHAT parser '
               '(resolved canonical form). A Lean-side tool that parses all three notations would be implementing the same canonicalisation.')
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.dirname(__file__) + '/../results/h4-dedupe.json', 'w'), indent=1)
