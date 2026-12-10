#!/usr/bin/env python3
"""fanout_bench.py OUT N CONFIG... : partition fan-out experiment (see PREREG-FANOUT.md). CONFIG = label:root:psize:variant (variant base|C2m|C2g).
Same targets and retrieval algorithm on every store; configurations interleaved per target; one untimed warm-up pass; 3 timed repeats."""
import sys, os, json, time, random, statistics, hashlib
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scale-100m', 'harness'); sys.path.insert(0, H)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import store, wl, closure_bench as cb, candidates as C
out, n = sys.argv[1], int(sys.argv[2]); cfgs = [c.split(':') for c in sys.argv[3:]]; REPEATS = 3
w = wl.W('new10', 1, True); rng = random.Random(11); pool = []
for _ in range(800):
    L = rng.randint(1, 12); m = rng.randint(2, max(2, (n - 1) // 64 - 1)); o = 64 * m + L
    if o < n and w.kind(o) == 3: pool.append((o, len(cb.oracle_closure(w, o))))
bins = {}
for S_ in (10, 100, 1000, 10000):
    c = [x for x in pool if S_ / 2 <= x[1] <= S_ * 2]; rng.shuffle(c); bins[S_] = c[:16]
targets = [(S_, o, sz) for S_, tg in bins.items() for o, sz in tg]
oracle = {o: cb.oracle_closure(w, o) for _, o, _ in targets}; ohash = {}
for _, o, _ in targets:
    ho = hashlib.sha256()
    for x in sorted(oracle[o] | {o}):
        r = w.record(x); ho.update(((wl.lean_def(w, r[1]) if r[0] == 0 else wl.lean_obj(x, r, w.record)) + "\n").encode())
    ohash[o] = ho.hexdigest()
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
    h = hashlib.sha256(); get = S.get
    for x in sorted(got | {o}):
        r = get(x)
        if r[0] == 0:
            d = S.deps(x, 1); line = f"def d{r[1]} (x : Nat) : Nat := " + (f"d{get(d[0][0])[1]} x + {r[2]}" if d else f"x + {r[2]}")
        else: line = wl.lean_obj(x, r, get)
        h.update((line + "\n").encode())
    return h.hexdigest()
files = {c[0]: [f"{c[1]}/{f}" for f in os.listdir(c[1]) if f.endswith(('.db', '.db-wal', '.db-shm'))] + [f"{c[1]}/csr/{f}" for f in os.listdir(c[1] + '/csr')] for c in cfgs}
rows = []; exact = {lab: True for lab in [c[0] for c in cfgs]}
for rep in range(-1, REPEATS):
    for S_, o, sz in targets:
        for lab, root, ps, var in cfgs:
            store.PSIZE = int(ps); cb.evict(files[lab]); S = (PS if var == 'base' else C.VARIANTS[var])(root, 'new10', 1); i0 = io(); c0 = time.process_time()
            if var == 'base': got, m = run(S, o, int(ps))
            else:
                w0 = time.perf_counter(); got = S.closure(o); m = dict(wall_ms=(time.perf_counter() - w0) * 1000, queries=0, partitions=0, q_first_ms=0, q_rest_ms=0)
            i1 = io(); m['cpu_ms'] = (time.process_time() - c0) * 1000
            ok = (got == oracle[o]) and (recon(S, o, got) == ohash[o]); exact[lab] &= ok; S.close()
            if rep >= 0:
                m.update(config=lab, rep=rep, bin=S_, target=o, closure=sz, open_ms=getattr(S, 't_open', 0) * 1000, opens=getattr(S, 'n_open', 0), read_bytes=i1['read_bytes'] - i0['read_bytes'], syscr=i1['syscr'] - i0['syscr'], exact=ok); rows.append(m)
    print('rep', rep, 'done', time.strftime('%T'), flush=True)
json.dump(dict(n=n, configs=[c[0] for c in cfgs], all_exact=exact, rows=rows), open(out, 'w'), indent=1)
print(json.dumps(exact))
