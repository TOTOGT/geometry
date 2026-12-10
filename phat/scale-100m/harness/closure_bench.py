#!/usr/bin/env python3
"""closure_bench.py ROOT WORKLOAD N --tower [--lean] [--per-bin K]
Does the cost of fetching a theorem's dependency closure depend on the size of the whole corpus?
Targets are programme nodes (level L=1..9, closure ~ 3^L, dependencies drawn uniformly from ALL earlier history, so they are
spread over every partition). Targets are binned by their true closure size into 10 / 100 / 1,000 / 10,000 (x0.5..x2).
Cold = page cache for every store file evicted (posix_fadvise DONTNEED) + new connections (empty SQLite cache) before each target.
Warm = same connections, repeated. Closure sets are compared with the generator oracle (independent pure function)."""
import sys, os, json, time, hashlib, random, argparse, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store, wl
from store import rss_mb, PSIZE

def evict(paths):
    for p in paths:
        try:
            fd = os.open(p, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
        except OSError: pass
def io_read_bytes():
    for l in open('/proc/self/io'):
        if l.startswith('read_bytes'): return int(l.split()[1])
def oracle_closure(w, t):
    seen = {t}; st = [t]
    while st:
        x = st.pop()
        for d, c in w.edges(x):
            if d not in seen: seen.add(d); st.append(d)
    seen.discard(t); return seen

def build_lean(root, wname, n, tower, SH=10000):
    """L side: shard text files + byte-offset index (oid -> shard, off, len). Same lines as the oracle emission."""
    w = wl.W(wname, 1, tower); os.makedirs(root + '/lean', exist_ok=True); t = time.perf_counter()
    for p in range((n + PSIZE - 1) // PSIZE):
        cx = store.connect(f"{root}/lidx{p}.db"); cx.execute("CREATE TABLE IF NOT EXISTS lidx(oid INTEGER PRIMARY KEY, off INT, len INT)")
        if cx.execute("SELECT COUNT(*) FROM lidx").fetchone()[0] >= min(n, (p + 1) * PSIZE) - p * PSIZE: cx.close(); continue
        cx.execute("DELETE FROM lidx")
        for s in range(p * PSIZE // SH, min(n, (p + 1) * PSIZE) // SH + (1 if min(n, (p + 1) * PSIZE) % SH else 0)):
            lo, hi = s * SH, min(n, (s + 1) * SH); off = 0; rows = []
            with open(f"{root}/lean/s{s}.lean", 'wb') as f:
                for o in range(lo, hi):
                    r = w.record(o); b = ((wl.lean_def(w, r[1]) if r[0] == 0 else wl.lean_obj(o, r, w.record)) + "\n").encode()
                    f.write(b); rows.append((o, off, len(b))); off += len(b)
            cx.execute("BEGIN"); cx.executemany("INSERT INTO lidx VALUES(?,?,?)", rows); cx.execute("COMMIT")
        cx.execute("PRAGMA wal_checkpoint(TRUNCATE)"); cx.close()
    return round(time.perf_counter() - t, 1)

def lean_fetch(root, cxs, o, SH=10000):
    p = o // PSIZE
    if p not in cxs: cxs[p] = store.connect(f"{root}/lidx{p}.db")
    off, ln = cxs[p].execute("SELECT off,len FROM lidx WHERE oid=?", (o,)).fetchone()
    with open(f"{root}/lean/s{o // SH}.lean", 'rb') as f: f.seek(off); return f.read(ln)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('wl'); ap.add_argument('n', type=int); ap.add_argument('--tower', action='store_true')
    ap.add_argument('--lean', action='store_true'); ap.add_argument('--per-bin', type=int, default=8); ap.add_argument('--out', default=None); ap.add_argument('--pool', type=int, default=400)
    a = ap.parse_args(); n = a.n; w = wl.W(a.wl, 1, a.tower); rng = random.Random(11)
    res = {'root': a.root, 'wl': a.wl, 'n': n, 'tower': a.tower, 'db_files': sorted(f for f in os.listdir(a.root) if f.endswith('.db') and f.startswith('p'))}
    paths = [f"{a.root}/{f}" for f in os.listdir(a.root) if f.endswith(('.db', '.db-wal', '.db-shm'))]
    if a.lean: res['lean_build_s'] = build_lean(a.root, a.wl, n, a.tower)
    # candidate pool across levels, closure sizes from the oracle
    pool = []
    for _ in range(a.pool):
        L = rng.randint(1, 12); m = rng.randint(2, max(2, (n - 1) // 64 - 1)); o = 64 * m + L
        if o < n and w.kind(o) == 3: pool.append((o, len(oracle_closure(w, o))))
    bins = {}
    for S_ in (10, 100, 1000, 10000):
        c = [x for x in pool if S_ / 2 <= x[1] <= S_ * 2]; rng.shuffle(c); bins[S_] = c[:a.per_bin]
    res['pool_closure_sizes'] = sorted(x[1] for x in pool)[::max(1, len(pool) // 40)]
    res['bins'] = []
    for S_, tg in bins.items():
        row = {'target_size': S_, 'targets': []}
        for o, sz in tg:
            ref = oracle_closure(w, o); t = {'oid': o, 'closure_size': sz}
            evict(paths); S = store.Store(a.root, a.wl, 1); r0 = io_read_bytes(); t0 = time.perf_counter(); got = S.closure(o); t['cold_closure_ms'] = round((time.perf_counter() - t0) * 1000, 3)
            t['cold_read_bytes'] = io_read_bytes() - r0; t['set_equals_oracle'] = (got == ref)
            ws = []
            for _ in range(3): t0 = time.perf_counter(); S.closure(o); ws.append((time.perf_counter() - t0) * 1000)
            t['warm_closure_ms'] = round(min(ws), 3)
            # reconstruction of the closure (+ the target) as Lean text from canonical rows, in dependency order (oid order is a topological order)
            ids = sorted(got | {o}); t0 = time.perf_counter(); h = hashlib.sha256(); cache = {}
            for x in ids:
                r = S.get(x); cache[x] = r
                line = None
                if r[0] == 0:
                    ps = S.deps(x, 1); line = f"def d{r[1]} (x : Nat) : Nat := " + (f"d{S.get(ps[0][0])[1]} x + {r[2]}" if ps else f"x + {r[2]}")
                else: line = wl.lean_obj(x, r, S.get)
                h.update((line + "\n").encode())
            t['warm_reconstruct_ms'] = round((time.perf_counter() - t0) * 1000, 3); ho = hashlib.sha256()
            for x in ids:
                r = w.record(x); ho.update(((wl.lean_def(w, r[1]) if r[0] == 0 else wl.lean_obj(x, r, w.record)) + "\n").encode())
            t['reconstruct_byte_identical'] = h.hexdigest() == ho.hexdigest()
            if a.lean:
                evict(paths + [f"{a.root}/lean/{f}" for f in os.listdir(a.root + '/lean')]); S2 = store.Store(a.root, a.wl, 1); cxs = {}
                r0 = io_read_bytes(); t0 = time.perf_counter(); got2 = S2.closure(o); hl = hashlib.sha256()
                for x in sorted(got2 | {o}): hl.update(lean_fetch(a.root, cxs, x))
                t['L_cold_total_ms'] = round((time.perf_counter() - t0) * 1000, 3); t['L_cold_read_bytes'] = io_read_bytes() - r0; t['L_identical'] = hl.hexdigest() == ho.hexdigest()
                t0 = time.perf_counter(); hl = hashlib.sha256()
                for x in sorted(S2.closure(o) | {o}): hl.update(lean_fetch(a.root, cxs, x))
                t['L_warm_total_ms'] = round((time.perf_counter() - t0) * 1000, 3)
            row['targets'].append(t); S.close()
        res['bins'].append(row)
    res['peak_rss_mb'] = round(rss_mb(), 1)
    def med(xs): return round(statistics.median(xs), 3) if xs else None
    res['summary'] = [{'target_size': r['target_size'], 'n_targets': len(r['targets']), 'median_closure': med([t['closure_size'] for t in r['targets']]),
        'cold_ms_median': med([t['cold_closure_ms'] for t in r['targets']]), 'warm_ms_median': med([t['warm_closure_ms'] for t in r['targets']]),
        'cold_read_bytes_median': med([t['cold_read_bytes'] for t in r['targets']]), 'reconstruct_ms_median': med([t['warm_reconstruct_ms'] for t in r['targets']]),
        'L_cold_ms_median': med([t.get('L_cold_total_ms') for t in r['targets'] if 'L_cold_total_ms' in t]),
        'all_sets_equal_oracle': all(t['set_equals_oracle'] for t in r['targets']), 'all_reconstructions_identical': all(t['reconstruct_byte_identical'] for t in r['targets'])} for r in res['bins']]
    print(json.dumps(res['summary'], indent=1))
    if a.out: json.dump(res, open(a.out, 'w'), indent=1)
if __name__ == '__main__': main()
