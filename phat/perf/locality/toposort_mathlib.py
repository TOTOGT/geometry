#!/usr/bin/env python3
"""toposort_mathlib.py IN.tsv OUT.tsv : renumber a declaration graph into a stable topological order (Kahn, smallest original index first among ready nodes).
The environment order of constants inside a module is not a dependency order (541,056 of the Mathlib edges point to an equal or higher index)."""
import sys, heapq
deps = []; meta = []
for l in open(sys.argv[1]):
    if l[0] == '#': continue
    i, k, m, ds = l.rstrip('\n').split('\t'); deps.append([(int(x.split(':')[0]), int(x.split(':')[1])) for x in ds.split(',')] if ds else []); meta.append((k, m))
n = len(deps); fwd = sum(1 for i, ds in enumerate(deps) for d, c in ds if d >= i); selfe = sum(1 for i, ds in enumerate(deps) for d, c in ds if d == i)
rdeps = [[] for _ in range(n)]; indeg = [0] * n
for i, ds in enumerate(deps):
    for d in {d for d, c in ds if d != i}: rdeps[d].append(i); indeg[i] += 1
h = [i for i in range(n) if indeg[i] == 0]; heapq.heapify(h); order = []
while h:
    x = heapq.heappop(h); order.append(x)
    for y in rdeps[x]:
        indeg[y] -= 1
        if indeg[y] == 0: heapq.heappush(h, y)
oset = set(order); left = [i for i in range(n) if i not in oset]
print(f"n={n} edges_to_equal_or_higher_index={fwd} self_edges={selfe} ordered={len(order)} acyclic={len(order) == n}")
if True:
    order += left   # nodes on cycles (mutual structure/inductive groups): appended in original order; edges from them to later-placed leftovers are dropped and counted
    pos = [0] * n
    for p, x in enumerate(order): pos[x] = p
    dropped = 0
    with open(sys.argv[2], 'w') as o:
        o.write(f"#N\t{n}\n")
        for p, x in enumerate(order):
            ds = sorted({(pos[d], c) for d, c in deps[x] if d != x and pos[d] < p}); dropped += sum(1 for d, c in deps[x] if d != x and pos[d] >= p); o.write(f"{p}\t{meta[x][0]}\t{meta[x][1]}\t{','.join(f'{d}:{c}' for d, c in ds)}\n")
    print('cycle-leftover nodes', len(left), 'edges dropped', dropped)
