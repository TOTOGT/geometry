"""Isolated optimisation candidates for cold dependency retrieval. Subclass the frozen Store; nothing in phat/scale-100m is modified.
C1  lighter read-only open: no journal_mode pragma, mode=ro, query_only.
C3  batched, sorted frontier: one query per (partition, frontier level) over sorted source ids instead of one query per node.
C13 both."""
import os, sqlite3, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scale-100m', 'harness'))
import store

def connect_ro(path, cache_mb=16):
    cx = sqlite3.connect(f"file:{path}?mode=ro", uri=True, isolation_level=None)
    cx.execute(f"PRAGMA cache_size=-{cache_mb * 1024}"); cx.execute("PRAGMA mmap_size=0"); cx.execute("PRAGMA query_only=1")
    return cx

class StoreC1(store.Store):
    def db(self, p):
        if p not in self.cx:
            if len(self.cx) >= self.MAX_OPEN:
                old = next(iter(self.cx)); self.cx.pop(old).close()
            self.cx[p] = connect_ro(os.path.join(self.d, f"p{p}.db"), self.cache_mb)
        else:
            c = self.cx.pop(p); self.cx[p] = c
        return self.cx[p]

def batched_closure(S, oid, mask=7, chunk=900):
    seen = {oid}; fr = [oid]
    while fr:
        byp = {}
        for x in fr: byp.setdefault(x // store.PSIZE, []).append(x)
        nxt = []
        for p in sorted(byp):
            ids = sorted(byp[p]); cxn = S.db(p)
            for i in range(0, len(ids), chunk):
                part = ids[i:i + chunk]
                for src, d, c in cxn.execute("SELECT src,dst,cls FROM edges WHERE src IN (%s)" % ",".join("?" * len(part)), part):
                    if c & mask and d not in seen: seen.add(d); nxt.append(d)
        fr = nxt
    seen.discard(oid); return seen

class StoreC3(store.Store):
    def closure(self, oid, mask=7, limit=10 ** 7): return batched_closure(self, oid, mask)
class StoreC13(StoreC1):
    def closure(self, oid, mask=7, limit=10 ** 7): return batched_closure(self, oid, mask)
VARIANTS = {'base': store.Store, 'C1': StoreC1, 'C3': StoreC3, 'C13': StoreC13}

# ---- C2: compact dependency index (CSR per partition, memory-mapped) --------------------------------------------------
import numpy as np
def build_csr(root, p, psize=None):
    """edges of partition p -> csr/p{p}.off (uint32, psize+1 offsets) and csr/p{p}.dat (uint32: dst<<3 | cls). Read-only on the store."""
    os.makedirs(os.path.join(root, 'csr'), exist_ok=True); psize = psize or store.PSIZE; lo = p * psize
    cx = connect_ro(os.path.join(root, f"p{p}.db"))
    n = cx.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    dat = np.empty(n, dtype=np.uint32); src = np.empty(n, dtype=np.uint32); i = 0
    for s, d, c in cx.execute("SELECT src,dst,cls FROM edges ORDER BY src,dst"):
        src[i] = s - lo; dat[i] = (d << 3) | c; i += 1
    assert i == n and d < (1 << 29)
    off = np.zeros(psize + 1, dtype=np.uint32); np.add.at(off, src.astype(np.int64) + 1, 1) if n < 5 else None
    cnt = np.bincount(src, minlength=psize).astype(np.uint32); off[1:] = np.cumsum(cnt, dtype=np.uint64).astype(np.uint32)
    off.tofile(os.path.join(root, 'csr', f"p{p}.off")); dat.tofile(os.path.join(root, 'csr', f"p{p}.dat")); cx.close(); return n

class StoreC2(store.Store):
    def __init__(self, *a, **k): super().__init__(*a, **k); self.csr = {}
    def _csr(self, p):
        if p not in self.csr:
            b = os.path.join(self.d, 'csr', f"p{p}")
            self.csr[p] = (np.memmap(b + '.off', dtype=np.uint32, mode='r'), np.memmap(b + '.dat', dtype=np.uint32, mode='r'))
        return self.csr[p]
    def closure(self, oid, mask=7, limit=10 ** 7):
        seen = {oid}; fr = [oid]
        while fr:
            nxt = []
            for x in fr:
                p = x // store.PSIZE; off, dat = self._csr(p); j = x - p * store.PSIZE
                for v in dat[off[j]:off[j + 1]].tolist():
                    if v & mask and (v >> 3) not in seen: seen.add(v >> 3); nxt.append(v >> 3)
            fr = nxt
        seen.discard(oid); return seen
VARIANTS_CSR = {'C2': StoreC2}

import mmap, struct
class StoreC2m(store.Store):
    """C2 with the stdlib mmap module and struct instead of numpy memmap (cheaper to open, lower per-node overhead)."""
    def __init__(self, *a, **k): super().__init__(*a, **k); self.csr = {}
    def _csr(self, p):
        r = self.csr.get(p)
        if r is None:
            b = os.path.join(self.d, 'csr', f"p{p}"); fo = os.open(b + '.off', os.O_RDONLY); fd = os.open(b + '.dat', os.O_RDONLY)
            r = (mmap.mmap(fo, 0, access=mmap.ACCESS_READ), mmap.mmap(fd, 0, access=mmap.ACCESS_READ)); os.close(fo); os.close(fd); self.csr[p] = r
        return r
    def close(self):
        for a, b in self.csr.values(): a.close(); b.close()
        self.csr = {}; super().close()
    def closure(self, oid, mask=7, limit=10 ** 7):
        seen = {oid}; fr = [oid]; ub = struct.unpack_from
        while fr:
            nxt = []
            for x in fr:
                p = x // store.PSIZE; off, dat = self._csr(p); s, e = ub('<II', off, 4 * (x - p * store.PSIZE))
                if e > s:
                    for v in ub('<%dI' % (e - s), dat, 4 * s):
                        d = v >> 3
                        if v & mask and d not in seen: seen.add(d); nxt.append(d)
            fr = nxt
        seen.discard(oid); return seen
VARIANTS['C2'] = StoreC2
VARIANTS['C2m'] = StoreC2m


# ---- C2g: one global compact index (single offsets file + single data file), independent of partition count ---------------
import struct, mmap
def build_global(root, nparts, psize=None):
    """concatenate partition CSRs into csr/g.off (uint64, N+1) and csr/g.dat (uint32). Needs per-partition CSR first."""
    psize = psize or store.PSIZE; cd = os.path.join(root, 'csr')
    offs = [np.fromfile(os.path.join(cd, f"p{p}.off"), dtype=np.uint32) for p in range(nparts)]
    base = 0; out = np.empty(nparts * psize + 1, dtype=np.uint64); 
    with open(os.path.join(cd, 'g.dat'), 'wb') as g:
        for p in range(nparts):
            o = offs[p].astype(np.uint64); out[p * psize:(p + 1) * psize] = o[:-1] + base; base += int(o[-1])
            with open(os.path.join(cd, f"p{p}.dat"), 'rb') as f:
                while True:
                    b = f.read(1 << 24)
                    if not b: break
                    g.write(b)
    out[-1] = base; out.tofile(os.path.join(cd, 'g.off')); return base

class StoreC2g(store.Store):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); cd = os.path.join(self.d, 'csr')
        self._fo = open(os.path.join(cd, 'g.off'), 'rb'); self._fd = open(os.path.join(cd, 'g.dat'), 'rb')
        self.off = mmap.mmap(self._fo.fileno(), 0, access=mmap.ACCESS_READ); self.dat = mmap.mmap(self._fd.fileno(), 0, access=mmap.ACCESS_READ)
    def close(self):
        for m in (self.off, self.dat): m.close()
        for f in (self._fo, self._fd): f.close()
        super().close()
    def closure(self, oid, mask=7, limit=10 ** 7):
        ub = struct.unpack_from; seen = {oid}; st = [oid]
        while st:
            x = st.pop(); s, e = ub('<QQ', self.off, 8 * x)
            if e > s:
                for v in ub('<%dI' % (e - s), self.dat, 4 * s):
                    if v & 7 & mask:
                        d = v >> 3
                        if d not in seen: seen.add(d); st.append(d)
        seen.discard(oid); return seen
VARIANTS['C2g'] = StoreC2g
