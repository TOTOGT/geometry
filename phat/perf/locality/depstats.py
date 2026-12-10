#!/usr/bin/env python3
"""depstats.py DEPS.tsv OUT.json [--samples K] [--seed S] : dependency-locality statistics of a declaration graph.
Input: lines `idx kind module deps` (deps = `k:cls,...`), indices in environment (declaration) order, dependencies point to lower indices.
Reports: dependency distance (absolute and relative to the corpus size), module locality, closure-size distribution, shared ancestors
(overlap of closures of random pairs; share of closure nodes in the most-referenced 1 percent), and partition fan-out for several partition sizes."""
import sys, json, random, statistics, argparse, math
ap = argparse.ArgumentParser(); ap.add_argument('tsv'); ap.add_argument('out'); ap.add_argument('--samples', type=int, default=2000); ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--synthetic', default=None, help='generate the new10 tower workload at this size instead of reading a file')
a = ap.parse_args(); rng = random.Random(a.seed)
deps = []; mod = []; kind = []
if a.synthetic:
    sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', 'scale-100m', 'harness')); import wl
    n = int(a.synthetic); w = wl.W('new10', 1, True)
    for o in range(n): deps.append([d for d, c in w.edges(o)]); mod.append(o // 10000); kind.append(w.kind(o))
else:
    for l in open(a.tsv):
        if l.startswith('#'): continue
        i, k, m, ds = l.rstrip('\n').split('\t'); deps.append([int(x.split(':')[0]) for x in ds.split(',')] if ds else []); mod.append(int(m)); kind.append(int(k))
n = len(deps)
def q(xs, ps=(0.05, 0.25, 0.5, 0.75, 0.95, 0.99)):
    xs = sorted(xs)
    return {str(p): xs[min(len(xs) - 1, int(p * len(xs)))] for p in ps} if xs else {}
dist = [i - d for i, ds in enumerate(deps) for d in ds if d < i]; rel = [x / n for x in dist]
same_mod = sum(1 for i, ds in enumerate(deps) for d in ds if mod[d] == mod[i]); tot = sum(len(ds) for ds in deps)
outdeg = [len(ds) for ds in deps]
indeg = [0] * n
for ds in deps:
    for d in ds: indeg[d] += 1
top = set(sorted(range(n), key=lambda x: -indeg[x])[:max(1, n // 100)])
def closure(o):
    seen = {o}; st = [o]
    while st:
        x = st.pop()
        for d in deps[x]:
            if d not in seen: seen.add(d); st.append(d)
    seen.discard(o); return seen
S = [o for o in rng.sample(range(n), min(a.samples, n))]; C = {o: closure(o) for o in S}
sizes = [len(c) for c in C.values()]
res = {'declarations': n, 'edges': tot, 'mean_outdegree': round(tot / n, 3), 'outdegree_quantiles': q(outdeg), 'indegree_max': max(indeg),
       'dependency_distance_abs_quantiles': q(dist), 'dependency_distance_rel_quantiles': {k: round(v, 6) for k, v in q(rel).items()},
       'fraction_deps_same_module': round(same_mod / max(1, tot), 4), 'closure_size_quantiles': q(sizes, (0.05, 0.25, 0.5, 0.75, 0.95, 0.99)), 'closure_size_mean': round(statistics.mean(sizes), 1),
       'closure_nodes_in_top1pct_referenced': round(sum(len(c & top) for c in C.values()) / max(1, sum(sizes)), 4)}
pairs = [rng.sample(S, 2) for _ in range(min(2000, len(S) * 2))]; jac = []
for x, y in pairs:
    A = C[x] | {x}; B = C[y] | {y}; u = len(A | B); jac.append(len(A & B) / u if u else 0)
res['pairwise_closure_jaccard_quantiles'] = {k: round(v, 4) for k, v in q(jac).items()}
fan = {}
for s in sorted({1000, 10000, 100000, max(1, n // 100), max(1, n // 10)}):
    if s > n: continue
    rows = []
    for o, c in C.items():
        if len(c) >= 2: rows.append((len(c), len({x // s for x in c} | {o // s})))
    by = {}
    for sz, p in rows:
        b = 10 ** int(math.log10(sz)); by.setdefault(b, []).append(p)
    fan['partition_size_%d' % s] = {'partitions_total': -(-n // s), 'median_partitions_touched_by_closure_size_decade': {str(b): statistics.median(v) for b, v in sorted(by.items())}}
res['partition_fanout'] = fan
json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps(res)[:1500])
