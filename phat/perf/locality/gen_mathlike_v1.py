#!/usr/bin/env python3
"""gen_mathlike.py N OUT.tsv [--seed S] [params] : generate a `mathlike` dependency graph in depstats.py input format (idx kind module deps).
Mechanisms (registered in PREREG-REALISTIC.md): modules of geometric-like size; out-degree heavy tailed; each dependency drawn from a mixture of
(a) same-module earlier declarations, (b) preferential attachment (hubs), (c) uniform over all earlier declarations."""
import sys, random, argparse
ap = argparse.ArgumentParser(); ap.add_argument('n', type=int); ap.add_argument('out'); ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--mod', type=float, default=80); ap.add_argument('--p_same', type=float, default=0.14); ap.add_argument('--p_hub', type=float, default=0.45)
ap.add_argument('--meandeg', type=float, default=14.1); ap.add_argument('--tail', type=float, default=1.6)
a = ap.parse_args(); rng = random.Random(a.seed); n = a.n
mod = []; m = 0; left = 0
for i in range(n):
    if left <= 0: m += 1; left = max(5, int(rng.expovariate(1 / a.mod)))
    mod.append(m); left -= 1
start = {}; 
for i, x in enumerate(mod): start.setdefault(x, i)
ends = []   # preferential-attachment bag: one entry per received reference plus one per node
bag = []; out = open(a.out, 'w'); out.write(f"#N\t{n}\n")
scale = a.meandeg * (a.tail - 1) / a.tail
for i in range(n):
    if i == 0: deps = []
    else:
        k = min(i, int(rng.paretovariate(a.tail) * scale * 0.55) if rng.random() < 0.9 else 0); ds = set()
        if rng.random() > 0.85: k = min(i, max(1, int(rng.expovariate(1 / a.meandeg))))
        for _ in range(k):
            r = rng.random()
            if r < a.p_same and i > start[mod[i]]: ds.add(rng.randrange(start[mod[i]], i))
            elif r < a.p_same + a.p_hub and bag: ds.add(bag[rng.randrange(len(bag))])
            else: ds.add(rng.randrange(i))
        deps = sorted(ds)
    for d in deps: bag.append(d)
    bag.append(i)
    out.write(f"{i}\t1\t{mod[i]}\t{','.join(f'{d}:1' for d in deps)}\n")
