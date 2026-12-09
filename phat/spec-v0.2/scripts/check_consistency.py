#!/usr/bin/env python3
"""Reconcile the published numbers with the measured ones. Exit 1 on any disagreement.

No arguments needed. By default it checks, from this file's own location:
  1. phat/programme-overview.html (the earlier overview, which carries the v0.1 chart constants)
     against results/benchmark.json (v0.1);
  2. phat/index.html and phat/technical-review.html (the current pages) against
     results/benchmark-v02.json (v0.2): the headline sizes, ratios and Lean timings quoted in the text.
Explicit page paths on the command line are checked against the v0.1 data only (old behaviour)."""
import json, re, sys, os
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bench = json.load(open(os.path.join(here, 'results', 'benchmark.json')))
rows = {r['n']: r for r in bench['scaling']['rows']}
dec_raw = bench['bytes']['decoder_source_python']; dec_z = bench['zlib9_bytes']['decoder_source_python']
bad = []
def need(cond, msg):
    if not cond: bad.append(msg)
phat_dir = os.path.dirname(here)
pages_v01 = sys.argv[1:] or [os.path.join(phat_dir, 'programme-overview.html')]
for page in pages_v01:
    t = open(page, encoding='utf8').read()
    m = re.search(r"var D=\[(.*?)\];", t, re.S)
    need(m is not None, f"{page}: chart data constant D not found")
    if m:
        for n, p, l, pz, lz in re.findall(r"\{n:(\d+),r:\[(\d+),(\d+)\],z:\[(\d+),(\d+)\]\}", m.group(1)):
            r = rows.get(int(n)); need(r is not None, f"{page}: n={n} absent from benchmark.json")
            if r: need((int(p), int(l), int(pz), int(lz)) == (r['phat_bytes'], r['lean_bytes'], r['phat_zlib9'], r['lean_zlib9']), f"{page}: n={n} chart values differ from benchmark.json")
    d = re.search(r"DEC=\{r:(\d+),z:(\d+)\}", t)
    need(d is not None and (int(d.group(1)), int(d.group(2))) == (dec_raw, dec_z), f"{page}: decoder cost constants differ from benchmark.json ({dec_raw}/{dec_z})")
    need('Lean CI' in t, f"{page}: no Lean CI status statement")
if not sys.argv[1:]:
    b2 = json.load(open(os.path.join(here, 'results', 'benchmark-v02.json')))
    R = {r['corpus']: r for r in b2['rows']}
    tot = lambda k, a: R[k]['sizes'][a]['total_bytes']
    k10, k100 = 'synthetic squares N=10000', 'synthetic squares N=100000 (sizes only, Lean not run)'
    v = R[k10]['verification']
    want = ['{:,}'.format(tot(k10, 'D_auto_phat')), '{:,}'.format(tot(k10, 'B_optimized_lean')), '{:,}'.format(tot(k10, 'A_explicit_lean')),
            '%.2f' % (tot(k10, 'D_auto_phat') / tot(k10, 'B_optimized_lean')), '%.2f' % (tot(k100, 'D_auto_phat') / tot(k100, 'B_optimized_lean')),
            '%.2f' % (tot(k10, 'D_auto_phat') / tot(k10, 'A_explicit_lean')), '{:,}'.format(tot('demo (A+B)', 'D_auto_phat')),
            '{:,}'.format(tot('demo (A+B)', 'A_explicit_lean')), '{:,}'.format(b2['rows'][0]['infrastructure']['decoder_source_bytes']),
            '%.1f' % v['A_explicit_lean']['wall_s_median'], '%.1f' % v['C_D_phat_emitted_lean']['wall_s_median']]
    need(all(tot(r['corpus'], 'D_auto_phat') > tot(r['corpus'], 'B_optimized_lean') for r in b2['rows']),
         'benchmark-v02.json: automatic PHAT is no longer larger than optimized Lean in every row, but the pages say it is')
    for name in ('index.html', 'technical-review.html'):
        t = open(os.path.join(phat_dir, name), encoding='utf8').read()
        for w in want: need(w in t, f"{name}: figure {w} not found (pages and benchmark-v02.json disagree)")
        need('Preliminary audit completed' in t and 'remediation verification pending' in t, f"{name}: audit status wording missing")
print(("OK: published numbers match results/benchmark.json" + ("" if sys.argv[1:] else " and results/benchmark-v02.json")) if not bad else "\n".join("MISMATCH " + b for b in bad))
sys.exit(1 if bad else 0)
