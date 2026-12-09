"""v0.2 four-architecture benchmark.

  A  explicit Lean        one theorem per object, plus the shared prelude
  B  optimized Lean       one `elab` command per repeated structure (shared definitions, parameterization,
                          metaprogramming), explicit theorems for everything else, plus the prelude
  C  manual PHAT          the hand-written .ckfu (or hand-written family for the synthetic series) + decoder + prelude
  D  automatic PHAT       encode(load(expand(X))): the encoder sees only the fully explicit corpus + decoder + prelude

Equivalence of content is enforced two ways: (1) in Python, D(E(X)) and the manual corpus are compared to X with equiv.diff
(identity, context, statement, dependencies, proof, three renderings, relations); (2) in Lean, every variant is elaborated and
`#check @name` / `#print axioms name` are compared name by name (same inventory, same statement type, same axioms).
Nothing here asserts that a variant is correct until Lean has accepted it; `lean` is only run where stated in the output.
"""
import json, lzma, os, re, statistics, subprocess, sys, tempfile, time, zlib
from pathlib import Path
from . import ckfu, emit, equiv
from .ast import *

ROOT = Path(__file__).resolve().parent.parent
DECODER = ['ast.py', 'errors.py', 'expr.py', 'registry.py', 'slu.py', 'ckfu.py', 'emit.py']
ENCODER_EXTRA = ['equiv.py']          # tools needed to author/validate, not to consume
B = lambda s: len(s.encode('utf8'))
Z = lambda s: len(zlib.compress(s.encode('utf8'), 9))
X = lambda s: len(lzma.compress(s.encode('utf8'), preset=9 | lzma.PRESET_EXTREME))
PRELUDE_PATH = ROOT / 'lean' / 'PreludeV2.lean'
LEAN = 'lean'


def rd(p): return Path(p).read_text(encoding='utf8')


# ------------------------------------------------------------------ variants
def stmt_of(o): return o.authored.get('lean', o.texts['lean'])


def lean_A(c, prelude, checks=False):
    out = [prelude, "\n"]
    for o in c.objects.values():
        out.append(f"theorem phat_{o.id} : {stmt_of(o)} := {o.proof}\n#print axioms phat_{o.id}\n")
    out.append(_relations(c))
    return "".join(out)


def _relations(c):
    out = []
    for r in c.relations.values():
        if r.level in ('syntactic', 'analogy'): continue
        A_, B_ = emit.lean_of(c.reg, r.a), emit.lean_of(c.reg, r.b)
        if r.stmt: out.append(f"theorem phat_rel_{r.id} : ({A_}) ↔ ({B_}) := {'Iff.rfl' if r.level == 'definitional' else r.proof}\n#print axioms phat_rel_{r.id}\n")
        else: out.append(f"theorem phat_rel_{r.id} : ({A_}) = ({B_}) := {'rfl' if r.level == 'definitional' else r.proof}\n#print axioms phat_rel_{r.id}\n")
    return "".join(out)


def inventory(c):
    return sorted([f"phat_{i}" for i in c.objects] +
                  [f"phat_rel_{r.id}" for r in c.relations.values() if r.level not in ('syntactic', 'analogy')])


