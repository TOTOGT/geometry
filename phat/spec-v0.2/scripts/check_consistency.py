#!/usr/bin/env python3
"""Reconcile the published numbers with the measured ones. Exit 1 on any disagreement.
Reads results/benchmark.json (v0.1) and, if given, a built phat/index.html and research-record.html."""
import json, re, sys, os
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bench = json.load(open(os.path.join(here, 'results', 'benchmark.json')))
rows = {r['n']: r for r in bench['scaling']['rows']}
dec_raw = bench['bytes']['decoder_source_python']; dec_z = bench['zlib9_bytes']['decoder_source_python']
bad = []
def need(cond, msg):
    if not cond: bad.append(msg)
for page in sys.argv[1:]:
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
print("OK: published numbers match results/benchmark.json" if not bad else "\n".join("MISMATCH " + b for b in bad))
sys.exit(1 if bad else 0)
