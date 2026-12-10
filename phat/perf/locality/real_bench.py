#!/usr/bin/env python3
"""fanout_bench.py OUT N CONFIG... : partition fan-out experiment (see PREREG-FANOUT.md). CONFIG = label:root:psize:variant (variant base|C2m|C2g).
Same targets and retrieval algorithm on every store; configurations interleaved per target; one untimed warm-up pass; 3 timed repeats."""
import sys, os, json, time, random, statistics, hashlib
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scale-100m', 'harness'); sys.path.insert(0, H)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import store, closure_bench as cb, candidates as C
out, n = sys.argv[1], int(sys.argv[2]); cfgs = [c.split(':') for c in sys.argv[3:]]; REPEATS = 3
TSV = os.environ['REAL_TSV']; deps = []; recs = []
for l in open(TSV):
    if l[0] == '#': continue
    i, k, m, ds = l.rstrip('\n').split('\t'); recs.append((int(k), int(m), int(i) % 97, 0, 0, 0)); deps.append([int(x.split(':')[0]) for x in ds.split(',')] if ds else [])
n = len(deps)
def clos(o):
    seen = {o}; st = [o]
    while st:
        x = st.pop()
        for d in deps[x]:
            if d not in seen: seen.add(d); st.append(d)
    seen.discard(o); return seen
rng = random.Random(11); pool = []
for o in rng.sample(range(n), 4000):
    c = clos(o)
    if len(c) >= 5: pool.append((o, len(c)))
bins = {}
for S_ in (10, 100, 1000, 3000):
    c = [x for x in pool if S_ / 2 <= x[1] <= S_ * 2]; rng.shuffle(c)
    if len(c) >= 16: bins[S_] = c[:16]
    else: print('bin', S_, 'only', len(c), 'targets: skipped')
targets = [(S_, o, sz) for S_, tg in bins.items() for o, sz in tg]
oracle = {o: clos(o) for _, o, _ in targets}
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
def run(S, o, psize):
    seen = {o}; fr = [o]; qf = qr = 0.0; nq = 0; ps = set(); w0 = time.perf_counter()
    while fr:
        nxt = []
        for x in fr:
            p = x // psize; cx = S.db(p); t = time.perf_counter(); rows = cx.execute("SELECT dst,cls FROM edges WHERE src=?", (x,)).fetchall(); dt = time.perf_counter() - t; nq += 1
            if p in ps: qr += dt
            else: qf += dt; ps.add(p)
            for d, c in rows:
                if c & 7 and d not in seen: seen.add(d); nxt.append(d)
        fr = nxt
    seen.discard(o); return seen, dict(wall_ms=(time.perf_counter() - w0) * 1000, queries=nq, partitions=len(ps), q_first_ms=qf * 1000, q_rest_ms=qr * 1000)
def recon(S, o, got):
    return all(tuple(S.get(x)) == recs[x] for x in sorted(got | {o}))
files = {c[0]: [f"{c[1]}/{f}" for f in os.listdir(c[1]) if f.endswith(('.db', '.db-wal', '.db-shm'))] + [f"{c[1]}/csr/{f}" for f in os.listdir(c[1] + '/csr')] for c in cfgs}
rows = []; exact = {lab: True for lab in [c[0] for c in cfgs]}
for rep in range(-1, REPEATS):
    for S_, o, sz in targets:
        for lab, root, ps, var in cfgs:
            store.PSIZE = int(ps); cb.evict(files[lab]); S = (PS if var == 'base' else C.VARIANTS[var])(root, 'real', 1); i0 = io(); c0 = time.process_time()
            if var == 'base': got, m = run(S, o, int(ps))
            else:
                w0 = time.perf_counter(); got = S.closure(o); m = dict(wall_ms=(time.perf_counter() - w0) * 1000, queries=0, partitions=0, q_first_ms=0, q_rest_ms=0)
            i1 = io(); m['cpu_ms'] = (time.process_time() - c0) * 1000
            ok = (got == oracle[o]) and recon(S, o, got); exact[lab] &= ok; S.close()
            if rep >= 0:
                m.update(config=lab, rep=rep, bin=S_, target=o, closure=sz, open_ms=getattr(S, 't_open', 0) * 1000, opens=getattr(S, 'n_open', 0), read_bytes=i1['read_bytes'] - i0['read_bytes'], syscr=i1['syscr'] - i0['syscr'], exact=ok); rows.append(m)
    print('rep', rep, 'done', time.strftime('%T'), flush=True)
json.dump(dict(n=n, configs=[c[0] for c in cfgs], all_exact=exact, rows=rows), open(out, 'w'), indent=1)
print(json.dumps(exact))
