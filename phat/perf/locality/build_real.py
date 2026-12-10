#!/usr/bin/env python3
"""build_real.py TSV ROOT PSIZE : SQLite store (frozen schema) of a real declaration graph with synthetic records (see PREREG-MATHLIB-GRAPH.md).
record = (kind, module, oid mod 97, 0, 0, 0); edge cls = 1 type dependency, 2 value-only dependency. Aborts if any edge does not point to a lower oid."""
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scale-100m', 'harness'))
import store
from store import connect, PART_SCHEMA, digest_rows
import wl as WL
tsv, root, psize = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(root, exist_ok=True)
rows = []; edges = []
for l in open(tsv):
    if l[0] == '#': continue
    i, k, m, ds = l.rstrip('\n').split('\t'); i = int(i); r = (int(k), int(m), i % 97, 0, 0, 0); rows.append((i,) + r + (WL.chash(r),))
    for x in (ds.split(',') if ds else []):
        d, c = x.split(':'); d = int(d); assert d < i, (i, d); edges.append((i, d, int(c)))
n = len(rows); t = time.time(); np_ = -(-n // psize); eb = [[] for _ in range(np_)]
for e in edges: eb[e[0] // psize].append(e)
for p in range(np_):
    path = os.path.join(root, f"p{p}.db")
    if os.path.exists(path): os.remove(path)
    cx = connect(path); cx.executescript(PART_SCHEMA); lo, hi = p * psize, min(n, (p + 1) * psize)
    cx.execute("BEGIN"); cx.executemany("INSERT INTO obj VALUES(?,?,?,?,?,?,?,?)", rows[lo:hi])
    cx.executemany("INSERT INTO edges VALUES(?,?,?)", eb[p]); cx.execute("COMMIT")
    cx.execute("PRAGMA wal_checkpoint(TRUNCATE)"); cx.close()
print(f"{root}: objects={n} edges={len(edges)} partitions={np_} psize={psize} build_s={time.time() - t:.1f} bytes={sum(os.path.getsize(os.path.join(root, f)) for f in os.listdir(root) if f.endswith('.db'))}")
