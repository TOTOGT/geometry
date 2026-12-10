import json, sys, statistics as st
d = json.load(open(sys.argv[1])); R = d['rows']; cfgs = d['configs']; bins = sorted({r['bin'] for r in R})
def pct(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))]
print('exact:', d['all_exact'])
print('config bin | wall med p95 max | per-node us | partitions | opens ms | first-q ms | cpu ms | cpu%% | read MB')
tab = {}
for c in cfgs:
    for b in bins:
        r = [x for x in R if x['config'] == c and x['bin'] == b]; w = [x['wall_ms'] for x in r]; pn = [1000 * x['wall_ms'] / max(1, x['queries']) for x in r]
        tab[(c, b)] = dict(wall=st.median(w), pn=st.median(pn), part=st.median(x['partitions'] for x in r), opn=st.median(x['open_ms'] for x in r), qf=st.median(x['q_first_ms'] for x in r), cpu=st.median(x['cpu_ms'] for x in r), rb=st.median(x['read_bytes'] for x in r), nodes=st.median(x['queries'] for x in r))
        t = tab[(c, b)]
        print('%-5s %5d | %8.2f %8.2f %8.2f | %6.1f | %5.1f | %6.2f | %6.2f | %7.1f | %3.0f%% | %6.2f' % (c, b, t['wall'], pct(w, .95), max(w), t['pn'], t['part'], t['opn'], t['qf'], t['cpu'], 100 * t['cpu'] / t['wall'], t['rb'] / 1e6))
print('\nratio of per-node cost, P100/P1 and P10/P1, and added wall decomposition (P100 minus P1)')
for b in bins:
    a, m, z = tab[('P1', b)], tab[('P10', b)], tab[('P100', b)]
    add_w = z['wall'] - a['wall']; add_fo = (z['opn'] + z['qf']) - (a['opn'] + a['qf'])
    print('bin %5d  pn P10/P1 %.2f  P100/P1 %.2f  | added wall %.2f ms, added open+first-query %.2f ms (%.0f%%)  | nodes %s/%s/%s' % (b, m['pn'] / a['pn'], z['pn'] / a['pn'], add_w, add_fo, 100 * add_fo / add_w if add_w > 0 else float('nan'), a['nodes'], m['nodes'], z['nodes']))
