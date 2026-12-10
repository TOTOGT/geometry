#!/usr/bin/env python3
"""analyze.py: turn raw results/*.json into results/RESULTS-TABLES.md (numbers only; interpretation is written by hand in REPORT.md)."""
import json, os, glob, math, statistics
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results'); out = []
def J(f):
    p = os.path.join(R, f); return json.load(open(p)) if os.path.exists(p) else None
def tab(h, rows): 
    out.append("| " + " | ".join(h) + " |"); out.append("|" + "---|" * len(h))
    for r in rows: out.append("| " + " | ".join(str(x) for x in r) + " |")
    out.append("")
def f(x, d=1): return '' if x is None else (f"{x:,.{d}f}" if isinstance(x, float) else f"{x:,}")
# ---- S0
s0 = J('s0-baseline-v02.json')
if s0:
    out.append("## S0. v0.2 unchanged, synthetic squares family (measured)\n")
    rows = []
    for r in s0['rows']:
        ph = {p['phase']: p for p in r['phases']}
        rows.append([f(r['n']), f(ph['load_family'].get('wall_s')), f(ph['load_family'].get('peak_rss_mb')), f(ph['encode'].get('load_explicit_s')), f(ph['encode'].get('encode_s'), 2), f(ph['encode'].get('peak_rss_mb')),
                     f(ph['reconstruct'].get('decode_auto_s'), 2), f(ph['reconstruct'].get('peak_rss_mb')), r.get('reconstruction_byte_identical')])
    tab(['objects', 'decode family (s)', 'RSS MB', 'load explicit (s)', 'encode (s)', 'RSS MB', 'decode auto (s)', 'RSS MB', 'byte-identical'], rows)
sr = J('s0-symbol-registration.json')
if sr: out.append("v0.2 symbol registration (one context): " + "; ".join(f"{r['symbols']:,} symbols {r['seconds']} s" for r in sr['rows']) + "\n")
# ---- ablation
for fn in ('s1-ablation.json', 's1-ablation-1m.json'):
    ab = J(fn)
    if not ab: continue
    out.append(f"## Ablation ({fn})\n")
    rows = []
    for r in ab['runs']:
        if r.get('phase') == 'gen' or 'variant' not in r: continue
        if r.get('not_run'): rows.append([r['wl'], f(r['M']), r['variant'], 'NOT RUN', '', '', '', '', '', r['reason'][:70]]); continue
        if 'error' in r: rows.append([r['wl'], f(r['M']), r['variant'], 'FAILED', '', '', '', '', '', r.get('error', '') + ' ' + str(r.get('stderr_tail', ''))[-60:]]); continue
        rows.append([r['wl'], f(r['M']), r['variant'], f(r.get('load_s'), 2), f(r.get('emit_s'), 2), f(r.get('peak_rss_mb')), f(r.get('db_bytes')), f(r.get('retrieve_us'), 1), f(r.get('cold_start_s'), 3),
                     (r.get('lean_sha256') or '')[:10]])
    tab(['workload', 'lemmas', 'variant', 'load/ingest s', 'emit s', 'peak RSS MB', 'db bytes', 'retrieve us', 'cold start s', 'lean sha256[:10]'], rows)
# ---- builds
out.append("## Build (ingest) per scale\n"); rows = []
for fn in sorted(glob.glob(os.path.join(R, 's[123]-build-*.json'))):
    for b in json.load(open(fn)):
        n = b['n']; rows.append([os.path.basename(fn)[:-5], f(n), b['status'], f(b['wall_s']), f(n / b['wall_s'], 0), f(b['disk_used_bytes'] / n, 1), f(b['disk_used_bytes'] / 1e9, 2), f(b.get('peak_rss_mb_max_worker')), b.get('loadavg_at_start')])
tab(['run', 'objects', 'status', 'wall s', 'objects/s', 'bytes/object', 'disk GB', 'worker peak RSS MB', 'loadavg at start'], rows)
# ---- closure
out.append("## Dependency closure retrieval (medians per bin; cold = page cache evicted, empty SQLite cache)\n"); rows = []; pts = []; wpts = []
for fn in sorted(glob.glob(os.path.join(R, 's[123]-closure-*.json'))):
    d = json.load(open(fn))
    for r in d['summary']:
        if r['n_targets']:
            rows.append([os.path.basename(fn)[:-5], f(d['n']), r['target_size'], r['n_targets'], f(r['median_closure']), f(r['cold_ms_median'], 2), f(r['warm_ms_median'], 3), f(r['cold_ms_median'] * 1000 / r['median_closure'], 1),
                         f(r['cold_read_bytes_median']), f(r['reconstruct_ms_median'], 2), f(r.get('L_cold_ms_median'), 2), r['all_sets_equal_oracle'], r['all_reconstructions_identical']])
    for b in d['bins']:
        for t in b['targets']: pts.append((d['n'], t['closure_size'], t['cold_closure_ms'], fn)); wpts.append((d['n'], t['closure_size'], t['warm_closure_ms'], fn))
tab(['run', 'corpus objects', 'bin', 'targets', 'median closure', 'cold ms', 'warm ms', 'cold us per closure object', 'cold bytes read', 'reconstruct ms (warm)', 'L cold ms (text fetch)', 'set = oracle', 'bytes identical'], rows)
if len(pts) > 6:
    import numpy as np
    A = np.array([[1, math.log(c), math.log(n)] for n, c, ms, _ in pts]); y = np.array([math.log(ms) for _, _, ms, _ in pts]); beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ beta; r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
    out.append(f"Pooled log-log fit over {len(pts)} cold measurements: ln(ms) = {beta[0]:.2f} + {beta[1]:.2f} ln(closure size) + {beta[2]:.3f} ln(corpus size);  R^2 = {r2:.3f}. "
               f"A corpus-size exponent near 0 means access cost is independent of total corpus size at fixed closure size; closure-size exponent near 1 means cost is linear in what is fetched. Between 1M and 100M objects this is a factor of {beta[2] and (100**beta[2]):.2f} predicted in latency for the same closure.\n")
if len(wpts) > 6:
    import numpy as np
    A = np.array([[1, math.log(c), math.log(n)] for n, c, ms, _ in wpts]); y = np.array([math.log(ms) for _, _, ms, _ in wpts]); beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ beta; r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
    out.append(f"Warm: ln(ms) = {beta[0]:.2f} + {beta[1]:.2f} ln(closure size) + {beta[2]:.3f} ln(corpus size);  R^2 = {r2:.3f} (n={len(wpts)}); 100x corpus predicts a factor {100**beta[2]:.2f}.\n")
# like-for-like: PHAT cold closure + warm reconstruct (an underestimate of PHAT cold total) against L cold total (graph traversal + text fetch)
out.append("## Like-for-like retrieval of closure TEXT (PHAT store vs L-side index), medians over targets\n"); rows = []
for fn in sorted(glob.glob(os.path.join(R, 's[123]-closure-*.json'))):
    d = json.load(open(fn))
    for b in d['bins']:
        ts = [t for t in b['targets'] if 'L_cold_total_ms' in t]
        if ts: rows.append([os.path.basename(fn)[:-5], f(d['n']), b['target_size'], f(statistics.median(t['cold_closure_ms'] + t['warm_reconstruct_ms'] for t in ts), 2), f(statistics.median(t['L_cold_total_ms'] for t in ts), 2)])
tab(['run', 'corpus', 'bin', 'PHAT: cold closure + reconstruct (ms, lower bound)', 'L: cold closure + text fetch (ms)'], rows)
print("\n".join(out)); open(os.path.join(R, 'RESULTS-TABLES.md'), 'w').write("\n".join(out))
