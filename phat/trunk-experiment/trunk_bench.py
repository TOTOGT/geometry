#!/usr/bin/env python3
"""trunk_bench.py: Stage 1 harness for phat/trunk-prereg/04-PREREG-TRUNK.md (see AMENDMENTS.md for deviations).

Corpus: the frozen generator wl.W('new10', 1, tower=True) (phat/scale-100m/harness). Indexes are built from w.edges(); the
oracle is the generator itself (oracle_closure), an independent code path from every index under test.
Arms (all read-only mmap, same traversal; only layout and memo differ):
  G    one global compact index (C2g layout)                      P_<B>   per-trunk index, no memo (C2m layout, trunk = id range of B)
  GM_q global + memoized closures of the top-q percent most-referenced objects      GB_q  same memo as roaring bitmaps (if pyroaring)
  F_<B>_<q>  per-trunk index + shared seed table (same memo as GM_q)
Cold = posix_fadvise DONTNEED on the arm's files and fresh mmaps before every timed run; this does not reach host layers below the
guest page cache (see 03-BOTTLENECK-DIAGNOSIS.md), so the host state is recorded, not controlled.
Usage: trunk_bench.py OUTDIR [--n N] [--B 500000,666667,1000000,1333333,2000000] [--q 0.1,1] [--repeats 3] [--per-bin 16]"""
import sys, os, json, time, random, hashlib, struct, mmap, resource, argparse, platform, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scale-100m', 'harness'))
import wl
from closure_bench import oracle_closure
try:
    from pyroaring import BitMap
except Exception:
    BitMap = None

MUT_SEED = 20261211
U32 = struct.Struct('<I')

# ---------------------------------------------------------------- build
def build_global(w, N, d):
    os.makedirs(d, exist_ok=True)
    off = np.zeros(N + 1, dtype=np.uint64); buf = []; cnt = 0
    for o in range(N):
        for dd, c in sorted(w.edges(o)):
            assert dd < o, ("non-acyclic edge", o, dd)
            buf.append((dd << 3) | c); cnt += 1
        off[o + 1] = cnt
    dat = np.array(buf, dtype=np.uint32); del buf
    off.tofile(os.path.join(d, 'g.off')); dat.tofile(os.path.join(d, 'g.dat')); return off, dat

def build_trunks(off, dat, N, B, d):
    os.makedirs(d, exist_ok=True); nt = (N + B - 1) // B
    for t in range(nt):
        lo, hi = t * B, min(N, (t + 1) * B); a, b = int(off[lo]), int(off[hi])
        (off[lo:hi + 1] - np.uint64(a)).astype(np.uint32).tofile(os.path.join(d, f't{t}.off')); dat[a:b].tofile(os.path.join(d, f't{t}.dat'))
    return nt

def row_py(off, dat, x): return dat[int(off[x]):int(off[x + 1])].tolist()

def closure_py(root, row, memo=None):
    """reference closure over in-memory arrays (builder only); memo: dict seed -> sequence of closure members."""
    seen = {root}; st = [root]
    while st:
        x = st.pop()
        for v in row(x):
            dd = v >> 3
            if dd in seen: continue
            seen.add(dd)
            if memo is not None and dd in memo: seen.update(memo[dd])
            else: st.append(dd)
    seen.discard(root); return seen

def build_memo(off, dat, N, q, d):
    indeg = np.bincount((dat >> 3).astype(np.int64), minlength=N)
    k = max(1, int(round(N * q / 100.0))); order = np.lexsort((np.arange(N), -indeg))[:k]; seeds = np.sort(order)
    memo = {}; row = lambda x: row_py(off, dat, int(x)); parts = []; starts = np.zeros(len(seeds) + 1, dtype=np.uint64)
    for i, s in enumerate(seeds.tolist()):
        c = np.fromiter(closure_py(s, row, memo), dtype=np.uint32); c.sort(); memo[s] = c.tolist(); parts.append(c); starts[i + 1] = starts[i] + len(c)
    os.makedirs(d, exist_ok=True); tag = ('%g' % q).replace('.', 'p')
    seeds.astype(np.uint32).tofile(os.path.join(d, f'seeds_{tag}.ids')); starts.tofile(os.path.join(d, f'seeds_{tag}.off'))
    (np.concatenate(parts) if parts else np.zeros(0, np.uint32)).tofile(os.path.join(d, f'seeds_{tag}.dat'))
    if BitMap is not None:
        with open(os.path.join(d, f'seeds_{tag}.rb'), 'wb') as f, open(os.path.join(d, f'seeds_{tag}.rbo'), 'wb') as g:
            pos = 0
            for c in parts:
                b = BitMap(c.tolist()).serialize(); g.write(struct.pack('<QQ', pos, len(b))); f.write(b); pos += len(b)
    return seeds, memo, indeg

