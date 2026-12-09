"""Compression benchmark: counts the whole supporting infrastructure (decoder source, symbol table, shared prelude)."""
import os, zlib
from . import ckfu

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECODER = ['ast.py', 'errors.py', 'expr.py', 'registry.py', 'slu.py', 'ckfu.py', 'emit.py']   # everything needed to decode and emit
B = lambda s: len(s.encode('utf8'))
Z = lambda s: len(zlib.compress(s.encode('utf8'), 9))

def lean_baseline(c, with_prelude=''):
    out = [with_prelude]
    for o in c.objects.values(): out.append(f"theorem {o.id} : {o.authored.get('lean', o.texts['lean'])} := {o.proof}\n")
    from .emit import lean_of
    for r in c.relations.values():
        if r.level in ('definitional', 'proved_equivalence'):
            op = '↔' if r.stmt else '='
            out.append(f"theorem {r.id} : ({lean_of(c.reg, r.a)}) {op} ({lean_of(c.reg, r.b)}) := {r.proof or ('Iff.rfl' if r.stmt else 'rfl')}\n")
    return ''.join(out)

def synth(n):
    """n repeated-structure objects: sq(k) = k*k for k in 2..n+1."""
    rows = " ".join(f"({k}, {k*k})" for k in range(2, n + 2))
    comp = f'family s in arith : "sq({{0}}) = {{1}}" rows {rows} proof "by decide";\n'
    lean = "".join(f"theorem s_{k-2} : PhatDemo.sq {k} = {k*k} := by decide\n" for k in range(2, n + 2))
    return comp, lean

def bench(paths=None):
    paths = paths or [os.path.join(ROOT, 'examples', 'arith.ckfu')]
    c = ckfu.load(paths)
    prelude = __import__('pathlib').Path(ROOT, 'lean', 'Prelude.lean').read_text(encoding='utf8')
    decoder = sum(os.path.getsize(os.path.join(ROOT, 'phat', f)) for f in DECODER)
    decoder_z = sum(Z(__import__('pathlib').Path(ROOT, 'phat', f).read_text(encoding='utf8')) for f in DECODER)
    explicit, comp, lean = ckfu.expand(c), ckfu.encode(c), lean_baseline(c)
    r = {'objects': len(c.objects), 'relations': len(c.relations),
         'bytes': {'explicit_three_dimension_ckfu': B(explicit), 'compressed_ckfu': B(comp), 'lean_baseline_statements_and_proofs': B(lean),
                   'symbol_table_inside_ckfu': B(ckfu.symbols_text(c.reg)), 'lean_prelude_shared_by_all': B(prelude), 'decoder_source_python': decoder},
         'zlib9_bytes': {'explicit_three_dimension_ckfu': Z(explicit), 'compressed_ckfu': Z(comp), 'lean_baseline_statements_and_proofs': Z(lean), 'decoder_source_python': decoder_z}}
    r['phat_total_bytes'] = B(comp) + decoder + B(prelude)
    r['lean_only_total_bytes'] = B(lean) + B(prelude)
    r['explicit_total_bytes'] = B(explicit) + decoder + B(prelude)
    r['phat_total_zlib9'] = Z(comp) + decoder_z + Z(prelude); r['lean_only_total_zlib9'] = Z(lean) + Z(prelude)
    r['ratio_phat_over_lean_only'] = round(r['phat_total_bytes'] / r['lean_only_total_bytes'], 2)
    r['ratio_phat_over_lean_only_zlib9'] = round(r['phat_total_zlib9'] / r['lean_only_total_zlib9'], 2)
    # scaling on one repeated structure; fixed cost = symbol table + decoder (+ prelude both sides)
    sym = ckfu.symbols_text(c.reg); rows = []; be = None; bez = None
    for n in (10, 100, 1000, 10000, 100000):
        comp_n, lean_n = synth(n)
        pb, lb = B(sym) + B(comp_n) + decoder, B(lean_n)
        pz, lz = Z(sym + comp_n) + decoder_z, Z(lean_n)
        rows.append({'n': n, 'phat_bytes': pb, 'lean_bytes': lb, 'phat_zlib9': pz, 'lean_zlib9': lz})
        if be is None and pb < lb: be = n
        if bez is None and pz < lz: bez = n
    r['scaling'] = {'rows': rows, 'break_even_objects': be or 'not reached by 100000', 'break_even_objects_zlib9': bez or 'not reached by 100000',
                    'note': 'single repeated structure; PHAT figure includes symbol table + full decoder source; Lean baseline is naive (one theorem per object, no macros)'}
    return r
