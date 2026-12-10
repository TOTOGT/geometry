#!/usr/bin/env python3
"""reverify_sample.py ROOT HI OUT : Lean truth versus four re-verification rules on a stratified sample of definition mutations.
Reuses the corpus generator and store of phat/scale-100m/harness (imported, not modified). See SPEC-AND-PREREG.md."""
import sys, os, re, json, subprocess, time, random
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scale-100m', 'harness'); sys.path.insert(0, H)
import store, wl
root, HI, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
ONLY = {int(x) for x in sys.argv[4].split(',')} if len(sys.argv) > 4 else None   # re-run only these mutations (same sample)
MAXERR = os.environ.get('REVERIFY_MAXERRORS')   # Lean stops at 100 errors by default and then prints no axiom reports: pass a large value to avoid a truncated truth set
S = store.Store(root, 'new10', 1)
env = dict(os.environ, PATH=os.path.expanduser('~/.elan/bin') + ':' + os.environ['PATH']); work = '/tmp/ps/reverify'; os.makedirs(work, exist_ok=True)
objs = {o: S.get(o) for o in range(HI)}; get = lambda x: objs[x]
def line(o, mut=None):
    r = objs[o]
    if r[0] == 0:
        ps = S.deps(o, 1); a = r[2] + (1 if mut == o else 0)
        return f"def d{r[1]} (x : Nat) : Nat := " + (f"d{objs[ps[0][0]][1]} x + {a}" if ps else f"x + {a}")
    return wl.lean_obj(o, r, get)
name = lambda o: f"d{objs[o][1]}" if objs[o][0] == 0 else f"n{o}"
HEAD = ["import Lean", "open Lean Elab Command", 'elab "#deps " n:ident : command => do', '  let env ← getEnv', '  let some ci := env.find? n.getId | throwError "missing"',
 '  let f := fun (c : Name) => c.toString.startsWith "d" || c.toString.startsWith "n"', '  let t := ci.type.getUsedConstants.filter f',
 '  let v := (match ci.value? with | some v => v.getUsedConstants | none => #[]).filter f', '  logInfo m!"DEPS|{n.getId}|{t.toList}|{v.toList}"']
def run(text, tag):
    p = f"{work}/{tag}.lean"; open(p, 'w').write(text); t = time.perf_counter()
    r = subprocess.run([os.path.expanduser('~/.elan/bin/lean')] + (['-DmaxErrors=' + MAXERR] if MAXERR else []) + [p], capture_output=True, text=True, env=env); return r.stdout + r.stderr, time.perf_counter() - t
byname = {name(o): o for o in range(HI)}
o1, dt = run("\n".join(HEAD + [line(o) for o in range(HI)] + [f"#deps {name(o)}" for o in range(HI)]) + "\n", 'extract')
assert o1.count(': error') == 0, 'baseline corpus does not elaborate cleanly'
ext = {}
for m in re.finditer(r'DEPS\|([^|]+)\|\[([^\]]*)\]\|\[([^\]]*)\]', o1):
    sp = lambda s: {byname[x.strip()] for x in s.split(',') if x.strip() in byname}; ext[byname[m.group(1)]] = (sp(m.group(2)), sp(m.group(3)))
adjD = {}; adjE = {}; adjV = {}
for o in range(HI):
    for d, c in S.deps(o): adjD.setdefault(d, set()).add(o)
    et, ev = ext.get(o, (set(), set()))
    for d in et | ev: adjE.setdefault(d, set()).add(o)
    for d in ev: adjV.setdefault(d, set()).add(o)
def rev(adj, roots):
    seen = set(roots); st = list(roots)
    while st:
        x = st.pop()
        for y in adj.get(x, ()):
            if y not in seen: seen.add(y); st.append(y)
    return seen
defs = [o for o in range(HI) if objs[o][0] == 0]; size = {d: len(rev(adjD, [d])) - 1 for d in defs}
bins = [(2, 5), (6, 20), (21, 60), (61, 10 ** 9)]; per = [13, 12, 13, 12]; rng = random.Random(20261210); chosen = []; short = {}
for (lo, hi), k in zip(bins, per):
    c = [d for d in defs if lo <= size[d] <= hi]; take = rng.sample(c, min(k, len(c))); chosen += [(d, (lo, hi)) for d in take]; short[f"{lo}-{hi}"] = {'candidates': len(c), 'requested': k, 'taken': len(take)}
if ONLY: chosen = [c for c in chosen if c[0] in ONLY]
res = {'maxErrors_option': MAXERR, 'objects': HI, 'seed': 20261210, 'baseline_extract_seconds': round(dt, 1), 'strata': short, 'mutations': []}
for i, (m, b) in enumerate(chosen):
    o2, dt = run("\n".join([line(o, m) for o in range(HI)] + [f"#print axioms {name(o)}" for o in range(HI) if objs[o][0] != 0]) + "\n", f'mut{m}')
    failed = set()
    for l in o2.splitlines():
        mm = re.match(r'.*lean:(\d+):\d+: error', l)
        if mm and int(mm.group(1)) <= HI: failed.add(int(mm.group(1)) - 1)
    T = set(failed)
    for blk in re.finditer(r"'(n\d+)' depends on axioms: \[([^\]]*)\]", o2):
        if 'sorryAx' in blk.group(2): T.add(byname[blk.group(1)])
    T.discard(m)
    R = {'declared': rev(adjD, [m]) - {m}, 'extracted': rev(adjE, [m]) - {m}, 'proof_term_only': rev(adjV, [m]) - {m}, 'module': set(range(HI)) - {m}}
    row = {'mutated': m, 'stratum': f"{b[0]}-{b[1]}", 'declared_closure_size': size[m], 'truth': len(T), 'lean_seconds': round(dt, 1)}
    for k, v in R.items():
        miss = sorted(T - v); row[k] = {'predicted': len(v), 'missed': len(miss), 'extra': len(v - T), 'sound': not miss, 'missed_kinds': sorted({objs[x][0] for x in miss}), 'missed_ids': miss[:10]}
    res['mutations'].append(row); json.dump(res, open(out, 'w'), indent=1)
    print(i + 1, len(chosen), m, row['truth'], {k: (row[k]['missed'], row[k]['extra']) for k in R}, flush=True)
