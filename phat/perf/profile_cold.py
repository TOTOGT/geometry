#!/usr/bin/env python3
"""profile_cold.py ROOT N OUT [--repeats R] [--per-bin K] : instrumented cold dependency retrieval (read-only).
Targets: same pool and seed as phat/scale-100m/harness/closure_bench.py. Imports the frozen harness; modifies nothing."""
import sys, os, json, time, random, statistics, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scale-100m', 'harness'))
import store, wl, closure_bench as cb
from store import PSIZE
ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('n', type=int); ap.add_argument('out'); ap.add_argument('--repeats', type=int, default=1)
ap.add_argument('--per-bin', type=int, default=8); ap.add_argument('--pool', type=int, default=400); a = ap.parse_args()
n = a.n; w = wl.W('new10', 1, True); rng = random.Random(11)
paths = [f"{a.root}/{f}" for f in os.listdir(a.root) if f.endswith(('.db', '.db-wal', '.db-shm'))]
pool = []
for _ in range(a.pool):
    L = rng.randint(1, 12); m = rng.randint(2, max(2, (n - 1) // 64 - 1)); o = 64 * m + L
    if o < n and w.kind(o) == 3: pool.append((o, len(cb.oracle_closure(w, o))))
bins = {}
for S_ in (10, 100, 1000, 10000):
    c = [x for x in pool if S_ / 2 <= x[1] <= S_ * 2]; rng.shuffle(c); bins[S_] = c[:a.per_bin]
def io():
    d = {}
    for l in open('/proc/self/io'):
        k, v = l.split(':'); d[k] = int(v)
    return d
class PS(store.Store):
    def __init__(self, *x, **k): super().__init__(*x, **k); self.t_open = 0.0; self.n_open = 0
    def db(self, p):
        if p not in self.cx:
            t = time.perf_counter(); c = super().db(p); self.t_open += time.perf_counter() - t; self.n_open += 1; return c
        return super().db(p)
def profiled(S, oid):
    seen = {oid}; fr = [oid]; q_first = 0.0; q_rest = 0.0; nq = 0; parts_seen = set(); t_trav = 0.0
    wall0 = time.perf_counter()
    while fr:
        nxt = []
        for x in fr:
            p = x // PSIZE; cxn = S.db(p); t = time.perf_counter()
            rows = cxn.execute("SELECT dst,cls FROM edges WHERE src=?", (x,)).fetchall(); dt = time.perf_counter() - t; nq += 1
            if p in parts_seen: q_rest += dt
            else: q_first += dt; parts_seen.add(p)
            t = time.perf_counter()
            for d, c in rows:
                if c & 7 and d not in seen: seen.add(d); nxt.append(d)
            t_trav += time.perf_counter() - t
        fr = nxt
    seen.discard(oid); return seen, dict(wall_ms=(time.perf_counter() - wall0) * 1000, queries=nq, distinct_partitions=len(parts_seen),
        q_first_ms=q_first * 1000, q_rest_ms=q_rest * 1000, traversal_py_ms=t_trav * 1000)
res = {'root': a.root, 'n': n, 'repeats': []}
for rep in range(a.repeats):
    rows = []
    for S_, tg in bins.items():
        for o, sz in tg:
            ref = cb.oracle_closure(w, o); cb.evict(paths); S = PS(a.root, 'new10', 1); i0 = io(); c0 = time.process_time()
            got, m = profiled(S, o); i1 = io(); m['cpu_ms'] = (time.process_time() - c0) * 1000
            m.update(open_ms=S.t_open * 1000, opens=S.n_open, read_bytes=i1['read_bytes'] - i0['read_bytes'], syscr=i1['syscr'] - i0['syscr'], rchar=i1['rchar'] - i0['rchar'],
                     target=o, bin=S_, closure=sz, oracle_ok=(got == ref)); rows.append(m); S.close()
    res['repeats'].append(rows)
    med = {}
    for S_ in bins:
        r = [x for x in rows if x['bin'] == S_]
        med[S_] = {k: round(statistics.median([x[k] for x in r]), 3) for k in ('wall_ms', 'cpu_ms', 'open_ms', 'q_first_ms', 'q_rest_ms', 'traversal_py_ms', 'distinct_partitions', 'opens', 'queries', 'read_bytes', 'syscr')}
    print('repeat', rep, json.dumps(med), flush=True)
json.dump(res, open(a.out, 'w'), indent=1)
