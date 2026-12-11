"""Out-of-core object store for the scale series (O1 dependency model, O2 out-of-core, O3 indexed registration).

SQLite (stdlib), one file per partition of PSIZE objects, WAL, bounded page cache, one transaction per 10,000-object shard.
Three things that are NOT the same, kept apart:
  oid      store-assigned integer position (an address, valid only inside this store)
  name     the corpus identifier (unique per namespace; collision = E_IDENTITY_COLLISION unless the record is identical)
  chash    64-bit hash of the canonical record: an index key and an integrity check. Equal chash is a *candidate* for
           identity; it is confirmed only by comparing the full canonical record. Mathematical equivalence is a third
           thing (a declared, proof-carrying relation) and is never inferred here.
Edges carry a class bitmask (1 logical, 2 proof, 4 representational). Declared edges come from the corpus; extracted edges
(from Lean proof terms) live in a separate table, for sampled shards only.
"""
import hashlib, os, sqlite3, struct, sys, time, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wl as WL

PSIZE = 1_000_000
SHARD = 10_000
class IdentityCollision(Exception): pass
class CycleError(Exception): pass
class MissingDependency(Exception): pass

def rss_mb(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

def connect(path, cache_mb=64, create=True):
    cx = sqlite3.connect(path, isolation_level=None)
    cx.execute("PRAGMA journal_mode=WAL"); cx.execute("PRAGMA synchronous=NORMAL")
    cx.execute(f"PRAGMA cache_size=-{cache_mb * 1024}"); cx.execute("PRAGMA temp_store=FILE"); cx.execute("PRAGMA mmap_size=0")
    return cx

PART_SCHEMA = """
CREATE TABLE IF NOT EXISTS obj(oid INTEGER PRIMARY KEY, kind INT, k INT, a INT, v INT, c1 INT, c2 INT, chash INT);
CREATE TABLE IF NOT EXISTS names(name TEXT PRIMARY KEY, oid INT) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS edges(src INT, dst INT, cls INT, PRIMARY KEY(src,dst)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS edges_rev ON edges(dst, src);
CREATE TABLE IF NOT EXISTS extracted(src INT, dst INT, cls INT, PRIMARY KEY(src,dst,cls)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS manifest(shard INT PRIMARY KEY, lo INT, hi INT, n INT, digest TEXT, edges INT);
"""
def digest_rows(rows):
    m = hashlib.blake2b(digest_size=16)
    for r in rows: m.update(struct.pack('<8q', *r[:8]))
    return m.hexdigest()

def build_partition(args):
    """Worker: generate + ingest objects [lo,hi) of workload (name, seed) into path. Resumable by shard. Returns stats."""
    path, wname, seed, lo, hi, with_names, tag = args[:7]; tower = args[7] if len(args) > 7 else False
    t0 = time.perf_counter(); w = WL.W(wname, seed, tower)
    cx = connect(path); cx.executescript(PART_SCHEMA)
    done = {r[0] for r in cx.execute("SELECT shard FROM manifest")}
    gen_s = ins_s = 0.0; nobj = ned = 0
    for s in range(lo // SHARD, (hi + SHARD - 1) // SHARD):
        if s in done: continue
        a, b = s * SHARD, min(hi, (s + 1) * SHARD)
        tg = time.perf_counter(); rows = []; erows = []; nrows = []
        for o in range(a, b):
            r = w.record(o); rows.append((o,) + r + (WL.chash(r),))
            for d, c in w.edges(o, r): erows.append((o, d, c))
            if with_names: nrows.append((f"n{o}", o))
        gen_s += time.perf_counter() - tg; ti = time.perf_counter()
        cx.execute("BEGIN")
        try:
            cx.executemany("INSERT INTO obj VALUES(?,?,?,?,?,?,?,?)", rows)
            if with_names: cx.executemany("INSERT INTO names VALUES(?,?)", nrows)
            cx.executemany("INSERT INTO edges VALUES(?,?,?)", erows)
            cx.execute("INSERT INTO manifest VALUES(?,?,?,?,?,?)", (s, a, b, b - a, digest_rows(rows), len(erows)))
            cx.execute("COMMIT")
        except Exception:
            cx.execute("ROLLBACK"); raise
        ins_s += time.perf_counter() - ti; nobj += b - a; ned += len(erows)
    cx.execute("PRAGMA wal_checkpoint(TRUNCATE)"); cx.close()
    return {'path': path, 'lo': lo, 'hi': hi, 'objects': nobj, 'edges': ned, 'gen_s': round(gen_s, 2), 'insert_s': round(ins_s, 2),
            'wall_s': round(time.perf_counter() - t0, 2), 'peak_rss_mb': round(rss_mb(), 1), 'db_bytes': os.path.getsize(path)}

class Store:
    MAX_OPEN = 16
    def __init__(self, d, wname, seed, cache_mb=16):
        self.d = d; self.cache_mb = cache_mb; self.cx = {}       # bounded: at most MAX_OPEN connections x cache_mb page cache
        self.parts = sorted(int(f[1:-3]) for f in os.listdir(d) if f.startswith('p') and f.endswith('.db'))
    def db(self, p):
        if p not in self.cx:
            if len(self.cx) >= self.MAX_OPEN:
                old = next(iter(self.cx)); self.cx.pop(old).close()
            self.cx[p] = connect(os.path.join(self.d, f"p{p}.db"), self.cache_mb)
        else:
            c = self.cx.pop(p); self.cx[p] = c           # move to most-recent
        return self.cx[p]
    def close(self):
        for c in self.cx.values(): c.close()
        self.cx = {}
    def get(self, oid):
        r = self.db(oid // PSIZE).execute("SELECT kind,k,a,v,c1,c2 FROM obj WHERE oid=?", (oid,)).fetchone()
        if r is None: raise MissingDependency(oid)
        return r
    def full(self, oid):
        r = self.db(oid // PSIZE).execute("SELECT kind,k,a,v,c1,c2,chash FROM obj WHERE oid=?", (oid,)).fetchone()
        if r is None: raise MissingDependency(oid)
        return r
    def by_name(self, name):
        for p in self.parts:
            r = self.db(p).execute("SELECT oid FROM names WHERE name=?", (name,)).fetchone()
            if r: return r[0]
        return None
    def deps(self, oid, mask=7):
        return [(d, c) for d, c in self.db(oid // PSIZE).execute("SELECT dst,cls FROM edges WHERE src=?", (oid,)) if c & mask]
    def rdeps(self, oid, mask=7):
        out = []
        for p in self.parts:
            out += [(s, c) for s, c in self.db(p).execute("SELECT src,cls FROM edges WHERE dst=?", (oid,)) if c & mask]
        return out
    def closure(self, oid, mask=7, limit=10**7):
        """transitive prerequisites (dependency closure) of oid over edge classes in mask; BFS, streamed per frontier."""
        seen = {oid}; fr = [oid]
        while fr:
            nxt = []
            for x in fr:
                for d, c in self.db(x // PSIZE).execute("SELECT dst,cls FROM edges WHERE src=?", (x,)):
                    if c & mask and d not in seen: seen.add(d); nxt.append(d)
            fr = nxt
            if len(seen) > limit: raise MemoryError("closure exceeds limit")
        seen.discard(oid); return seen
    def dependents(self, roots, mask=7):
        """transitive dependents: everything that must be re-examined if any root changes (reverse BFS over edge classes in mask)."""
        seen = set(roots); fr = list(roots)
        while fr:
            nxt = []
            for x in fr:
                for s, c in self.rdeps(x, mask):
                    if s not in seen: seen.add(s); nxt.append(s)
            fr = nxt
        return seen - set(roots)
    def reaches(self, a, b):
        """does a depend (transitively) on b?"""
        return b in self.closure(a)
    def add_edge(self, src, dst, cls):
        """cycle-checked edge insertion. Edges to older objects (dst<src) cannot close a cycle in an ingest-ordered store;
        any other edge is accepted only if dst does not already depend on src."""
        if dst >= src and (dst == src or self.reaches(dst, src)): raise CycleError(f"edge {src}->{dst} closes a cycle")
        self.db(src // PSIZE).execute("INSERT OR REPLACE INTO edges VALUES(?,?,?)", (src, dst, cls))
    def check_acyclic_certificate(self):
        """order certificate: every edge goes to a strictly smaller oid. Sufficient for acyclicity; O(edges), no memory growth."""
        bad = 0
        for p in self.parts: bad += self.db(p).execute("SELECT COUNT(*) FROM edges WHERE dst>=src").fetchone()[0]
        return bad
    def dangling(self, p=None):
        """edges whose destination object does not exist (missing dependency)."""
        n = 0
        for q in ([p] if p is not None else self.parts):
            for (d,) in self.db(q).execute("SELECT DISTINCT dst FROM edges").fetchall():
                if self.db(d // PSIZE).execute("SELECT 1 FROM obj WHERE oid=?", (d,)).fetchone() is None: n += 1
        return n
    # ---- lazy rendering from stored canonical records only
    def render(self, oid, dim):
        r = self.get(oid)
        if dim == 'lean':
            if r[0] != 0: return WL.lean_obj(oid, r, self.get)
            ps = self.deps(oid, 1)     # parent definition, from the stored edge (the generator is not consulted)
            return f"def d{r[1]} (x : Nat) : Nat := " + (f"d{self.get(ps[0][0])[1]} x + {r[2]}" if ps else f"x + {r[2]}")
        if dim == 'math': return None if r[0] == 0 else WL.math_stmt(r, self.get)
        if dim == 'slu': return None if r[0] == 0 else WL.slu_stmt(r, self.get)
    def counts(self):
        out = {'objects': 0, 'edges': 0, 'defs': 0, 'lemmas': 0, 'theorems': 0, 'programmes': 0}
        for p in self.parts:
            c = self.db(p); out['objects'] += c.execute("SELECT COUNT(*) FROM obj").fetchone()[0]; out['edges'] += c.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
            for kd, n in c.execute("SELECT kind,COUNT(*) FROM obj GROUP BY kind"): out[('defs', 'lemmas', 'theorems', 'programmes')[kd]] += n
        return out
