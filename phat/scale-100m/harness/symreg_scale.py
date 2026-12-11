#!/usr/bin/env python3
"""symreg_scale.py COUNTS OUT: indexed symbol registration at scale, independent of object count.
Symbols are inserted into an SQLite registry with UNIQUE(cid) and UNIQUE(ctx,kind,slu). Measures insert time per 1M symbols (flat = O(log n) index),
lookup latency by cid and by SLU phrase (cold: page cache evicted; warm), and that injected collisions are rejected. The v0.2 scan is measured separately in S0."""
import sys, os, json, time, sqlite3, random, resource
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import store
counts = [int(x) for x in sys.argv[1].split(',')]; outp = sys.argv[2]; res = {'rows': []}
def evict(p):
    for q in (p, p + '-wal'):
        try: fd = os.open(q, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
        except OSError: pass
for n in counts:
    p = f'/tmp/ps/symreg_{n}.db'
    for q in (p, p + '-wal', p + '-shm'):
        if os.path.exists(q): os.remove(q)
    cx = store.connect(p); cx.execute("CREATE TABLE sym(sid INTEGER PRIMARY KEY, cid TEXT NOT NULL UNIQUE, ctx TEXT, kind TEXT, lean TEXT, slu TEXT, UNIQUE(ctx,kind,slu))")
    t0 = time.perf_counter(); chunks = []; B = 100000; last = t0
    for s in range(0, n, B):
        rows = [(i, f"c.d{i}", 'c', 'fun1', f"D.d{i}", f"quantity {i}") for i in range(s, min(n, s + B))]
        cx.execute("BEGIN"); cx.executemany("INSERT INTO sym VALUES(?,?,?,?,?,?)", rows); cx.execute("COMMIT")
        if (s + B) % 1000000 == 0 or s + B >= n: now = time.perf_counter(); chunks.append({'symbols_so_far': min(n, s + B), 'seconds_for_this_block': round(now - last, 2)}); last = now
    cx.execute("PRAGMA wal_checkpoint(TRUNCATE)"); tot = time.perf_counter() - t0
    row = {'symbols': n, 'insert_total_s': round(tot, 2), 'per_million_blocks': chunks, 'db_bytes': os.path.getsize(p), 'peak_rss_mb': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}
    # collisions
    def tryins(r):
        try: cx.execute("INSERT INTO sym VALUES(?,?,?,?,?,?)", r); cx.execute("DELETE FROM sym WHERE sid=?", (r[0],)); return 'ACCEPTED'
        except sqlite3.IntegrityError as e: return 'rejected: ' + str(e)[:60]
    row['collisions'] = {'same_cid_different_def': tryins((n + 1, 'c.d5', 'c', 'fun1', 'D.other', 'phrase x')), 'same_slu_same_ctx_kind': tryins((n + 2, 'c.zz', 'c', 'fun1', 'D.zz', 'quantity 7')),
                         'same_slu_other_ctx_allowed': tryins((n + 3, 'e.zz', 'e', 'fun1', 'D.zz', 'quantity 7'))}
    cx.close(); rng = random.Random(1); ids = [rng.randrange(n) for _ in range(2000)]
    evict(p); cx = store.connect(p); t = time.perf_counter()
    for i in ids[:200]: cx.execute("SELECT * FROM sym WHERE cid=?", (f"c.d{i}",)).fetchone()
    row['lookup_cid_cold_us'] = round((time.perf_counter() - t) / 200 * 1e6, 1); t = time.perf_counter()
    for i in ids: cx.execute("SELECT * FROM sym WHERE cid=?", (f"c.d{i}",)).fetchone()
    row['lookup_cid_warm_us'] = round((time.perf_counter() - t) / 2000 * 1e6, 1); t = time.perf_counter()
    for i in ids: cx.execute("SELECT cid FROM sym WHERE ctx='c' AND kind='fun1' AND slu=?", (f"quantity {i}",)).fetchone()
    row['lookup_slu_warm_us'] = round((time.perf_counter() - t) / 2000 * 1e6, 1)
    res['rows'].append(row); print(json.dumps(row), flush=True); json.dump(res, open(outp, 'w'), indent=1); cx.close()
    os.remove(p) if n >= 10_000_000 else None
