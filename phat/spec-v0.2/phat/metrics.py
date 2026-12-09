"""Six research properties, measured independently. Status values: PASS / FAIL / NOT TESTED (never inferred)."""
import glob, json, os, random, re
from . import ckfu, expr, slu, pysem
from .ast import *
from .errors import PhatError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): return os.path.join(ROOT, *a)

def negative_results():
    out = []
    for f in sorted(glob.glob(P('examples', 'negative', '*.ckfu'))):
        exp = re.search(r"expected rejection (E_\w+)", __import__('pathlib').Path(f).read_text(encoding='utf8')).group(1)
        files = [P('examples', 'arith.ckfu'), f] if 'n09' in f else [f]
        try: ckfu.load(files); got = 'ACCEPTED'
        except PhatError as e: got = e.code
        out.append({'file': os.path.basename(f), 'expected': exp, 'got': got, 'ok': got == exp})
    return out

def canon_set(c): return sorted(c.sig(o) for o in c.objects.values())

def measure():
    A, B = P('examples', 'arith.ckfu'), P('examples', 'corpus_b.ckfu')
    c = ckfu.load([A]); cb = ckfu.load([A, B]); reg = c.reg
    neg = negative_results(); R = {}
    # --- validity: needs Lean ---
    ci = P('results', 'lean-ci.json')
    pys = [pysem.check(reg, o.canon) for o in c.objects.values()] + [pysem.check(reg, r.a) == pysem.check(reg, r.b) for r in c.relations.values() if r.level in ('definitional', 'proved_equivalence')]
    if os.path.exists(ci):
        j = json.load(open(ci)); ok = j.get('positive_ok')
        R['validity'] = {'status': 'PASS' if ok else 'FAIL', 'scope': f"Lean CI: {j.get('summary')}", 'detail': j}
    else:
        R['validity'] = {'status': 'NOT TESTED', 'scope': 'Lean elaboration/proof checking runs only in CI; results/lean-ci.json absent',
                         'local_python_arithmetic_sanity': f"{sum(pys)}/{len(pys)} closed statements/relations true under independent Python semantics (bounded sample for ∀); not a proof"}
    # --- fidelity: cross-dimension consistency (internal), plus detection of fidelity faults ---
    n_dim, n_ok = 0, 0
    for o in c.objects.values():
        for style, key in (('math', 'math'), ('lean', 'lean')):
            n_dim += 1
            a = expr.parse(o.texts[key], style)
            a = reg.resolve(a, o.ctxs) if style == 'math' else reg.lean_to_cid(reg.lean_raw(a), o.ctxs)
            n_ok += reg.to_lean(a) == reg.to_lean(o.canon)
        n_dim += 1; n_ok += slu.parse(o.texts['slu'], reg, o.ctxs) == o.canon
    fid_neg = [n for n in neg if n['file'].split('_')[0] in ('n04', 'n05', 'n11')]
    rng = random.Random(7); tampered = caught = 0
    for o in c.objects.values():                                   # tamper the decoded math text and re-decode
        for old, new in (('≥', '≤'), ('=', '<'), ('+', '·'), ('·', '+')):
            if old in o.texts['math']:
                tampered += 1
                try:
                    a = reg.resolve(expr.parse(o.texts['math'].replace(old, new, 1), 'math'), o.ctxs)
                    caught += reg.to_lean(a) != reg.to_lean(o.canon)
                except PhatError: caught += 1
    ok = n_ok == n_dim and all(n['ok'] for n in fid_neg) and caught == tampered
    R['fidelity'] = {'status': 'PASS' if ok else 'FAIL',
                     'scope': 'INTERNAL CONSISTENCY ONLY: agreement of SLU/math/Lean decodings with each other, and detection of injected inconsistencies. '
                              'Fidelity to the intended mathematics is NOT TESTED (no oracle for unrestricted natural-language meaning).',
                     'cross_dimension_agreement': f"{n_ok}/{n_dim}", 'fidelity_negative_controls': f"{sum(n['ok'] for n in fid_neg)}/{len(fid_neg)}",
                     'tamper_detection': f"{caught}/{tampered}"}
    # --- readability: no human study ---
    sl = [o.texts['slu'] for o in c.objects.values()]
    R['readability'] = {'status': 'NOT TESTED', 'scope': 'requires human readers; nothing here measures comprehension',
                        'proxies_not_evidence': {'objects_with_decodable_SLU': f"{len(sl)}/{len(c.objects)}", 'mean_SLU_words': round(sum(len(s.split()) for s in sl) / len(sl), 1),
                                                 'SLU_fragment': 'controlled and prefix-structured; known to read stiffly'}}
    # --- identity ---
    idn = [n for n in neg if n['file'].split('_')[0] in ('n01', 'n02', 'n03', 'n06', 'n07', 'n08', 'n09')]
    syms = reg.symbols; leans = [s.lean for s in syms.values()]
    uniq = len(set(syms)) == len(syms)
    pi_ok = {s.kind for s in syms.values() if s.name == 'π'} == {'const', 'fun1'} and len({s.cid for s in syms.values() if s.name == 'π'}) == 2
    lv = {r.id: r.level for r in c.relations.values()}
    R['identity'] = {'status': 'PASS' if (all(n['ok'] for n in idn) and uniq and pi_ok) else 'FAIL',
                     'scope': 'registry-level identity: unique canonical ids, context-dependent resolution, rejection of ambiguity/collision/mis-classified relations',
                     'identity_negative_controls': f"{sum(n['ok'] for n in idn)}/{len(idn)}", 'symbols': len(syms), 'pi_resolves_to_two_distinct_ids': pi_ok,
                     'relation_levels': lv,
                     'not_covered': 'identity of objects across independent libraries (e.g. Mathlib names) is NOT TESTED'}
    # --- composability ---
    shared = len(set(c.objects) & set(cb.objects))
    col = [n for n in neg if n['file'].startswith('n09')]
    R['composability'] = {'status': 'PASS' if (len(cb.objects) == len(c.objects) + 5 and col and col[0]['ok']) else 'FAIL',
                          'scope': 'two .ckfu corpora merge into one registry; identical redeclarations are idempotent; incompatible ones rejected',
                          'objects_A': len(c.objects), 'objects_A+B': len(cb.objects), 'idempotent_shared_symbols': 'dbl re-declared identically in B', 'collision_rejected': bool(col and col[0]['ok']),
                          'not_covered': 'composition with Lean/Mathlib libraries NOT TESTED (Euler phiSh-type collisions are not modelled here)'}
    # --- compressibility ---
    from .bench import bench
    b = bench()
    R['compressibility'] = {'status': 'PASS' if b['phat_total_bytes'] < b['lean_only_total_bytes'] else 'FAIL',
                            'scope': 'total bytes of compressed .ckfu + decoder source + prelude vs naive per-theorem Lean baseline (+ prelude), on the demo corpus',
                            'phat_total_bytes': b['phat_total_bytes'], 'lean_only_total_bytes': b['lean_only_total_bytes'],
                            'break_even_objects': b['scaling']['break_even_objects'], 'detail': 'see results/benchmark.json'}
    R['_negative_controls'] = neg
    return R
