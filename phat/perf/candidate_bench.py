#!/usr/bin/env python3
"""candidate_bench.py ROOT N OUT [--repeats R] : same targets as the frozen benchmark; variants interleaved per target; one untimed warm-up pass.
Checks: closure equals the generator oracle, and the reconstruction hash (baseline row access over the candidate's closure) equals the oracle's."""
import sys, os, json, time, random, statistics, hashlib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candidates, store, wl, closure_bench as cb
ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('n', type=int); ap.add_argument('out'); ap.add_argument('--repeats', type=int, default=3)
ap.add_argument('--variants', default=None); ap.add_argument('--per-bin', type=int, default=8); ap.add_argument('--pool', type=int, default=400); a = ap.parse_args()
if a.variants: candidates.VARIANTS = {k: v for k, v in candidates.VARIANTS.items() if k in a.variants.split(',')}
n = a.n; w = wl.W('new10', 1, True); rng = random.Random(11)
paths = [f"{a.root}/{f}" for f in os.listdir(a.root) if f.endswith(('.db', '.db-wal', '.db-shm'))]
if os.path.isdir(a.root + '/csr'): paths += [f"{a.root}/csr/{f}" for f in os.listdir(a.root + '/csr')]
pool = []
for _ in range(a.pool):
    L = rng.randint(1, 12); m = rng.randint(2, max(2, (n - 1) // 64 - 1)); o = 64 * m + L
    if o < n and w.kind(o) == 3: pool.append((o, len(cb.oracle_closure(w, o))))
bins = {}
for S_ in (10, 100, 1000, 10000):
    c = [x for x in pool if S_ / 2 <= x[1] <= S_ * 2]; rng.shuffle(c); bins[S_] = c[:a.per_bin]
targets = [(S_, o, sz) for S_, tg in bins.items() for o, sz in tg]
oracle = {}; ohash = {}
for S_, o, sz in targets:
    ref = cb.oracle_closure(w, o); oracle[o] = ref; ho = hashlib.sha256()
    for x in sorted(ref | {o}):
        r = w.record(x); ho.update(((wl.lean_def(w, r[1]) if r[0] == 0 else wl.lean_obj(x, r, w.record)) + "\n").encode())
    ohash[o] = ho.hexdigest()
def recon(S, o, got):
    h = hashlib.sha256(); get = S.get
    for x in sorted(got | {o}):
        r = get(x)
        if r[0] == 0:
            ps = S.deps(x, 1); line = f"def d{r[1]} (x : Nat) : Nat := " + (f"d{get(ps[0][0])[1]} x + {r[2]}" if ps else f"x + {r[2]}")
        else: line = wl.lean_obj(x, r, get)
        h.update((line + "\n").encode())
    return h.hexdigest()
rows = []; ok = {k: True for k in candidates.VARIANTS}
for rep in range(-1, a.repeats):
    for S_, o, sz in targets:
        for name, cls in candidates.VARIANTS.items():
            cb.evict(paths); S = cls(a.root, 'new10', 1); t0 = time.perf_counter(); got = S.closure(o); dt = (time.perf_counter() - t0) * 1000
            if rep == 0 or True:
                good = (got == oracle[o]) and (recon(S, o, got) == ohash[o]); ok[name] &= good
            S.close()
            if rep >= 0: rows.append(dict(rep=rep, variant=name, bin=S_, target=o, closure=sz, cold_ms=round(dt, 3), exact=good))
    print('rep', rep, 'done', flush=True)
summ = {}
for name in candidates.VARIANTS:
    summ[name] = {str(S_): round(statistics.median([r['cold_ms'] for r in rows if r['variant'] == name and r['bin'] == S_]), 3) for S_ in bins}
json.dump(dict(root=a.root, n=n, all_exact=ok, summary_cold_ms_median=summ, rows=rows), open(a.out, 'w'), indent=1)
print(json.dumps(dict(all_exact=ok, cold_ms_median=summ)))
