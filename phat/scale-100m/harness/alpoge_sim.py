#!/usr/bin/env python3
"""Cumulative-mathematics simulation (cost accounting, NOT evidence of discovery): a workload PREMISE, not a claim.
Generation g has MAJORS[g] major theorems. Each major theorem m owns a block: m itself, LEM lemmas, CONS consequences.
  major       3..8 proof dependencies on earlier objects chosen by preferential attachment (in-degree + 1)
  lemma       depends on its major and 1..2 earlier objects (pref. attachment)
  consequence depends on 2 lemmas of its own block and 1 earlier object (pref. attachment)
  every FOUNDATION_EVERY generations a foundational definition (an early, high in-degree node) changes.
Accounting per generation, in objects verified:
  REUSE    only the new block objects are verified (their dependencies are verified, cached and fingerprint-checked)
  REBUILD  each new block is verified together with its whole dependency closure (no persistent verified store)
  INVALIDATION after a foundational change: reverse closure on declared edges (fine grained) vs every object created after the changed node's module (coarse)
Converted to time with a MEASURED per-object Lean cost (deps_lean.py) when given; otherwise left in objects."""
import sys, os, json, time, random, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--majors', default='5,10,20,40,80,160'); ap.add_argument('--lem', type=int, default=300); ap.add_argument('--cons', type=int, default=3000)
ap.add_argument('--seed', type=int, default=20261209); ap.add_argument('--foundation-every', type=int, default=3); ap.add_argument('--out', default=None); ap.add_argument('--ms-per-object', type=float, default=None)
ap.add_argument('--db', default=None); a = ap.parse_args(); rng = random.Random(a.seed); MAJ = [int(x) for x in a.majors.split(',')]
N = sum(m * (1 + a.lem + a.cons) for m in MAJ); src = np.zeros(N * 5, dtype=np.int64); dst = np.zeros(N * 5, dtype=np.int64); ne = 0
ends = np.zeros(N * 5 + 8, dtype=np.int64); nends = 0       # preferential attachment: endpoints of all edges so far (+ every node once)
nid = 0; gen_of = np.zeros(N, dtype=np.int16); block_of = np.zeros(N, dtype=np.int32); blocks = []; gen_blocks = []
def pa():
    # choose proportionally to (in-degree + 1): half from the endpoint list, half uniformly (the +1)
    if nid == 0: return None
    if nends and rng.random() < 0.7: return int(ends[rng.randrange(nends)])
    return rng.randrange(nid)
def add_edge(s, d):
    global ne, nends
    src[ne] = s; dst[ne] = d; ne += 1; ends[nends] = d; nends += 1
t0 = time.perf_counter()
for g, M in enumerate(MAJ):
    gb = []
    for _ in range(M):
        lo = nid; m = nid; nid += 1
        for d in {pa() for _ in range(rng.randint(3, 8))} - {None, m}: add_edge(m, d)
        lems = []
        for _ in range(a.lem):
            l = nid; nid += 1; lems.append(l); add_edge(l, m)
            for d in {pa() for _ in range(rng.randint(1, 2))} - {None, l, m}: add_edge(l, d)
        for _ in range(a.cons):
            c = nid; nid += 1; x, y = rng.sample(lems, 2); add_edge(c, x); add_edge(c, y)
            d = pa()
            if d is not None and d not in (c, x, y): add_edge(c, d)
        gen_of[lo:nid] = g; block_of[lo:nid] = len(blocks); blocks.append((lo, nid, g)); gb.append(len(blocks) - 1)
    gen_blocks.append(gb)
src = src[:ne]; dst = dst[:ne]; N = nid
order = np.argsort(src, kind='stable'); indptr = np.zeros(N + 1, dtype=np.int64); np.add.at(indptr, src + 1, 1); indptr = np.cumsum(indptr); indices = dst[order]
def closure_mask(starts):
    seen = np.zeros(N, dtype=bool); fr = np.unique(np.array(starts, dtype=np.int64)); seen[fr] = True
    while fr.size:
        cnt = indptr[fr + 1] - indptr[fr]; tot = int(cnt.sum())
        if tot == 0: break
        idx = np.repeat(indptr[fr] - np.concatenate(([0], np.cumsum(cnt)[:-1])), cnt) + np.arange(tot)
        nb = np.unique(indices[idx]); nb = nb[~seen[nb]]; seen[nb] = True; fr = nb
    return seen
