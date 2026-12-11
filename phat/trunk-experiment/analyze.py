#!/usr/bin/env python3
"""analyze.py RESULT.json: applies the criteria of phat/trunk-prereg/04-PREREG-TRUNK.md (E1-E3, cost function J, inconclusive rule) to a Stage 1 result.
Writes analysis.md next to the input. Reads numbers only; no decision is hand-edited."""
import sys, json, math, random, statistics, os
r = json.load(open(sys.argv[1])); out = []; P = out.append
env = r['env']; B0 = env['B0']; Bs = env['Bs']; qs = env['qs']; raw = r['raw']; BINS = (10, 100, 1000, 10000)
# per (arm, bin, target) median over timed repeats
cell = {}
for n, rep, S, o, ms in raw: cell.setdefault((n, S, o), []).append(ms)
tm = {k: statistics.median(v) for k, v in cell.items()}; spread = {k: (max(v) - min(v)) / statistics.median(v) if statistics.median(v) > 0 else 0 for k, v in cell.items()}
def targets(S): return sorted({o for (n, s, o) in tm if s == S and n == 'G'})
def med(n, S): xs = [tm[(n, S, o)] for o in targets(S) if (n, S, o) in tm]; return statistics.median(xs) if xs else None
def inconc(n, S):
    xs = [spread[(n, S, o)] for o in targets(S) if (n, S, o) in spread]
    return bool(xs) and statistics.median(xs) > 0.30
P(f"# Stage 1 analysis (N={env['N']}, B0={B0}, runner: {env['platform']}, cpus {env['cpus']}, loadavg at start {env['loadavg']})\n")
P("Environment and cold protocol: guest page cache evicted (posix_fadvise) before each timed run; host-level state not controlled. Results below are for this run only.\n")
# E1
bad = {n: a['integrity'] for n, a in r['arms'].items() if a['integrity']['bad'] or a['integrity']['dig_bad']}
P(f"## E1 integrity\nArms with any closure mismatch or digest mismatch: {len(bad)} of {len(r['arms'])}. {'PASS' if not bad else 'FAIL: ' + json.dumps(bad)}\n")
# E2
P("## E2 invalidation soundness (at B0)")
e2 = True
for q, v in r['invalidation'].items():
    ok = v['missed_total'] == 0 and v['stale_total'] == 0 and v['n'] >= 50 and v['control_stale_total'] > 0
    cats = v['categories']; ok = ok and cats['cross'] >= 15 and cats['seed'] >= 10 and cats['seed_redef'] >= 5; e2 &= ok
    P(f"- {q}: mutations {v['n']} {cats}; missed reverse-closure members {v['missed_total']}; stale answers after dropping invalidated memos {v['stale_total']}; control (stale memos kept) stale answers {v['control_stale_total']} (must be above 0 for the check to be meaningful). {'PASS' if ok else 'FAIL or short sample'}")
P("Zero misses in a finite sample is necessary evidence, not proof.\n")
# E3
P("## E3 generative contribution (F versus the best conventional arm at the same memo budget)")
rng = random.Random(1); e3 = {}
for q in qs:
    f = f'F_{B0}_{q:g}'; conv = ['G', f'GM_{q:g}'] + ([f'GB_{q:g}'] if f'GB_{q:g}' in r['arms'] else []); wins = 0; rows = []
    for S in BINS:
        ts = [o for o in targets(S) if (f, S, o) in tm]
        if not ts: rows.append(f"  bin {S}: no targets"); continue
        best = min(conv, key=lambda n: med(n, S)); d = [(tm[(f, S, o)] - tm[(best, S, o)]) / tm[(best, S, o)] for o in ts if tm[(best, S, o)] > 0]
        boot = sorted(statistics.median(rng.choices(d, k=len(d))) for _ in range(2000)); lo, hi = boot[50], boot[1949]
        inc = inconc(f, S) or inconc(best, S); ok = (hi <= -0.10) and not inc; wins += ok
        rows.append(f"  bin {S}: F median {med(f, S):.3f} ms; best conventional {best} {med(best, S):.3f} ms; paired relative difference median {statistics.median(d):+.1%}, 95% CI [{lo:+.1%}, {hi:+.1%}]; {'inconclusive (spread above 30%)' if inc else ('F better by at least 10%' if ok else 'not shown better')}")
    e3[q] = wins >= 3; P(f"- q={q:g}: bins where F is better by at least 10% with the interval below -10%: {wins} of 4 -> {'E3 PASS' if e3[q] else 'E3 NOT MET'}"); out += rows
