#!/usr/bin/env python3
"""placement.py DEPS.tsv OUT.json [--parts 100] : offline test of placement orderings on a real dependency graph.
Orderings: decl (environment order, baseline), dfs_post (each declaration placed right after its not-yet-placed dependencies, DFS post-order in declaration order),
hubs_first (top 1 percent most-referenced declarations first, rest in declaration order), module_dfs (dfs_post applied module by module in module order).
Metric: median and p95 partitions touched by closures of a fixed random sample, per closure-size decade, for partitions of equal object count."""
import sys, json, random, statistics, math, argparse
ap = argparse.ArgumentParser(); ap.add_argument('tsv'); ap.add_argument('out'); ap.add_argument('--parts', type=int, default=100); ap.add_argument('--samples', type=int, default=2000); ap.add_argument('--seed', type=int, default=7)
a = ap.parse_args(); rng = random.Random(a.seed)
deps = []; mod = []
for l in open(a.tsv):
    if l.startswith('#'): continue
    i, k, m, ds = l.rstrip('\n').split('\t'); deps.append([int(x.split(':')[0]) for x in ds.split(',')] if ds else []); mod.append(int(m))
n = len(deps); sys.setrecursionlimit(10000)
def dfs_post(roots):
    seen = [False] * n; order = []
    for r in roots:
        if seen[r]: continue
        st = [(r, iter(deps[r]))]; seen[r] = True
        while st:
            x, it = st[-1]
            for d in it:
                if not seen[d]: seen[d] = True; st.append((d, iter(deps[d]))); break
            else: order.append(x); st.pop()
    return order
indeg = [0] * n
for ds in deps:
    for d in ds: indeg[d] += 1
hubs = sorted(sorted(range(n), key=lambda x: -indeg[x])[:n // 100])
hubset = set(hubs)
orders = {'decl': list(range(n)), 'dfs_post': dfs_post(range(n)),
          'hubs_first': hubs + [x for x in range(n) if x not in hubset]}
byfirst = sorted(range(n), key=lambda x: (mod[x], x)); orders['module_dfs'] = dfs_post(byfirst)
for k, v in orders.items(): assert sorted(v) == list(range(n)), k
S = rng.sample(range(n), min(a.samples, n))
def closure(o):
    seen = {o}; st = [o]
    while st:
        x = st.pop()
        for d in deps[x]:
            if d not in seen: seen.add(d); st.append(d)
    seen.discard(o); return seen
C = {o: closure(o) for o in S}; size = -(-n // a.parts); res = {'declarations': n, 'partitions': a.parts, 'partition_size': size, 'samples': len(S)}
for name, order in orders.items():
    pos = [0] * n
    for i, x in enumerate(order): pos[x] = i
    by = {}
    for o, c in C.items():
        if len(c) < 2: continue
        b = 10 ** int(math.log10(len(c))); by.setdefault(b, []).append(len({pos[x] // size for x in c} | {pos[o] // size}))
    res[name] = {str(b): dict(n=len(v), median=statistics.median(v), p95=sorted(v)[int(.95 * len(v)) - 1]) for b, v in sorted(by.items())}
json.dump(res, open(a.out, 'w'), indent=1)
print('decade', *orders, sep='\t')
for b in sorted(res['decl'], key=int): print(b, *[f"{res[o][b]['median']}/{res[o][b]['p95']}" for o in orders], sep='\t')
