#!/usr/bin/env python3
"""Ablation of engineering improvements on the unchanged v0.2 semantics (phat/spec-v0.2 is imported, never modified).

variants   v1 v0.2 as shipped                       (Registry quadratic scan, objects in memory, emit builds a list)
           v2 indexed symbol registration alone     (Registry subclass; everything else v1)
           v3 streaming Lean emission alone         (everything else v1)
           v4 persistent SQLite storage alone       (v0.2 registry; objects spilled to SQLite with all three renderings; emission streams rows)
           v5 combined                              (indexed registry + SQLite canonical-only rows + lazy materialisation + streaming emission)
           l  optimised Lean-native with equivalent engineering (shard modules written by streaming, SQLite name index, byte-offset retrieval)
Every PHAT variant that emits Lean must produce a byte-identical file (sha256 compared with v1). Each phase is its own process
with RLIMIT_AS; peak RSS is the kernel's ru_maxrss. Failed runs are recorded, not retried silently."""
import hashlib, json, os, random, resource, sqlite3, subprocess, sys, time, lzma
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
V02 = os.path.abspath(os.path.join(HERE, '..', '..', 'spec-v0.2'))
LIMIT = int(float(os.environ.get('PHAT_AS_LIMIT_GB', '5.0')) * 2**30)

def ab_text(wlname, M, seed=1, upto_lemmas=True):
    """Explicit minimal PHAT text for the first M lemmas of a workload (theorems are not expressible in v0.2: no conjunction,
    no object-level dependencies). Symbols are declared as their defs are met. Yields lines."""
    import wl
    w = wl.W(wlname, seed); yield "context c;\n"; i = 0; o = 0; nsym = 0
    while i < M:
        r = w.record(o)
        if r[0] == 0:
            k = r[1]; nsym += 1; yield f'symbol d{k} : fun1 in c lean "D.d{k}" slu "quantity {k}";\n'
        elif r[0] == 1:
            yield f'object l_{i} in c {{ math: "d{r[1]}({r[2]}) = {r[3]}"; proof: "by decide"; }}\n'; i += 1
        o += 1

PHASE_PRE = r'''
import sys, os, time, json, resource, hashlib, sqlite3, random, lzma
sys.dont_write_bytecode = True
resource.setrlimit(resource.RLIMIT_AS, (%d, %d))
sys.path.insert(0, %r); sys.path.insert(0, %r)
from phat import ckfu, emit
from phat.registry import Registry
from phat.errors import PhatError
HEADER = emit.HEADER
class IndexedRegistry(Registry):
    """add_symbol with an index on (ctx, kind, slu): same checks, same errors, no scan."""
    def __init__(self): super().__init__(); self._slu = {}
    def add_symbol(self, s, line=None):
        if s.ctx not in self.contexts: raise PhatError('E_UNRESOLVED', f"context {s.ctx!r} not declared", line)
        old = self.symbols.get(s.cid)
        if old is not None:
            if old == s: return
            raise PhatError('E_IDENTITY_COLLISION', f"{s.cid} redeclared with different definition "
                            f"(lean {old.lean!r} vs {s.lean!r}, kind {old.kind}/{s.kind}, slu {old.slu!r}/{s.slu!r})", line)
        o = self._slu.get((s.ctx, s.kind, s.slu))
        if o is not None: raise PhatError('E_IDENTITY_COLLISION', f"SLU phrase {s.slu!r} used by {o.cid} and {s.cid} in one context", line)
        self.symbols[s.cid] = s; self._slu[(s.ctx, s.kind, s.slu)] = s
def new_corpus(indexed):
    c = ckfu.Corpus()
    if indexed: c.reg = IndexedRegistry()
    return c
def chunk(id, ctxs, stmt, dec, proof):
    return (f"-- object {id}  [{', '.join(ctxs)}]\ntheorem phat_{id} : {stmt} := {proof}\n"
            f"example : ({dec}) ↔ ({stmt}) := Iff.rfl\n#print axioms phat_{id}\n")
def peak(): return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
def sha_file(p):
    m = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): m.update(b)
    return m.hexdigest()
PRELUDE = "-- prelude (scale series)"
def stream_decls(path):
    """parse the text in bounded pieces: one declaration per line in the generated corpus"""
    with open(path, encoding='utf8') as f:
        for line in f: yield line
def decl_of(c, line):
    return ckfu.FP(line).decls()
out = {}
t0 = time.perf_counter()
phase, variant, wl_, M, work = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
out.update(phase=phase, variant=variant, wl=wl_, M=M)
def done(err=None):
    out['wall_s'] = round(time.perf_counter() - t0, 3); out['peak_rss_mb'] = peak()
    if err: out['error'] = err
    print(json.dumps(out), flush=True)
'''

