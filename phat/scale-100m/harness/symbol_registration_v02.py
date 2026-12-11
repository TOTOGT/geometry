#!/usr/bin/env python3
"""Stage S0b: cost of registering many distinct symbols in unchanged v0.2 (Registry.add_symbol checks SLU-phrase uniqueness
by scanning every existing symbol). Reports time and growth ratio for each doubling."""
import json, os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'spec-v0.2'))
from phat.registry import Registry, Symbol
out = {'description': 'v0.2 Registry.add_symbol, one context, distinct names and SLU phrases', 'rows': []}
prev = None
for n in [int(x) for x in sys.argv[1].split(',')]:
    r = Registry(); r.add_context('c'); t = time.perf_counter()
    for i in range(n): r.add_symbol(Symbol(f's{i}', 'c', 'const', f'L.s{i}', f'phrase number {i}'))
    dt = time.perf_counter() - t
    out['rows'].append({'symbols': n, 'seconds': round(dt, 3), 'growth_vs_previous': round(dt / prev, 2) if prev else None}); prev = dt
    print(out['rows'][-1], flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
