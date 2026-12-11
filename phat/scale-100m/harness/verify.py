#!/usr/bin/env python3
"""verify.py ROOT WORKLOAD N [--tower]: correctness checks on a built store. Raw JSON to stdout.
 fidelity   every stored record, chash and edge set equals the independent generator oracle (full scan; or sampled with --sample)
 reflex     reconstruction of Lean text from the stored canonical records, streamed, compared by sha256 with direct generator emission
 reftext    reference graph parsed back from rendered Lean text (separate code path from wl.edges and from the store)"""
import sys, os, re, json, time, hashlib, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store, wl
from store import rss_mb

def oracle_lean(w, o, r):
    return wl.lean_def(w, r[1]) if r[0] == 0 else wl.lean_obj(o, r, w.record)

def fidelity(S, w, n, sample=None):
    t = time.perf_counter(); bad = {'record': 0, 'chash': 0, 'edges': 0, 'missing': 0}; seen = 0
    oids = range(n) if sample is None else sorted(random.Random(7).sample(range(n), sample))
    rng = (0, n)
    if sample is None:
        for p in S.parts:
            cx = S.db(p); it = cx.execute("SELECT oid,kind,k,a,v,c1,c2,chash FROM obj ORDER BY oid"); ei = cx.execute("SELECT src,dst,cls FROM edges ORDER BY src,dst")
            pend = ei.fetchone()
            for row in it:
                o = row[0]; r = w.record(o); seen += 1
                if tuple(row[1:7]) != r: bad['record'] += 1
                if row[7] != wl.chash(r): bad['chash'] += 1
                es = []
                while pend is not None and pend[0] == o: es.append((pend[1], pend[2])); pend = ei.fetchone()
                if sorted(es) != sorted(w.edges(o, r)): bad['edges'] += 1
            if pend is not None: bad['edges'] += 1      # edge rows whose src is not an object
    else:
        for o in oids:
            seen += 1
            try: row = S.full(o)
            except store.MissingDependency: bad['missing'] += 1; continue
            r = w.record(o)
            if tuple(row[:6]) != r: bad['record'] += 1
            if row[6] != wl.chash(r): bad['chash'] += 1
            if sorted(S.deps(o)) != sorted(w.edges(o, r)): bad['edges'] += 1
    return {'check': 'fidelity', 'mode': 'full' if sample is None else f'sample {sample}', 'objects_checked': seen, 'expected': n, 'mismatches': bad, 'seconds': round(time.perf_counter() - t, 2), 'peak_rss_mb': round(rss_mb(), 1)}

def reconstruction(S, w, n, lo=0):
    t = time.perf_counter(); a = hashlib.sha256(); b = hashlib.sha256(); nb = 0
    cache = {}
    def get(x):
        r = cache.get(x)
        if r is None:
            if len(cache) > 200000: cache.clear()
            r = cache[x] = S.get(x)
        return r
    for o in range(lo, n):
        line = (S.render_cached(o, get)) if hasattr(S, 'render_cached') else None
        if line is None:
            r = get(o)
            if r[0] == 0:
                ps = S.deps(o, 1); line = f"def d{r[1]} (x : Nat) : Nat := " + (f"d{get(ps[0][0])[1]} x + {r[2]}" if ps else f"x + {r[2]}")
            else: line = wl.lean_obj(o, r, get)
        a.update(line.encode()); a.update(b"\n"); nb += len(line) + 1
    ts = time.perf_counter() - t
    for o in range(lo, n):
        r = w.record(o); b.update(oracle_lean(w, o, r).encode()); b.update(b"\n")
    return {'check': 'reconstruction', 'objects': n - lo, 'bytes': nb, 'store_sha256': a.hexdigest(), 'oracle_sha256': b.hexdigest(), 'byte_identical': a.hexdigest() == b.hexdigest(),
            'reconstruct_s': round(ts, 2), 'peak_rss_mb': round(rss_mb(), 1)}

