#!/usr/bin/env python3
"""L side, incremental builds with real `lake`: module-per-shard Lean project where each shard imports exactly the definition blocks and
earlier shards it references (the best case for module granularity). Change one definition, rebuild, count rebuilt modules and objects in them,
and compare with the fine-grained reverification set from the dependency store (declared reverse closure restricted to kinds 0..2)."""
import sys, os, re, json, subprocess, shutil, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import store, wl
root, wname, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); SH = int(sys.argv[4]) if len(sys.argv) > 4 else 1000; BLK = 100
S = store.Store(root, wname, 1); P = '/tmp/ps/lake_' + wname; shutil.rmtree(P, ignore_errors=True); os.makedirs(P + '/Defs'); os.makedirs(P + '/Sh')
env = dict(os.environ, PATH=os.path.expanduser('~/.elan/bin') + ':' + os.environ['PATH'])
recs = {o: S.get(o) for o in range(N)}; get = lambda x: recs[x]
kept = [o for o in range(N) if recs[o][0] in (0, 1, 2)]; mod_of = {}
symblock = lambda k: k // BLK
def_oid = {recs[o][1]: o for o in kept if recs[o][0] == 0}
for o in kept:
    mod_of[o] = f"Defs.B{symblock(recs[o][1])}" if recs[o][0] == 0 else f"Sh.S{o // SH}"
text = {}; imports = {}
for o in kept:
    m = mod_of[o]; text.setdefault(m, []); imports.setdefault(m, set())
    r = recs[o]
    if r[0] == 0:
        ps = S.deps(o, 1); text[m].append(wl.lean_def(wl.W(wname, 1), r[1]) if False else (f"def d{r[1]} (x : Nat) : Nat := " + (f"d{recs[ps[0][0]][1]} x + {r[2]}" if ps else f"x + {r[2]}")))
    else: text[m].append(wl.lean_obj(o, r, get))
    for d, c in S.deps(o):
        if d in mod_of and mod_of[d] != m: imports[m].add(mod_of[d])
for m, lines in text.items():
    path = P + '/' + m.replace('.', '/') + '.lean'; os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write("".join(f"import {i}\n" for i in sorted(imports[m])) + "\n".join(lines) + "\n")
open(P + '/lakefile.toml', 'w').write('name = "scale"\ndefaultTargets = ["scale"]\n[[lean_lib]]\nname = "scale"\nroots = [' + ", ".join(f'"{m}"' for m in sorted(text)) + ']\nglobs = [' + ", ".join(f'"{m}"' for m in sorted(text)) + ']\n')
open(P + '/lean-toolchain', 'w').write('leanprover/lean4:v4.32.0\n')
def lake():
    t = time.perf_counter(); r = subprocess.run(['lake', 'build'], cwd=P, capture_output=True, text=True, env=env); return r.stdout + r.stderr, time.perf_counter() - t
out, dt = lake(); first = {'seconds': round(dt, 1), 'modules': len(text), 'built_lines': len(re.findall(r'Built ', out)), 'errors': out.count('error'), 'tail': out.strip().splitlines()[-2:]}
out, dt = lake(); noop = {'seconds': round(dt, 1), 'built_lines': len(re.findall(r'Built ', out))}
res = {'workload': wname, 'objects_in_project(kinds 0..2)': len(kept), 'modules': len(text), 'objects_per_shard': SH, 'definitions_per_block': BLK, 'first_build': first, 'noop_rebuild': noop, 'mutations': []}
print(json.dumps(res), flush=True)
adj = {}
for o in kept:
    for d, c in S.deps(o): adj.setdefault(d, set()).add(o)
def rev(root_):
    seen = {root_}; st = [root_]
    while st:
        x = st.pop()
        for y in adj.get(x, ()):
            if y in mod_of and y not in seen: seen.add(y); st.append(y)
    return seen - {root_}
rng = random.Random(4); cand = [o for o in kept if recs[o][0] == 0 and len(rev(o)) > 3]
for m in rng.sample(cand, min(4, len(cand))):
    path = P + '/' + mod_of[m].replace('.', '/') + '.lean'; src = open(path).read(); name = f"def d{recs[m][1]} "
    new = re.sub(r'(def d%d \(x : Nat\) : Nat := .*?)(\d+)$' % recs[m][1], lambda mm: mm.group(1) + str(int(mm.group(2)) + 1), src, count=1, flags=re.M)
    assert new != src; open(path, 'w').write(new); out, dt = lake()
    rebuilt = set(re.findall(r'Built ([\w.]+)', out)); objs_in = sum(len(text[x]) for x in rebuilt if x in text)
    fine = rev(m); row = {'mutated_def_oid': m, 'module': mod_of[m], 'lake_seconds': round(dt, 1), 'modules_rebuilt': len(rebuilt), 'objects_in_rebuilt_modules': objs_in,
                          'fine_grained_reverification_set(declared reverse closure)': len(fine), 'overhead_factor_module_vs_fine': round(objs_in / max(1, len(fine) + 1), 1), 'errors_after_change': out.count('error')}
    res['mutations'].append(row); print(json.dumps(row), flush=True); open(path, 'w').write(src); lake()
json.dump(res, open(HERE + '/../results/s1-lake-incremental-%s.json' % wname, 'w'), indent=1)