def lean_B(c, prelude, min_family=3):
    """Optimized Lean: every group of >= min_family objects with the same Lean statement shape and proof becomes ONE
    metaprogram invocation (one `elab` definition per shape + one row list). Everything else stays explicit."""
    groups, order = {}, []
    for o in c.objects.values():
        t = stmt_of(o); tpl = re.sub(r"\d+", "\0", t); nums = re.findall(r"\d+", t)
        key = (tpl, o.proof, len(nums))
        if key not in groups: groups[key] = []; order.append(key)
        groups[key].append((o, nums))
    defs, calls, rest, k = [], [], [], 0
    for key in order:
        tpl, pf, cells = key; objs = groups[key]
        if len(objs) >= min_family and cells >= 1:
            ids = [o.id for o, _ in objs]
            pre = ids[0][:-2] if ids[0].endswith('_0') else None
            seq = pre is not None and ids == [f"{pre}_{i}" for i in range(len(ids))]
            kw = f"phat_fam_{k}"; k += 1
            parts = tpl.split("\0"); body = parts[0]
            for j in range(cells): body += f"$c{j}" + parts[j + 1]
            lets = "".join(f"    let c{j} := Syntax.mkNumLit (toString ns[{cells}*i+{j}]!)\n" for j in range(cells))
            if seq:
                defs.append(f'open Lean Elab Command in\nelab "{kw} " pre:ident rows:num* : command => do\n  let ns := rows.map (·.getNat)\n'
                            f'  for i in [0:ns.size / {cells}] do\n    let nm := mkIdent (Name.mkSimple s!"phat_{{pre.getId}}_{{i}}")\n{lets}'
                            f'    elabCommand (← `(theorem $nm : {body} := {pf}))\n    elabCommand (← `(#print axioms $nm))\n')
                calls.append(f"{kw} {pre} " + " ".join(n for _, ns_ in objs for n in ns_) + "\n")
            else:
                defs.append(f'open Lean Elab Command in\nelab "{kw} " ids:ident* " | " rows:num* : command => do\n  let ns := rows.map (·.getNat)\n'
                            f'  for i in [0:ids.size] do\n    let nm := mkIdent (Name.mkSimple s!"phat_{{ids[i]!.getId}}")\n{lets}'
                            f'    elabCommand (← `(theorem $nm : {body} := {pf}))\n    elabCommand (← `(#print axioms $nm))\n')
                calls.append(f"{kw} " + " ".join(ids) + " | " + " ".join(n for _, ns_ in objs for n in ns_) + "\n")
        else:
            for o, _ in objs: rest.append(f"theorem phat_{o.id} : {stmt_of(o)} := {o.proof}\n#print axioms phat_{o.id}\n")
    return "import Lean\n" + prelude + "\n" + "".join(defs) + "\n" + "".join(calls) + "".join(rest) + _relations(c)


def phat_lean(ckfu_text, prelude):
    """What a PHAT consumer runs: decode the .ckfu, emit Lean."""
    c = ckfu.Corpus().load_text(ckfu_text, 'x')
    return emit.emit_positive(c, prelude), c


# ------------------------------------------------------------------ corpora
def synth_text(n):
    rows = " ".join(f"({k}, {k*k})" for k in range(2, n + 2))
    return ('context arith;\nsymbol sq : fun1 in arith lean "PhatDemo.sq" slu "square";\n'
            f'family s in arith : "sq({{0}}) = {{1}}" rows {rows} proof "by decide";\n')


def corpus_defs():
    e = ROOT / 'examples'
    return {
        'demo (A+B)': [e / 'arith.ckfu', e / 'corpus_b.ckfu'],
        'sequences (S, with arith)': [e / 'arith.ckfu', e / 'structures' / 'sequences.ckfu'],
        'combined (A+B+S)': [e / 'arith.ckfu', e / 'corpus_b.ckfu', e / 'structures' / 'sequences.ckfu'],
    }


# ------------------------------------------------------------------ measurement
def measured(cmd, cwd=None):
    code = ("import resource,subprocess,time,sys,json;t=time.perf_counter();p=subprocess.run(sys.argv[1:],capture_output=True,text=True);"
            "print(json.dumps({'wall':time.perf_counter()-t,'rss_kb':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,'rc':p.returncode,'out':p.stdout,'err':p.stderr}))")
    p = subprocess.run([sys.executable, '-c', code] + cmd, capture_output=True, text=True, cwd=cwd)
    return json.loads(p.stdout)


def lean_signature(src, names, tmp):
    """Elaborate `src` plus #check lines; return (timing/rss, {name: type}, {name: axioms})."""
    f = Path(tmp) / 'sig.lean'
    f.write_text(src + "\n" + "".join(f"#check @{n}\n" for n in names), encoding='utf8')
    m = measured([LEAN, str(f)])
    types, cur = {}, None
    axioms = {}
    for line in m['out'].splitlines():
        a = re.match(r"'(\S+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])", line)
        if a: axioms[a.group(1)] = sorted(x.strip() for x in (a.group(2) or '').split(',') if x.strip()); cur = None; continue
        t = re.match(r"(phat_\S+) : (.*)", line)
        if t: cur = t.group(1); types[cur] = t.group(2)
        elif cur and line.startswith(' '): types[cur] += ' ' + line.strip()
    return m, types, axioms