DEF = re.compile(r'^def d(\d+) \(x : Nat\) : Nat := (?:d(\d+) x \+ \d+|x \+ \d+)$')
LEM = re.compile(r'^theorem n(\d+) : d(\d+) \d+ = \d+ := by decide$')
THM = re.compile(r'^theorem n(\d+) : (.*) := ⟨n(\d+), n(\d+)⟩$')
PRG = re.compile(r'^theorem n(\d+) : True := by ((?:have _ := n\d+; )*)trivial$')
def reftext(n, w, lo=0, hi=None):
    """independent reference graph: render every object to Lean text with the generator, then parse the TEXT back with regexes.
    Edges: logical = constants in the statement, proof = constants in the proof text. A `by decide` proof names nothing, so
    its proof dependency on the definition is not recoverable from text (recorded, not hidden)."""
    hi = hi or n; defoid = {}; lines = []
    for o in range(lo, hi):
        r = w.record(o); lines.append((o, oracle_lean(w, o, r)))
        if r[0] == 0: defoid[r[1]] = o
    edges = {}; unparsed = 0
    for o, l in lines:
        e = {}
        m = DEF.match(l)
        if m:
            if m.group(2) is not None: e[defoid[int(m.group(2))]] = 1 | 2        # body mentions parent: statement and unfolding
        elif LEM.match(l): e[defoid[int(LEM.match(l).group(2))]] = 1
        elif THM.match(l):
            m = THM.match(l); e[int(m.group(3))] = 2; e[int(m.group(4))] = 2
            for k in re.findall(r'd(\d+) ', m.group(2)): e[defoid[int(k)]] = e.get(defoid[int(k)], 0) | 1
        elif PRG.match(l):
            for c in re.findall(r'n(\d+); ', PRG.match(l).group(2)): e[int(c)] = 2
        else: unparsed += 1
        edges[o] = e
    return edges, unparsed

def compare_reftext(S, w, n, lo, hi):
    t = time.perf_counter(); ref, unparsed = reftext(n, w, 0, hi)      # definitions may precede lo: parse from 0 so def oids resolve
    only_store = only_ref = cls_text_gap = 0; dst_agree = 0; total = 0
    for o in range(lo, hi):
        st = dict(S.deps(o)); rf = ref[o]; total += len(st)
        only_store += len(set(st) - set(rf)); only_ref += len(set(rf) - set(st))
        for d in set(st) & set(rf):
            dst_agree += 1
            if st[d] != rf[d]: cls_text_gap += 1
    return {'check': 'reference_graph_from_text', 'range': [lo, hi], 'unparsed_lines': unparsed, 'store_edges': total, 'dst_agree': dst_agree,
            'edges_only_in_store': only_store, 'edges_only_in_reference': only_ref, 'edges_with_class_difference': cls_text_gap, 'seconds': round(time.perf_counter() - t, 2)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('wl'); ap.add_argument('n', type=int); ap.add_argument('--tower', action='store_true')
    ap.add_argument('--sample', type=int, default=None); ap.add_argument('--skip', default=''); ap.add_argument('--out', default=None)
    a = ap.parse_args(); S = store.Store(a.root, a.wl, 1); w = wl.W(a.wl, 1, a.tower); res = {'root': a.root, 'wl': a.wl, 'tower': a.tower, 'n': a.n, 'counts': S.counts(), 'results': []}
    res['results'].append({'check': 'acyclic_order_certificate_violations', 'value': S.check_acyclic_certificate()})
    res['results'].append({'check': 'dangling_destinations', 'value': S.dangling()})
    if 'fid' not in a.skip: res['results'].append(fidelity(S, w, a.n, a.sample)); print(json.dumps(res['results'][-1]), flush=True)
    if 'rec' not in a.skip: res['results'].append(reconstruction(S, w, a.n if a.sample is None else min(a.n, 1000000))); print(json.dumps(res['results'][-1]), flush=True)
    if 'ref' not in a.skip:
        for lo in (0, a.n // 2, max(0, a.n - 50000)): res['results'].append(compare_reftext(S, w, a.n, lo, min(a.n, lo + 50000))) if a.n <= 2000000 else None
        print(json.dumps(res['results'][-3:]), flush=True)
    if a.out: json.dump(res, open(a.out, 'w'), indent=1)