P("")
# E4/E6 descriptive
P("## E4 descriptive: median cold latency (ms) by bin, all arms\n"); P("| arm | " + " | ".join(str(S) for S in BINS) + " | first touch (ms) | minflt | majflt | mean opens | bytes |"); P("|---|" + "---|" * (len(BINS) + 5))
for n, a in r['arms'].items():
    P(f"| {n} | " + " | ".join('' if med(n, S) is None else f"{med(n, S):.3f}" + ('*' if inconc(n, S) else '') for S in BINS) + f" | {a['first_touch_ms']:.2f} | {a['minflt']} | {a['majflt']} | {a['mean_opens']:.1f} | {a['bytes']} |")
P("\n(* = inconclusive cell, spread above 30% between repeats.)\n")
# cost function
P("## Capacity sweep cost J(B)\nR = geometric mean over bins of F median / G median; X = cross-trunk edge fraction; Z = seed-table bytes / per-trunk index bytes (no store exists at Stage 1; amendment A8).\n")
def J(B, q, w):
    f = f'F_{B}_{q:g}'; rs = [med(f, S) / med('G', S) for S in BINS if med(f, S) and med('G', S)]
    if not rs: return None
    R = math.exp(sum(math.log(x) for x in rs) / len(rs)); X = r['cross'][str(B)]['cross_edge_fraction']
    Z = r['cross'][str(B)][f'q{q:g}']['memo_bytes_shared'] / r['arms'][f'P_{B}']['bytes']; return w[0] * R + w[1] * X + w[2] * Z
for q in qs:
    for label, w in (('prereg weights (0.5, 0.3, 0.2)', (0.5, 0.3, 0.2)), ('equal weights', (1 / 3, 1 / 3, 1 / 3))):
        js = {B: J(B, q, w) for B in Bs}; ok = {B: j for B, j in js.items() if j is not None}
        if not ok: continue
        m = min(ok.values()); bm = min(ok, key=ok.get); interior = bm not in (Bs[0], Bs[-1]); near = ok.get(B0) is not None and ok[B0] <= 1.10 * m
        P(f"- q={q:g}, {label}: " + ", ".join(f"B={B}: {j:.3f}" for B, j in ok.items()) + f"; minimum at B={bm} ({'interior' if interior else 'grid edge'}); B0 within 10% of minimum: {near}")
P("\nB0 is called distinguished only if it is within 10% of the minimum under both weightings and the minimum is interior. This analysis does not map any capacity to a G-order.\n")
P("## Cross-trunk statistics\n"); P("| B | trunks | cross-trunk edge fraction | seeds referenced from more than one trunk (q=0.1 / q=1) | shared memo bytes vs replicated (q=1) |"); P("|---|---|---|---|---|")
for B in Bs:
    c = r['cross'][str(B)]; a, b = c.get('q0.1'), c.get('q1')
    P(f"| {B} | {c['trunks']} | {c['cross_edge_fraction']:.3f} | {a['seeds_in_multiple_trunks'] if a else ''} of {a['seeds'] if a else ''} / {b['seeds_in_multiple_trunks'] if b else ''} of {b['seeds'] if b else ''} | {b['memo_bytes_shared'] if b else ''} vs {b['memo_bytes_replicated_per_referencing_trunk'] if b else ''} |")
supported = (not bad) and e2 and all(e3.values())
P(f"\n## Gate\nStage 2/3 gate (E1 and E2 and E3 for every q at 10M): {'PASSED' if supported else 'NOT PASSED. Result is negative or inconclusive for the architecture claim; do not run the 100M stage.'}\n")
open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'analysis.md'), 'w').write("\n".join(out)); print("\n".join(out))