def verify_time(src, tmp, runs=3):
    f = Path(tmp) / 'time.lean'; f.write_text(src, encoding='utf8')
    ms = [measured([LEAN, str(f)]) for _ in range(runs)]
    return {'rc': ms[0]['rc'], 'wall_s_median': round(statistics.median(m['wall'] for m in ms), 3),
            'wall_s_runs': [round(m['wall'], 3) for m in ms], 'peak_rss_mb': round(max(m['rss_kb'] for m in ms) / 1024, 1)}


def reconstruct_time(ckfu_text, tmp, runs=3):
    f = Path(tmp) / 'recon.ckfu'; f.write_text(ckfu_text, encoding='utf8')
    code = ("import sys,time,json,resource;sys.path.insert(0,sys.argv[1]);t=time.perf_counter();from phat import ckfu,emit;"
            "c=ckfu.load([sys.argv[2]]);s=emit.emit_positive(c,'');w=time.perf_counter()-t;print(json.dumps({'wall':w,'rss_kb':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'chars':len(s)}))")
    base = ("import sys,time,json,resource;sys.path.insert(0,sys.argv[1]);t=time.perf_counter();from phat import ckfu,emit;"
            "print(json.dumps({'wall':time.perf_counter()-t,'rss_kb':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))")
    rs = [json.loads(subprocess.run([sys.executable, '-c', code, str(ROOT), str(f)], capture_output=True, text=True).stdout) for _ in range(runs)]
    b = json.loads(subprocess.run([sys.executable, '-c', base, str(ROOT)], capture_output=True, text=True).stdout)
    return {'wall_s_median': round(statistics.median(r['wall'] for r in rs), 3), 'peak_rss_mb': round(max(r['rss_kb'] for r in rs) / 1024, 1),
            'interpreter_import_only_s': round(b['wall'], 3), 'interpreter_import_only_rss_mb': round(b['rss_kb'] / 1024, 1)}


def sizes(art, prelude_len, prelude_z, prelude_x, extra=0, extra_z=0, extra_x=0):
    return {'artifact_bytes': B(art), 'artifact_zlib9': Z(art), 'artifact_xz': X(art),
            'total_bytes': B(art) + prelude_len + extra, 'total_zlib9': Z(art) + prelude_z + extra_z, 'total_xz': X(art) + prelude_x + extra_x}


