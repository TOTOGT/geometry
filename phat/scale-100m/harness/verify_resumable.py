#!/usr/bin/env python3
"""verify_resumable.py ROOT WORKLOAD N --tower --ckpt DIR --out FILE
Same checks as verify.py (acyclic order certificate, dangling destinations, full fidelity against the generator oracle, byte-identical
reconstruction), executed per partition with a checkpoint file per partition, so a sandbox interruption loses at most one partition.
Reconstruction is hashed per partition (store text vs generator-oracle text); the whole is byte-identical iff every partition is.
This is a resumability wrapper only: the comparisons are those of verify.py (fidelity body copied unchanged in logic)."""
import sys, os, json, time, hashlib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store, wl, verify
from store import rss_mb, PSIZE

def part(S, w, n, p):
    t = time.perf_counter(); lo = p * PSIZE; hi = min(n, lo + PSIZE)
    out = {'p': p, 'lo': lo, 'hi': hi}
    out['acyclic_violations'] = S.db(p).execute("SELECT COUNT(*) FROM edges WHERE dst>=src").fetchone()[0]
    out['dangling'] = S.dangling(p)      # touches other partitions' connections (LRU may evict p), so take cx afterwards
    cx = S.db(p)
    bad = {'record': 0, 'chash': 0, 'edges': 0}; seen = 0
    it = cx.execute("SELECT oid,kind,k,a,v,c1,c2,chash FROM obj ORDER BY oid"); ei = cx.execute("SELECT src,dst,cls FROM edges ORDER BY src,dst"); pend = ei.fetchone()
    for row in it:
        o = row[0]; r = w.record(o); seen += 1
        if tuple(row[1:7]) != r: bad['record'] += 1
        if row[7] != wl.chash(r): bad['chash'] += 1
        es = []
        while pend is not None and pend[0] == o: es.append((pend[1], pend[2])); pend = ei.fetchone()
        if sorted(es) != sorted(w.edges(o, r)): bad['edges'] += 1
    if pend is not None: bad['edges'] += 1
    out['objects_checked'] = seen; out['expected'] = hi - lo; out['mismatches'] = bad
    out['fidelity_s'] = round(time.perf_counter() - t, 2)
    t2 = time.perf_counter(); a = hashlib.sha256(); b = hashlib.sha256(); nb = 0; cache = {}
    def get(x):
        r = cache.get(x)
        if r is None:
            if len(cache) > 200000: cache.clear()
            r = cache[x] = S.get(x)
        return r
    for o in range(lo, hi):
        r = get(o)
        if r[0] == 0:
            ps = S.deps(o, 1); line = f"def d{r[1]} (x : Nat) : Nat := " + (f"d{get(ps[0][0])[1]} x + {r[2]}" if ps else f"x + {r[2]}")
        else: line = wl.lean_obj(o, r, get)
        a.update(line.encode()); a.update(b"\n"); nb += len(line) + 1
    for o in range(lo, hi): b.update(verify.oracle_lean(w, o, w.record(o)).encode()); b.update(b"\n")
    out.update({'bytes': nb, 'store_sha256': a.hexdigest(), 'oracle_sha256': b.hexdigest(), 'byte_identical': a.hexdigest() == b.hexdigest(), 'reconstruct_s': round(time.perf_counter() - t2, 2)})
    out['peak_rss_mb'] = round(rss_mb(), 1); out['uptime_s_at_end'] = int(float(open('/proc/uptime').read().split()[0]))
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('wl'); ap.add_argument('n', type=int); ap.add_argument('--tower', action='store_true')
    ap.add_argument('--ckpt', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); os.makedirs(a.ckpt, exist_ok=True)
    S = store.Store(a.root, a.wl, 1); w = wl.W(a.wl, 1, a.tower); done = 0
    for p in S.parts:
        f = os.path.join(a.ckpt, f"part{p}.json")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        r = part(S, w, a.n, p); tmp = f + '.tmp'; json.dump(r, open(tmp, 'w')); os.replace(tmp, f); done += 1
        print(json.dumps({k: r[k] for k in ('p', 'objects_checked', 'mismatches', 'byte_identical', 'fidelity_s', 'reconstruct_s')}), flush=True)
    rs = [json.load(open(os.path.join(a.ckpt, f"part{p}.json"))) for p in S.parts]
    mm = {k: sum(r['mismatches'][k] for r in rs) for k in ('record', 'chash', 'edges')}
    agg = hashlib.sha256("".join(r['store_sha256'] for r in rs).encode()).hexdigest()
    res = {'root': a.root, 'wl': a.wl, 'tower': a.tower, 'n': a.n, 'counts': S.counts(), 'note': 'resumable per-partition verification; reconstruction digests are per partition (digest-of-digests below is NOT comparable with the single-stream sha256 of verify.py)', 'results': [
        {'check': 'acyclic_order_certificate_violations', 'value': sum(r['acyclic_violations'] for r in rs)},
        {'check': 'dangling_destinations', 'value': sum(r['dangling'] for r in rs)},
        {'check': 'fidelity', 'mode': 'full (per partition)', 'objects_checked': sum(r['objects_checked'] for r in rs), 'expected': a.n, 'mismatches': mm, 'seconds_sum_over_partitions_incl_interrupted_segments_excluded': round(sum(r['fidelity_s'] for r in rs), 1)},
        {'check': 'reconstruction', 'mode': 'per partition', 'objects': sum(r['expected'] for r in rs), 'bytes': sum(r['bytes'] for r in rs), 'partitions_byte_identical': sum(1 for r in rs if r['byte_identical']), 'partitions': len(rs), 'byte_identical': all(r['byte_identical'] for r in rs), 'digest_of_store_partition_digests': agg, 'reconstruct_s_sum': round(sum(r['reconstruct_s'] for r in rs), 1)}]}
    json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps(res['results'][2:]), flush=True)