BODY = r'''
try:
    src = work + '/ab.ckfu'
    if phase == 'gen':
        import ablate; n = 0
        with open(src, 'w', encoding='utf8') as f:
            for ln in ablate.ab_text(wl_, M): f.write(ln); n += ln.startswith('object')
        txt = open(src, encoding='utf8').read()
        out.update(bytes=os.path.getsize(src), objects=n, symbols=txt.count('\nsymbol ') + (1 if txt.startswith('symbol') else 0)); done()
    elif variant in ('v1', 'v2', 'v3'):
        c = new_corpus(variant == 'v2'); tl = time.perf_counter()
        c.load_text(open(src, encoding='utf8').read(), 'ab'); out['load_s'] = round(time.perf_counter() - tl, 3)
        out['rss_after_load_mb'] = peak(); out['objects'] = len(c.objects); out['symbols'] = len(c.reg.symbols); te = time.perf_counter()
        dst = work + f'/{variant}.lean'
        if variant == 'v3':
            with open(dst, 'w', encoding='utf8') as f:
                f.write(HEADER); f.write(PRELUDE); f.write("\n")
                for o in c.objects.values():
                    stmt = o.authored.get('lean', o.texts['lean']); dec = emit.lean_of(c.reg, o.canon)
                    f.write(chunk(o.id, o.ctxs, stmt, dec, o.proof))
        else:
            s = emit.emit_positive(c, PRELUDE); open(dst, 'w', encoding='utf8').write(s); del s
        out['emit_s'] = round(time.perf_counter() - te, 3); out['lean_bytes'] = os.path.getsize(dst); out['lean_sha256'] = sha_file(dst)
        ids = random.Random(5).sample(list(c.objects), min(1000, len(c.objects))); tr = time.perf_counter()
        for i in ids: c.objects[i].texts['slu']
        out['retrieve_us'] = round((time.perf_counter() - tr) / len(ids) * 1e6, 2); out['cold_start_s'] = out['load_s']; done()
    elif variant == 'v4':      # SQLite alone: all three renderings persisted, objects not retained
        db = work + '/v4.db'
        if os.path.exists(db): os.remove(db)
        cx = sqlite3.connect(db, isolation_level=None); cx.execute("PRAGMA journal_mode=WAL"); cx.execute("PRAGMA synchronous=NORMAL"); cx.execute("PRAGMA cache_size=-65536")
        cx.execute("CREATE TABLE obj(id TEXT PRIMARY KEY, ctx TEXT, proof TEXT, math TEXT, slu TEXT, lean TEXT) WITHOUT ROWID")
        c = new_corpus(False); tl = time.perf_counter(); batch = []; n = 0
        def flush():
            cx.execute("BEGIN"); cx.executemany("INSERT INTO obj VALUES(?,?,?,?,?,?)", batch); cx.execute("COMMIT"); batch.clear()
        for line in stream_decls(src):
            for d in ckfu.FP(line).decls():
                c._decl(d)
                if c.objects:
                    id, o = c.objects.popitem(); batch.append((id, ','.join(o.ctxs), o.proof, o.texts['math'], o.texts['slu'], o.texts['lean'])); n += 1
                    if len(batch) >= 10000: flush()
        flush(); out['load_s'] = round(time.perf_counter() - tl, 3); out['objects'] = n; out['symbols'] = len(c.reg.symbols); out['rss_after_load_mb'] = peak()
        te = time.perf_counter(); dst = work + '/v4.lean'
        # emission order must equal insertion order of the corpus; the table is keyed by id, so order is re-derived from the ids' numeric suffix
        with open(dst, 'w', encoding='utf8') as f:
            f.write(HEADER); f.write(PRELUDE); f.write("\n")
            for i in range(n):
                id, ctx, proof, m, s, l = cx.execute("SELECT * FROM obj WHERE id=?", (f"l_{i}",)).fetchone()
                f.write(chunk(id, ctx.split(','), l, l, proof))
        out['emit_s'] = round(time.perf_counter() - te, 3); out['lean_bytes'] = os.path.getsize(dst); out['lean_sha256'] = sha_file(dst); cx.execute('PRAGMA wal_checkpoint(TRUNCATE)'); out['db_bytes'] = os.path.getsize(db)
        cx.close(); done()
    elif variant == 'v5':      # combined: indexed registry + canonical-only rows + lazy materialisation + streaming emission
        db = work + '/v5.db'
        if os.path.exists(db): os.remove(db)
        cx = sqlite3.connect(db, isolation_level=None); cx.execute("PRAGMA journal_mode=WAL"); cx.execute("PRAGMA synchronous=NORMAL"); cx.execute("PRAGMA cache_size=-65536")
        cx.execute("CREATE TABLE obj(n INTEGER PRIMARY KEY, id TEXT UNIQUE, ctx TEXT, math TEXT, proof TEXT)")
        cx.execute("CREATE TABLE sym(cid TEXT PRIMARY KEY, name TEXT, ctx TEXT, kind TEXT, lean TEXT, slu TEXT, UNIQUE(ctx, kind, slu))")
        cx.execute("CREATE TABLE ctx(name TEXT PRIMARY KEY, parents TEXT)")
        c = new_corpus(True); tl = time.perf_counter(); batch = []; sb = []; n = 0
        for line in stream_decls(src):
            for d in ckfu.FP(line).decls():
                if d[0] == 'context': c._decl(d); cx.execute("INSERT OR IGNORE INTO ctx VALUES(?,?)", (d[1], ','.join(d[2])))
                elif d[0] == 'symbol':
                    c._decl(d); s = d[1]; sb.append((s.cid, s.name, s.ctx, s.kind, s.lean, s.slu))
                elif d[0] == 'object':
                    # validate once at ingest (resolution + dimension agreement), then keep only the canonical row
                    c._decl(d); c.objects.popitem(); batch.append((n, d[1], ','.join(d[2]), d[3]['math'], d[3]['proof'])); n += 1
                    if len(batch) >= 10000:
                        cx.execute("BEGIN"); cx.executemany("INSERT INTO sym VALUES(?,?,?,?,?,?)", sb); cx.executemany("INSERT INTO obj VALUES(?,?,?,?,?)", batch); cx.execute("COMMIT"); batch.clear(); sb.clear()
        cx.execute("BEGIN"); cx.executemany("INSERT INTO sym VALUES(?,?,?,?,?,?)", sb); cx.executemany("INSERT INTO obj VALUES(?,?,?,?,?)", batch); cx.execute("COMMIT")
        out['load_s'] = round(time.perf_counter() - tl, 3); out['objects'] = n; out['symbols'] = len(c.reg.symbols); out['rss_after_load_mb'] = peak(); del c
        # emission by lazy materialisation: registry rebuilt from the sym table, objects re-derived one at a time
        te = time.perf_counter(); c = new_corpus(True)
        for (name, parents) in cx.execute("SELECT name,parents FROM ctx"): c.reg.add_context(name, tuple(p for p in parents.split(',') if p))
        from phat.registry import Symbol
        for cid, name, ctx, kind, lean, slu in cx.execute("SELECT * FROM sym"): c.reg.add_symbol(Symbol(name, ctx, kind, lean, slu))
        dst = work + '/v5.lean'
        with open(dst, 'w', encoding='utf8') as f:
            f.write(HEADER); f.write(PRELUDE); f.write("\n")
            for _, id, ctx, m, proof in cx.execute("SELECT * FROM obj ORDER BY n"):
                c._object(id, tuple(ctx.split(',')), {'math': m, 'proof': proof}, 0)
                _, o = c.objects.popitem(); f.write(chunk(o.id, o.ctxs, o.texts['lean'], emit.lean_of(c.reg, o.canon), o.proof))
        out['emit_s'] = round(time.perf_counter() - te, 3); out['lean_bytes'] = os.path.getsize(dst); out['lean_sha256'] = sha_file(dst); cx.execute('PRAGMA wal_checkpoint(TRUNCATE)'); out['db_bytes'] = os.path.getsize(db); cx.close(); done()
    elif variant in ('r4', 'r5'):   # cold-start retrieval, fresh process
        db = work + ('/v4.db' if variant == 'r4' else '/v5.db'); t = time.perf_counter()
        cx = sqlite3.connect(db); cx.execute("PRAGMA cache_size=-65536")
        n = cx.execute("SELECT COUNT(*) FROM obj").fetchone()[0]
        if variant == 'r5':
            c = new_corpus(True)
            for (name, parents) in cx.execute("SELECT name,parents FROM ctx"): c.reg.add_context(name, tuple(p for p in parents.split(',') if p))
            from phat.registry import Symbol
            for cid, name, ctx, kind, lean, slu in cx.execute("SELECT * FROM sym"): c.reg.add_symbol(Symbol(name, ctx, kind, lean, slu))
        out['cold_start_s'] = round(time.perf_counter() - t, 3); ids = random.Random(5).sample(range(n), min(1000, n)); tr = time.perf_counter()
        for i in ids:
            if variant == 'r4': cx.execute("SELECT slu FROM obj WHERE id=?", (f"l_{i}",)).fetchone()
            else:
                _, id, ctx, m, proof = cx.execute("SELECT * FROM obj WHERE n=?", (i,)).fetchone()
                c._object(id, tuple(ctx.split(',')), {'math': m, 'proof': proof}, 0); c.objects.popitem()[1].texts['slu']
        out['retrieve_us'] = round((time.perf_counter() - tr) / len(ids) * 1e6, 2); done()
    elif variant == 'l':       # optimised Lean-native, equivalent engineering
        import wl; w = wl.W(wl_, 1); SH = 10000
        os.makedirs(work + '/lean', exist_ok=True)
        db = work + '/l.db'
        if os.path.exists(db): os.remove(db)
        cx = sqlite3.connect(db, isolation_level=None); cx.execute("PRAGMA journal_mode=WAL"); cx.execute("PRAGMA synchronous=NORMAL")
        cx.execute("CREATE TABLE idx(name TEXT PRIMARY KEY, shard INT, off INT, len INT) WITHOUT ROWID")
        tl = time.perf_counter(); i = 0; o = 0; shard = 0; f = None; off = 0; rows = []; defs = open(work + '/lean/Defs.lean', 'w', encoding='utf8'); defs.write("namespace D\n"); nd = 0
        def newshard():
            global f, off, shard
            if f: f.close()
            f = open(work + f'/lean/S{shard}.lean', 'w', encoding='utf8'); f.write("import Defs\nopen D\n"); off = f.tell() if False else len("import Defs\nopen D\n"); shard += 1
        newshard()
        while i < M:
            r = w.record(o)
            if r[0] == 0: defs.write(wl.lean_def(w, r[1]) + "\n"); nd += 1
            elif r[0] == 1:
                line = f"theorem l_{i} : D.d{r[1]} {r[2]} = {r[3]} := by decide\n"; b = line.encode()
                rows.append((f"l_{i}", shard - 1, off, len(b))); f.write(line); off += len(b); i += 1
                if i %% SH == 0:
                    cx.execute("BEGIN"); cx.executemany("INSERT INTO idx VALUES(?,?,?,?)", rows); cx.execute("COMMIT"); rows.clear()
                    if i < M: newshard()
            o += 1
        cx.execute("BEGIN"); cx.executemany("INSERT INTO idx VALUES(?,?,?,?)", rows); cx.execute("COMMIT"); f.close(); defs.write("end D\n"); defs.close()
        out['emit_s'] = round(time.perf_counter() - tl, 3); out['objects'] = i; out['symbols'] = nd; out['shards'] = shard; out['rss_after_emit_mb'] = peak()
        sz = sum(os.path.getsize(work + '/lean/' + x) for x in os.listdir(work + '/lean')); out['lean_bytes'] = sz; cx.execute('PRAGMA wal_checkpoint(TRUNCATE)'); out['db_bytes'] = os.path.getsize(db)
        z = 0
        for x in sorted(os.listdir(work + '/lean')): z += len(lzma.compress(open(work + '/lean/' + x, 'rb').read(), preset=6))
        out['lean_xz_bytes'] = z
        ids = random.Random(5).sample(range(M), min(1000, M)); tr = time.perf_counter()
        cx2 = sqlite3.connect(db)
        for k in ids:
            n_, sh, ofs, ln = cx2.execute("SELECT * FROM idx WHERE name=?", (f"l_{k}",)).fetchone()
            with open(work + f'/lean/S{sh}.lean', 'rb') as g: g.seek(ofs); g.read(ln)
        out['retrieve_us'] = round((time.perf_counter() - tr) / len(ids) * 1e6, 2); out['cold_start_s'] = 0.0; done()
    elif variant == 'dencode':   # D: automatic PHAT text for the same corpus (v0.2 encoder) and its size
        c = new_corpus(True); c.load_text(open(src, encoding='utf8').read(), 'ab'); te = time.perf_counter(); d = ckfu.encode(c)
        out['encode_s'] = round(time.perf_counter() - te, 3); out['auto_bytes'] = len(d.encode()); out['auto_xz_bytes'] = len(lzma.compress(d.encode(), preset=6))
        out['explicit_ab_bytes'] = os.path.getsize(src); out['explicit_ab_xz_bytes'] = len(lzma.compress(open(src, 'rb').read(), preset=6))
        open(work + '/auto.ckfu', 'w').write(d); done()
    done()
except MemoryError:
    done('MemoryError under RLIMIT_AS')
'''
def run_phase(phase, variant, wl_, M, work):
    code = PHASE_PRE % (LIMIT, LIMIT, V02, HERE) + BODY.replace('%%', '%')
    p = subprocess.run([sys.executable, '-c', code, phase, variant, wl_, str(M), work], capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.strip():
        return {'phase': phase, 'variant': variant, 'wl': wl_, 'M': M, 'error': 'process failed', 'returncode': p.returncode, 'stderr_tail': p.stderr[-400:]}
    return json.loads(p.stdout.strip().splitlines()[-1])

def main():
    wls = sys.argv[1].split(','); Ms = [int(x) for x in sys.argv[2].split(',')]; outp = sys.argv[3]; variants = sys.argv[4].split(',')
    res = json.load(open(outp)) if os.path.exists(outp) else {'description': 'ablation; RLIMIT_AS %.1f GB per phase' % (LIMIT / 2**30), 'runs': []}
    for wl_ in wls:
        for M in Ms:
            work = f'/tmp/phat_ab_{wl_}_{M}'; os.makedirs(work, exist_ok=True)
            seq = [('gen', 'gen')] + [('run', v) for v in variants]
            syms = 0
            for ph, v in seq:
                if v in ('v1', 'v3', 'v4') and syms > 100000:
                    r = {'phase': ph, 'variant': v, 'wl': wl_, 'M': M, 'not_run': True, 'symbols': syms,
                         'reason': 'quadratic v0.2 registry gate: projected %.0f s from the S0 curve (6.9 s at 16,000 symbols, x4 per doubling); EXTRAPOLATION, not measured' % (6.946 * (syms / 16000) ** 2)}
                    res['runs'].append(r); print(json.dumps(r), flush=True); json.dump(res, open(outp, 'w'), indent=1); continue
                r = run_phase(ph, v, wl_, M, work); res['runs'].append(r); print(json.dumps(r), flush=True)
                json.dump(res, open(outp, 'w'), indent=1)
                if ph == 'gen' and 'symbols' in r: syms = r['symbols']
                if ph == 'gen' and 'error' in r: break
            for v in ('r4', 'r5'):
                if v[1] in ''.join(variants) and os.path.exists(work + '/' + ('v4.db' if v == 'r4' else 'v5.db')):
                    r = run_phase('run', v, wl_, M, work); res['runs'].append(r); print(json.dumps(r), flush=True); json.dump(res, open(outp, 'w'), indent=1)
            subprocess_clean = subprocess.run(['rm', '-rf', work])
if __name__ == '__main__': main()
