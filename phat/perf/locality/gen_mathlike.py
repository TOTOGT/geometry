#!/usr/bin/env python3
"""gen_mathlike.py (v2, v4 options) N OUT.tsv [--seed S] : `mathlike` dependency graph in depstats.py input format (idx kind module deps).
v1 (gen_mathlike_v1.py) failed registered fidelity (closures ~1e5). v2 mechanisms: a foundational pool (fraction --pool of nodes, spread over history) whose
members depend only on earlier pool members by preferential attachment; ordinary nodes depend on (a) earlier nodes of the same module, (b) pool members by
preferential attachment, (c) a small uniform share. Out-degree heavy tailed with mean --meandeg."""
import sys, random, argparse
ap = argparse.ArgumentParser(); ap.add_argument('n', type=int); ap.add_argument('out'); ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--mod', type=float, default=80); ap.add_argument('--p_same', type=float, default=0.14); ap.add_argument('--p_unif', type=float, default=0.01)
ap.add_argument('--pool', type=float, default=0.01); ap.add_argument('--meandeg', type=float, default=14.1); ap.add_argument('--pool_deg', type=float, default=4.0); ap.add_argument('--pool_unif', action='store_true')
a = ap.parse_args(); rng = random.Random(a.seed); n = a.n
mod = []; m = 0; left = 0
for i in range(n):
    if left <= 0: m += 1; left = max(5, int(rng.expovariate(1 / a.mod)))
    mod.append(m); left -= 1
start = {}
for i, x in enumerate(mod): start.setdefault(x, i)
isp = [rng.random() < a.pool for _ in range(n)]; isp[0] = True
pbag = []; plist = []; out = open(a.out, 'w'); out.write(f"#N\t{n}\n")
for i in range(n):
    ds = set()
    if i:
        if isp[i]:
            k = min(len(pbag), max(1, int(rng.expovariate(1 / a.pool_deg))))
            for _ in range(k):
                if pbag: ds.add((plist[rng.randrange(len(plist))] if a.pool_unif else pbag[rng.randrange(len(pbag))]))
        else:
            k = min(i, max(1, int(rng.lognormvariate(2.3, 0.8) * a.meandeg / 14.1)))
            for _ in range(k):
                r = rng.random()
                if r < a.p_same and i > start[mod[i]]: ds.add(rng.randrange(start[mod[i]], i))
                elif r < a.p_same + a.p_unif: ds.add(rng.randrange(i))
                elif pbag: ds.add(pbag[rng.randrange(len(pbag))])
    deps = sorted(ds)
    if isp[i]:
        pbag.extend(deps); pbag.append(i); plist.append(i)
    out.write(f"{i}\t1\t{mod[i]}\t{','.join(f'{d}:1' for d in deps)}\n")