def run_corpus(name, C_text, X_corpus, prelude, tmp, do_lean=True, lean_runs=3):
    """C_text is the hand-written PHAT source. X_corpus is its decoded corpus. Returns one result row."""
    dec_files = [rd(ROOT / 'phat' / f) for f in DECODER]
    dec_b, dec_z, dec_x = sum(B(s) for s in dec_files), sum(Z(s) for s in dec_files), sum(X(s) for s in dec_files)
    enc_files = dec_files + [rd(ROOT / 'phat' / f) for f in ENCODER_EXTRA] + [rd(ROOT / 'phat' / 'ckfu.py')]
    pre_b, pre_z, pre_x = B(prelude), Z(prelude), X(prelude)
    explicit = ckfu.expand(X_corpus)
    D_text = ckfu.encode(ckfu.Corpus().load_text(explicit, 'explicit'))
    Cc = ckfu.Corpus().load_text(C_text, 'C'); Dc = ckfu.Corpus().load_text(D_text, 'D')
    A_src, B_src = lean_A(X_corpus, prelude), lean_B(X_corpus, prelude)
    emit_C, _ = phat_lean(C_text, prelude); emit_D, _ = phat_lean(D_text, prelude)
    row = {'corpus': name, 'objects': len(X_corpus.objects), 'relations': len(X_corpus.relations),
           'python_equivalence': {'C_vs_X': equiv.diff(X_corpus, Cc), 'D_vs_X': equiv.diff(X_corpus, Dc), 'D_idempotent': ckfu.encode(Dc) == D_text},
           'sizes': {'A_explicit_lean': sizes(A_src, 0, 0, 0),
                     'B_optimized_lean': sizes(B_src, 0, 0, 0),
                     'C_manual_phat': sizes(C_text, pre_b, pre_z, pre_x, dec_b, dec_z, dec_x),
                     'D_auto_phat': sizes(D_text, pre_b, pre_z, pre_x, dec_b, dec_z, dec_x)},
           'infrastructure': {'prelude_bytes': pre_b, 'decoder_source_bytes': dec_b, 'decoder_source_zlib9': dec_z,
                              'authoring_tooling_extra_bytes': sum(B(s) for s in enc_files) - dec_b,
                              'note': 'Lean variants A and B embed their prelude in the artifact; PHAT totals add prelude and decoder source. The Python interpreter and the Lean toolchain are not counted for any variant.'}}
    # A and B artifacts already contain the prelude; make totals comparable by stating it once
    for k in ('A_explicit_lean', 'B_optimized_lean'): row['sizes'][k]['includes_prelude'] = True
    row['reconstruction'] = {'C_manual_phat': reconstruct_time(C_text, tmp, 3), 'D_auto_phat': reconstruct_time(D_text, tmp, 3)}
    blocks = lambda t: sorted(b for b in re.split(r'\n(?=-- object |-- relation |theorem )', t) if b.startswith(('-- object', '-- relation')) or b.startswith('theorem'))
    row['emitted_lean_same_declarations_C_and_D'] = (blocks(emit_C) == blocks(emit_D))
    row['emitted_lean_byte_identical_C_and_D'] = (emit_C == emit_D)
    if do_lean:
        names = inventory(X_corpus)
        sigs = {}
        for lab, src in (('A', A_src), ('B', B_src), ('C', emit_C), ('D', emit_D)):
            m, types, axioms = lean_signature(src, names, tmp)
            sigs[lab] = (m, types, axioms)
        ref_t, ref_a = sigs['A'][1], sigs['A'][2]
        row['lean_equivalence'] = {'inventory_names': len(names), 'A_rc': sigs['A'][0]['rc'],
            **{f"{l}_rc": sigs[l][0]['rc'] for l in 'BCD'},
            **{f"{l}_same_inventory_types_axioms_as_A": (set(sigs[l][1]) >= set(names) and all(sigs[l][1].get(n) == ref_t.get(n) for n in names)
                                                         and all(sigs[l][2].get(n) == ref_a.get(n) for n in names)) for l in 'BCD'},
            'A_types_found': len(ref_t), 'axioms_used': sorted({a for v in ref_a.values() for a in v})}
        row['verification'] = {'A_explicit_lean': verify_time(A_src, tmp, lean_runs), 'B_optimized_lean': verify_time(B_src, tmp, lean_runs),
                               'C_D_phat_emitted_lean': verify_time(emit_C, tmp, lean_runs)}
    return row


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(ROOT / 'results' / 'benchmark-v02.json'))
    ap.add_argument('--synth', default='10,100,1000,10000'); ap.add_argument('--synth-sizes-only', default='100000')
    ap.add_argument('--no-lean', action='store_true'); ap.add_argument('--runs', type=int, default=3)
    a = ap.parse_args(argv)
    prelude = rd(PRELUDE_PATH); res = {'toolchain': rd(ROOT / 'lean' / 'lean-toolchain').strip(), 'rows': []}
    try: res['lean_version'] = subprocess.run([LEAN, '--version'], capture_output=True, text=True).stdout.strip()
    except Exception as e: res['lean_version'] = f'unavailable: {e}'; a.no_lean = True
    ck = lambda: Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf8')   # checkpoint after every row
    with tempfile.TemporaryDirectory() as tmp:
        for name, files in corpus_defs().items():
            texts = [rd(p) for p in files]; Ct = "\n".join(texts)
            Xc = ckfu.load([str(p) for p in files])
            print('corpus', name, len(Xc.objects), file=sys.stderr); res['rows'].append(run_corpus(name, Ct, Xc, prelude, tmp, not a.no_lean, a.runs)); ck()
        for n in [int(x) for x in a.synth.split(',') if x]:
            Ct = synth_text(n); Xc = ckfu.Corpus().load_text(Ct, 'synth')
            print('synth', n, file=sys.stderr); res['rows'].append(run_corpus(f'synthetic squares N={n}', Ct, Xc, prelude, tmp, not a.no_lean, a.runs)); ck()
        for n in [int(x) for x in a.synth_sizes_only.split(',') if x]:
            Ct = synth_text(n); Xc = ckfu.Corpus().load_text(Ct, 'synth')
            print('synth sizes only', n, file=sys.stderr); res['rows'].append(run_corpus(f'synthetic squares N={n} (sizes only, Lean not run)', Ct, Xc, prelude, tmp, False, 1)); ck()
    Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf8'); print('wrote', a.out)


if __name__ == '__main__': main()