# reverse CSR for invalidation
rorder = np.argsort(dst, kind='stable'); rptr = np.zeros(N + 1, dtype=np.int64); np.add.at(rptr, dst + 1, 1); rptr = np.cumsum(rptr); rind = src[rorder]
def rev_closure(root):
    seen = np.zeros(N, dtype=bool); fr = np.array([root]); seen[root] = True
    while fr.size:
        cnt = rptr[fr + 1] - rptr[fr]; tot = int(cnt.sum())
        if tot == 0: break
        idx = np.repeat(rptr[fr] - np.concatenate(([0], np.cumsum(cnt)[:-1])), cnt) + np.arange(tot)
        nb = np.unique(rind[idx]); nb = nb[~seen[nb]]; seen[nb] = True; fr = nb
    seen[root] = False; return seen
res = {'params': {'majors_per_generation': MAJ, 'lemmas_per_major': a.lem, 'consequences_per_major': a.cons, 'seed': a.seed, 'foundation_every': a.foundation_every},
       'objects': int(N), 'edges': int(ne), 'build_s': round(time.perf_counter() - t0, 1), 'generations': []}
indeg = np.bincount(dst, minlength=N); fnd_candidates = np.argsort(-indeg[: blocks[MAJ[0] - 1][1]])[:50]
rebuilt_total = reused_total = 0; cum = 0; t1 = time.perf_counter()
for g, gb in enumerate(gen_blocks):
    new = sum(blocks[b][1] - blocks[b][0] for b in gb); rebuild = 0; older_dep = 0; deps_total = 0; clos_sizes = []
    for b in gb[:: max(1, len(gb) // 12)]:          # sample up to ~12 blocks per generation for the REBUILD closure (marked sampled; scaled by block count)
        lo, hi, _ = blocks[b]; mk = closure_mask(np.arange(lo, hi))      # closure of the major theorem
        # a block's own objects are verified as part of the block; closure outside the block is what REBUILD must add
        outside = int(mk[:lo].sum()); clos_sizes.append(outside); rebuild += (hi - lo) + outside
    sampled = len(range(0, len(gb), max(1, len(gb) // 12)))
    rebuild_est = rebuild * len(gb) / sampled
    for b in gb[:: max(1, len(gb) // 12)]:
        lo, hi, _ = blocks[b]; sl = slice(indptr[lo], indptr[hi]); d = indices[sl]; older_dep += int((d < lo).sum()); deps_total += d.size
    row = {'generation': g, 'blocks': len(gb), 'new_objects': int(new), 'corpus_after': int(cum + new), 'REUSE_objects_verified': int(new), 'REBUILD_objects_verified_est': int(rebuild_est),
           'rebuild_over_reuse': round(rebuild_est / new, 2), 'median_outside_closure_of_a_major': int(np.median(clos_sizes)), 'max_outside_closure_sampled': int(max(clos_sizes)),
           'fraction_of_dependencies_pointing_to_earlier_objects(sampled blocks)': round(older_dep / max(1, deps_total), 3), 'rebuild_blocks_sampled': sampled}
    cum += new; reused_total += new; rebuilt_total += rebuild_est
    if (g + 1) % a.foundation_every == 0:
        f = int(fnd_candidates[rng.randrange(len(fnd_candidates))]); rv = rev_closure(f); fine = int(rv[:cum].sum()); coarse = int(cum - f - 1)
        row['foundational_change'] = {'changed_object': f, 'objects_created_before_change': int(cum), 'fine_grained_reverification_set': fine, 'coarse_all_later_objects': coarse,
                                      'fine_fraction_of_corpus': round(fine / cum, 4)}
    res['generations'].append(row)
res['totals'] = {'REUSE_objects_verified': int(reused_total), 'REBUILD_objects_verified_est': int(rebuilt_total), 'rebuild_over_reuse': round(rebuilt_total / reused_total, 2)}
if a.ms_per_object: res['totals'].update({'ms_per_object_measured_lean': a.ms_per_object, 'REUSE_hours': round(reused_total * a.ms_per_object / 3.6e6, 3), 'REBUILD_hours_est': round(rebuilt_total * a.ms_per_object / 3.6e6, 3)})
res['analysis_s'] = round(time.perf_counter() - t1, 1)
res['caveat'] = 'Cost accounting over a synthetic dependency structure. It shows how much verification work a persistent verified store avoids; it does not show that new mathematics would be found or that real dependencies look like this.'
print(json.dumps(res, indent=1)); 
if a.out: json.dump(res, open(a.out, 'w'), indent=1)