# ---------------------------------------------------------------- arms
def evict(paths):
    for p in paths:
        try: fd = os.open(p, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
        except OSError: pass

def mm(path):
    fd = os.open(path, os.O_RDONLY); m = mmap.mmap(fd, 0, access=mmap.ACCESS_READ) if os.path.getsize(path) else b''; os.close(fd); return m

class Arm:
    """name, layout in {'global','trunk'}, memo in {None,'arr','bmp'}."""
    def __init__(self, name, root, layout, B=None, q=None, memo=None, N=None):
        self.name, self.root, self.layout, self.B, self.q, self.memo_kind, self.N = name, root, layout, B, q, memo, N
        self.files = []; self.tag = None if q is None else ('%g' % q).replace('.', 'p')
        if layout == 'global': self.files += [os.path.join(root, 'g.off'), os.path.join(root, 'g.dat')]
        else:
            self.tdir = os.path.join(root, f'trunk{B}'); nt = (N + B - 1) // B
            for t in range(nt): self.files += [os.path.join(self.tdir, f't{t}.off'), os.path.join(self.tdir, f't{t}.dat')]
        self.seed_ids = None
        if memo:
            ext = {'arr': ('ids', 'off', 'dat'), 'bmp': ('ids', 'rbo', 'rb')}[memo]
            self.mfiles = [os.path.join(root, f'seeds_{self.tag}.{e}') for e in ext]; self.files += self.mfiles
            ids = np.fromfile(self.mfiles[0], dtype=np.uint32); self.seed_idx = {int(s): i for i, s in enumerate(ids.tolist())}
        self.fresh()
    def fresh(self):
        self.open = {}; self.opens = 0
        if self.layout == 'global': self.go, self.gd = mm(self.files[0]), mm(self.files[1])
        if self.memo_kind: self.mo, self.md = mm(self.mfiles[1]), mm(self.mfiles[2])
    def cold(self):
        evict(self.files); self.close(); self.fresh()
    def close(self):
        ms = [getattr(self, a, None) for a in ('go', 'gd', 'mo', 'md')] + [m for p in getattr(self, 'open', {}).values() for m in p]
        for m in ms:
            try: m.close()
            except Exception: pass
        self.open = {}
    def row(self, x):
        if self.layout == 'global':
            s, e = struct.unpack_from('<QQ', self.go, 8 * x)
            return struct.unpack_from('<%dI' % (e - s), self.gd, 4 * s) if e > s else ()
        t = x // self.B; p = self.open.get(t)
        if p is None:
            p = (mm(os.path.join(self.tdir, f't{t}.off')), mm(os.path.join(self.tdir, f't{t}.dat'))); self.open[t] = p; self.opens += 1
        s, e = struct.unpack_from('<II', p[0], 4 * (x - t * self.B))
        return struct.unpack_from('<%dI' % (e - s), p[1], 4 * s) if e > s else ()
    def members(self, s):
        i = self.seed_idx[s]
        if self.memo_kind == 'arr':
            a, b = struct.unpack_from('<QQ', self.mo, 8 * i); return struct.unpack_from('<%dI' % (b - a), self.md, 4 * a) if b > a else ()
        pos, ln = struct.unpack_from('<QQ', self.mo, 16 * i); return BitMap.deserialize(bytes(self.md[pos:pos + ln]))
    def closure(self, root, ov=None, drop=None):
        """ov: overlay {obj: tuple of (dst<<3|cls)} for post-mutation checks; drop: set of seeds whose memo must not be used."""
        seen = {root}; st = [root]; memo = self.memo_kind
        while st:
            x = st.pop(); r = ov[x] if ov is not None and x in ov else self.row(x)
            for v in r:
                d = v >> 3
                if d in seen: continue
                seen.add(d)
                if memo and d in self.seed_idx and (drop is None or d not in drop): seen.update(self.members(d))
                else: st.append(d)
        seen.discard(root); return seen
    def nbytes(self): return sum(os.path.getsize(f) for f in self.files if os.path.exists(f))

# ---------------------------------------------------------------- measurement helpers
def faults(): r = resource.getrusage(resource.RUSAGE_SELF); return r.ru_minflt, r.ru_majflt
def digest(w, S, root):
    h = hashlib.sha256()
    for x in sorted(S | {root}): h.update(repr(w.record(x)).encode())
    return h.hexdigest()

def pick_targets(w, N, per_bin):
    rng = random.Random(11); pool = []
    for _ in range(800):
        L = rng.randint(1, 12); m = rng.randint(2, max(2, (N - 1) // 64 - 1)); o = 64 * m + L
        if o < N and w.kind(o) == 3: pool.append((o, len(oracle_closure(w, o))))
    out = []
    for S in (10, 100, 1000, 10000):
        c = [x for x in pool if S / 2 <= x[1] <= S * 2]; rng.shuffle(c)
        out += [(S, o, sz) for o, sz in c[:per_bin]]
    return out

def stats(xs):
    xs = sorted(xs); n = len(xs)
    return dict(n=n, median=xs[n // 2], p95=xs[min(n - 1, int(0.95 * n))], max=xs[-1]) if n else dict(n=0)

# ---------------------------------------------------------------- reverse closure (oracle and trunked)
def rev_oracle(off, dat, N):
    src = np.repeat(np.arange(N, dtype=np.int64), np.diff(off.astype(np.int64))); dst = (dat >> 3).astype(np.int64)
    o = np.argsort(dst, kind='stable'); rs = src[o]; ro = np.zeros(N + 1, dtype=np.int64)
    ro[1:] = np.cumsum(np.bincount(dst, minlength=N)); return ro, rs

def gather(ro, rs, f):
    """neighbours of every node in array f from CSR (ro, rs), vectorised."""
    a, b = ro[f], ro[f + 1]; ln = b - a; tot = int(ln.sum())
    if tot == 0: return np.zeros(0, dtype=np.int64)
    base = np.repeat(a - (np.cumsum(ln) - ln), ln); return rs[base + np.arange(tot)]

def revclosure_oracle(ro, rs, x, N):
    seen = np.zeros(N, dtype=bool); seen[x] = True; f = np.array([x], dtype=np.int64)
    while len(f):
        nb = np.unique(gather(ro, rs, f)); nb = nb[~seen[nb]]; seen[nb] = True; f = nb
    return np.flatnonzero(seen)

class TrunkRev:
    """reverse structure organised by trunk: local reverse CSR per trunk plus a table of cross-trunk reverse edges."""
    def __init__(self, off, dat, N, B):
        self.B, self.N = B, N; self.loc = []; nt = (N + B - 1) // B; xs, xd = [], []
        for t in range(nt):
            lo, hi = t * B, min(N, (t + 1) * B); a, b = int(off[lo]), int(off[hi])
            cnt = np.diff(off[lo:hi + 1].astype(np.int64)); src = np.repeat(np.arange(lo, hi, dtype=np.int64), cnt); dst = (dat[a:b] >> 3).astype(np.int64)
            inn = (dst >= lo) & (dst < hi); s_l, d_l = src[inn], dst[inn] - lo
            o = np.argsort(d_l, kind='stable'); ro = np.zeros(hi - lo + 1, dtype=np.int64); ro[1:] = np.cumsum(np.bincount(d_l, minlength=hi - lo))
            self.loc.append((ro, s_l[o])); xs.append(src[~inn]); xd.append(dst[~inn])
        xs, xd = np.concatenate(xs), np.concatenate(xd); o = np.argsort(xd, kind='stable'); self.xd, self.xs = xd[o], xs[o]
    def revclosure(self, x):
        seen = np.zeros(self.N, dtype=bool); seen[x] = True; f = np.array([x], dtype=np.int64)
        while len(f):
            parts = []; tr = f // self.B
            for t in np.unique(tr):
                ft = f[tr == t]; ro, rs = self.loc[t]; parts.append(gather(ro, rs, ft - t * self.B))
            a = np.searchsorted(self.xd, f, 'left'); b = np.searchsorted(self.xd, f, 'right'); ln = b - a; tot = int(ln.sum())
            if tot: parts.append(self.xs[np.repeat(a - (np.cumsum(ln) - ln), ln) + np.arange(tot)])
            nb = np.unique(np.concatenate(parts)) if parts else np.zeros(0, dtype=np.int64); nb = nb[~seen[nb]]; seen[nb] = True; f = nb
        return np.flatnonzero(seen)

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--n', type=int, default=10_000_000)
    ap.add_argument('--B', default='500000,666667,1000000,1333333,2000000'); ap.add_argument('--q', default='0.1,1')
    ap.add_argument('--repeats', type=int, default=3); ap.add_argument('--per-bin', type=int, default=16)
    ap.add_argument('--B0', type=int, default=None); ap.add_argument('--mut', type=int, default=50); ap.add_argument('--child', default=None)
    a = ap.parse_args(); N = a.n; Bs = [int(b) for b in a.B.split(',')]; qs = [float(q) for q in a.q.split(',')]; B0 = a.B0 or Bs[len(Bs) // 2]
    os.makedirs(a.out, exist_ok=True); R = os.path.join(a.out, 'index'); res_path = os.path.join(a.out, 'result.json')
    w = wl.W('new10', 1, True); T0 = time.time(); log = lambda *x: print(time.strftime('%T'), *x, flush=True)
    env = dict(platform=platform.platform(), python=sys.version.split()[0], numpy=np.__version__, cpus=os.cpu_count(), loadavg=os.getloadavg(),
               mem=open('/proc/meminfo').read().split('\n')[0], pyroaring=BitMap is not None, cgroup_mem=(open('/sys/fs/cgroup/memory.max').read().strip() if os.path.exists('/sys/fs/cgroup/memory.max') else None),
               start=time.strftime('%F %T'), N=N, Bs=Bs, qs=qs, B0=B0)
    if a.child:   # child process: peak RSS and fault totals for one arm over all saved targets
        tg = json.load(open(os.path.join(a.out, 'targets.json'))); arm = make_arm(a.child, R, N, Bs, qs)
        f0 = faults(); t0 = time.perf_counter()
        for _, o, _ in tg: arm.cold(); arm.closure(o)
        f1 = faults(); print(json.dumps(dict(arm=a.child, peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, minflt=f1[0] - f0[0], majflt=f1[1] - f0[1], wall_s=time.perf_counter() - t0))); return
    # 1. build
    log('build global index', N); off, dat = build_global(w, N, R); log('edges', len(dat))
    for B in Bs: build_trunks(off, dat, N, B, os.path.join(R, f'trunk{B}'))
    seeds_by_q = {}
    for q in qs: seeds_by_q[q] = build_memo(off, dat, N, q, R); log('memo q', q, 'seeds', len(seeds_by_q[q][0]), 'members', sum(len(v) for v in seeds_by_q[q][1].values()))
    # 2. targets and oracle
    tg = pick_targets(w, N, a.per_bin); json.dump(tg, open(os.path.join(a.out, 'targets.json'), 'w'))
    oracle = {o: oracle_closure(w, o) for _, o, _ in tg}; odig = {o: digest(w, oracle[o], o) for _, o, _ in tg}
    # 3. arms
    arms = {}
    for name in ['G'] + [f'P_{B}' for B in Bs] + [f'GM_{q:g}' for q in qs] + ([f'GB_{q:g}' for q in qs] if BitMap else []) + [f'F_{B}_{q:g}' for B in Bs for q in qs]:
        arms[name] = make_arm(name, R, N, Bs, qs)
    out = dict(env=env, n_targets=len(tg), arms={}, edges=int(len(dat)), raw=None)
    # 4. integrity + timing (interleaved, same targets, randomized order per target)
    rng = random.Random(5); names = list(arms); tim = {n: {S: [] for S in (10, 100, 1000, 10000)} for n in names}; first = {}; integ = {n: dict(ok=0, bad=0, dig_bad=0) for n in names}
    fl = {n: [0, 0] for n in names}; opens = {n: [] for n in names}; raw = []
    for rep in range(a.repeats + 1):               # rep 0 is the untimed warm-up pass
        for S, o, sz in tg:
            order = names[:]; rng.shuffle(order)
            for n in order:
                arm = arms[n]; arm.cold(); f0 = faults(); t0 = time.perf_counter(); got = arm.closure(o); dt = (time.perf_counter() - t0) * 1000; f1 = faults()
                if rep == 0:
                    first.setdefault(n, dt)
                    ok = got == oracle[o]; integ[n]['ok' if ok else 'bad'] += 1
                    if ok and digest(w, got, o) != odig[o]: integ[n]['dig_bad'] += 1
                else:
                    raw.append([n, rep, S, o, round(dt, 4)]); tim[n][S].append(dt); fl[n][0] += f1[0] - f0[0]; fl[n][1] += f1[1] - f0[1]; opens[n].append(arm.opens)
        log('rep', rep, 'done')
    for n in names:
        out['arms'][n] = dict(integrity=integ[n], first_touch_ms=first[n], bytes=arms[n].nbytes(), minflt=fl[n][0], majflt=fl[n][1], mean_opens=sum(opens[n]) / max(1, len(opens[n])),
                              latency_ms={str(S): stats(v) for S, v in tim[n].items()})
    out['raw'] = raw
    # 5. cross-trunk statistics and storage/duplication per B and q
    dst = (dat >> 3).astype(np.int64); srcs = np.repeat(np.arange(N, dtype=np.int64), np.diff(off.astype(np.int64))); out['cross'] = {}
    for B in Bs:
        cross = float(np.mean((dst // B) != (srcs // B))); rec = dict(cross_edge_fraction=cross, trunks=(N + B - 1) // B)
        for q in qs:
            sd = seeds_by_q[q][0]; isseed = np.zeros(N, dtype=bool); isseed[sd] = True; m = isseed[dst]
            key = np.unique(dst[m] * ((N + B - 1) // B + 1) + srcs[m] // B); ds = key // ((N + B - 1) // B + 1)
            nref = np.bincount(ds, minlength=N)[sd]; memo = seeds_by_q[q][1]; sz = np.array([len(memo[s]) for s in sd.tolist()])
            rec[f'q{q:g}'] = dict(seeds=int(len(sd)), seeds_in_multiple_trunks=int(np.sum(nref > 1)), seed_edge_fraction=float(m.mean()),
                                  memo_bytes_shared=int(4 * sz.sum()), memo_bytes_replicated_per_referencing_trunk=int(4 * (sz * np.maximum(nref, 1)).sum()))
        out['cross'][str(B)] = rec
    # per-target trunks touched (oracle closure) at B0
    out['trunks_touched_B0'] = {str(o): int(len(np.unique(np.fromiter(oracle[o] | {o}, dtype=np.int64) // B0))) for _, o, _ in tg}
    # 6. invalidation at B0 for each q
    log('reverse structures'); ro, rs = rev_oracle(off, dat, N); TR = TrunkRev(off, dat, N, B0); mrng = np.random.default_rng(MUT_SEED); out['invalidation'] = {}
    def cands(k): return [int(x) for x in mrng.integers(0, N, size=k)]
    for q in qs:
        sd, memo, indeg = seeds_by_q[q]; seedset = set(sd.tolist()); isseed = np.zeros(N, dtype=bool); isseed[sd] = True; muts = []
        pool_s = mrng.permutation(sd)[:400].tolist(); pool_o = [c for c in cands(3000) if not isseed[c] and indeg[c] > 0][:600]
        info = {c: revclosure_oracle(ro, rs, c, N) for c in pool_o}
        intra = [c for c in pool_o if len(np.unique(info[c] // B0)) == 1 and len(info[c]) >= 2][:20]
        cross = [c for c in pool_o if len(np.unique(info[c] // B0)) >= 2][:15]
        muts += [('intra', c, 'clear') for c in intra] + [('cross', c, 'clear') for c in cross] + [('seed', int(s), 'clear') for s in pool_s[:10]] + [('seed_redef', int(s), k) for s, k in zip(pool_s[10:15], ['clear', 'clear', 'clear', 'redirect', 'redirect'])]
        rows = []; arm_f = arms[f'F_{B0}_{q:g}']; arm_g = arms[f'GM_{q:g}']; prb = np.random.default_rng(3); tgo = [o for _, o, _ in tg]
        for cat, x, kind in muts:
            A = revclosure_oracle(ro, rs, x, N); got = TR.revclosure(x); missed = int(len(np.setdiff1d(A, got))); extra = int(len(np.setdiff1d(got, A)))
            ov = {x: ()} if kind == 'clear' else {x: (((x // 2) << 3) | 7,)}
            drop = set(got[isseed[got]].tolist()); trunks_dropped = int(len(np.unique(got // B0)))
            nonseed = A[~isseed[A]]; samp = prb.choice(nonseed, size=min(10, len(nonseed)), replace=False).tolist() if len(nonseed) else [x]
            probes = [o for o in tgo if o in set(A.tolist())][:15] if len(A) < 200000 else [o for o in tgo if A[np.searchsorted(A, o) % len(A)] == o][:15]
            probes = probes + [int(y) for y in samp] + tgo[:5]
            def omut(root):
                seen = {root}; st = [root]
                while st:
                    y = st.pop(); es = [d for d, _ in w.edges(y)] if y not in ov else [v >> 3 for v in ov[y]]
                    for d in es:
                        if d not in seen: seen.add(d); st.append(d)
                seen.discard(root); return seen
            stale = 0; stale_nodrop = 0
            for p in probes:
                want = omut(p)
                if arm_f.closure(p, ov=ov, drop=drop) != want: stale += 1
                if arm_g.closure(p, ov=ov, drop=drop) != want: stale += 1
                if arm_f.closure(p, ov=ov, drop=set()) != want: stale_nodrop += 1   # control: stale memos kept; shows the check can fail
            rows.append(dict(cat=cat, x=x, kind=kind, true_size=int(len(A)), returned=int(len(got)), missed=missed, extra=extra, seeds_dropped=len(drop), trunks_touched=trunks_dropped, probes=len(probes), post_update_stale=stale, control_stale_without_drop=stale_nodrop))
        out['invalidation'][f'q{q:g}'] = dict(n=len(rows), missed_total=sum(r['missed'] for r in rows), stale_total=sum(r['post_update_stale'] for r in rows),
                                              control_stale_total=sum(r['control_stale_without_drop'] for r in rows), categories={c: sum(1 for r in rows if r['cat'] == c) for c in ('intra', 'cross', 'seed', 'seed_redef')}, rows=rows)
        log('invalidation q', q, 'n', len(rows), 'missed', out['invalidation'][f'q{q:g}']['missed_total'])
    # 7. peak RSS and fault totals per arm in separate processes
    out['rss'] = {}
    for n in names:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), a.out, '--n', str(N), '--B', a.B, '--q', a.q, '--child', n], capture_output=True, text=True)
        try: out['rss'][n] = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception: out['rss'][n] = dict(error=r.stderr[-300:])
    out['wall_s'] = time.time() - T0; json.dump(out, open(res_path, 'w'), indent=1); log('done', res_path)

def make_arm(name, R, N, Bs, qs):
    p = name.split('_')
    if p[0] == 'G': return Arm(name, R, 'global', N=N)
    if p[0] == 'P': return Arm(name, R, 'trunk', B=int(p[1]), N=N)
    if p[0] == 'GM': return Arm(name, R, 'global', q=float(p[1]), memo='arr', N=N)
    if p[0] == 'GB': return Arm(name, R, 'global', q=float(p[1]), memo='bmp', N=N)
    if p[0] == 'F': return Arm(name, R, 'trunk', B=int(p[1]), q=float(p[2]), memo='arr', N=N)
    raise ValueError(name)

if __name__ == '__main__': main()
