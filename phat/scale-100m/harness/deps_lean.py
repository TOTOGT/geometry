#!/usr/bin/env python3
"""deps_lean.py ROOT WORKLOAD HI: Lean-checked dependency experiment on objects [0,HI) of a store.
(1) declared edges (store) vs edges extracted by Lean from the elaborated terms (type constants = logical, value constants = proof)
(2) invalidation: mutate one definition, let Lean decide which declarations fail or depend on a failed one (sorryAx in #print axioms),
    compare with the sets predicted by (a) declared reverse closure, (b) extracted reverse closure, (c) proof-term (value) edges only,
    (d) module granularity (everything importing the changed module)."""
import sys, os, re, json, subprocess, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import store, wl
root, wname, HI = sys.argv[1], sys.argv[2], int(sys.argv[3]); out = sys.argv[4]
S = store.Store(root, wname, 1); env = dict(os.environ, PATH=os.path.expanduser('~/.elan/bin') + ':' + os.environ['PATH']); work = '/tmp/ps/deps_' + wname; os.makedirs(work, exist_ok=True)
objs = {}
for o in range(HI):
    r = S.get(o); objs[o] = r
get = lambda x: objs[x]
def line(o, mut=None):
    r = objs[o]
    if r[0] == 0:
        ps = S.deps(o, 1); a = r[2] + (1 if mut == o else 0)
        return f"def d{r[1]} (x : Nat) : Nat := " + (f"d{objs[ps[0][0]][1]} x + {a}" if ps else f"x + {a}")
    return wl.lean_obj(o, r, get)
def name(o): return f"d{objs[o][1]}" if objs[o][0] == 0 else f"n{o}"
HEAD = ["import Lean", "open Lean Elab Command",
 'elab "#deps " n:ident : command => do',
 '  let env ← getEnv', '  let some ci := env.find? n.getId | throwError "missing"',
 '  let f := fun (c : Name) => c.toString.startsWith "d" || c.toString.startsWith "n"',
 '  let t := ci.type.getUsedConstants.filter f', '  let v := (match ci.value? with | some v => v.getUsedConstants | none => #[]).filter f',
 '  logInfo m!"DEPS|{n.getId}|{t.toList}|{v.toList}"']
def run(text, tag):
    p = f"{work}/{tag}.lean"; open(p, 'w').write(text); t = time.perf_counter()
    r = subprocess.run([os.path.expanduser('~/.elan/bin/lean'), p], capture_output=True, text=True, env=env); return r.stdout + r.stderr, time.perf_counter() - t, p
# (1) extraction
body = [line(o) for o in range(HI)]; txt = "\n".join(HEAD + body + [f"#deps {name(o)}" for o in range(HI)]) + "\n"
res = {'objects': HI, 'workload': wname}
o1, dt, p = run(txt, 'extract'); res['lean_seconds_extract'] = round(dt, 1); res['lean_errors_in_unmutated_corpus'] = o1.count(': error')
byname = {name(o): o for o in range(HI)}
ext = {}
for m in re.finditer(r'DEPS\|([^|]+)\|\[([^\]]*)\]\|\[([^\]]*)\]', o1):
    n, t, v = m.group(1), m.group(2), m.group(3); sp = lambda s: {byname[x.strip()] for x in s.split(',') if x.strip() in byname}
    ext[byname[n]] = (sp(t), sp(v))
res['objects_extracted'] = len(ext)
cmp = {'logical': [0, 0, 0, 0], 'proof': [0, 0, 0, 0]}      # match, declared_only, extracted_only, objects
by_kind = {}
for o in range(HI):
    dec = S.deps(o); dl = {d for d, c in dec if c & 1}; dp = {d for d, c in dec if c & 2}; et, ev = ext.get(o, (set(), set()))
    k = objs[o][0]; bk = by_kind.setdefault(k, {'objects': 0, 'logical_match': 0, 'logical_declared_only': 0, 'logical_extracted_only': 0, 'proof_match': 0, 'proof_declared_only': 0, 'proof_extracted_only': 0}); bk['objects'] += 1
    bk['logical_match'] += len(dl & et); bk['logical_declared_only'] += len(dl - et); bk['logical_extracted_only'] += len(et - dl)
    bk['proof_match'] += len(dp & ev); bk['proof_declared_only'] += len(dp - ev); bk['proof_extracted_only'] += len(ev - dp)
res['declared_vs_extracted_by_kind(0 def,1 lemma,2 theorem,3 programme)'] = by_kind
# (2) invalidation by mutation
def rev(adj, roots):
    seen = set(roots); st = list(roots)
    while st:
        x = st.pop()
        for y in adj.get(x, ()): 
            if y not in seen: seen.add(y); st.append(y)
    return seen
adjD = {}; adjE = {}; adjV = {}
for o in range(HI):
    for d, c in S.deps(o): adjD.setdefault(d, set()).add(o)
    et, ev = ext.get(o, (set(), set()))
    for d in et | ev: adjE.setdefault(d, set()).add(o)
    for d in ev: adjV.setdefault(d, set()).add(o)
defs = [o for o in range(HI) if objs[o][0] == 0]; rng = random.Random(4); muts = []
leafs = [d for d in defs if len(rev(adjD, [d])) > 1]
muts = rng.sample(leafs, 5); res['mutations'] = []
for m in muts:
    body = [line(o, m) for o in range(HI)]
    txt = "\n".join(body + [f"#print axioms {name(o)}" for o in range(HI) if objs[o][0] != 0]) + "\n"; o2, dt, p = run(txt, f'mut{m}')
    failed = set()
    for l in o2.splitlines():
        mm = re.match(r'.*lean:(\d+):\d+: error', l)
        if mm and int(mm.group(1)) <= HI: failed.add(int(mm.group(1)) - 1)
    affected = set(failed)
    for blk in re.finditer(r"'(n\d+)' depends on axioms: \[([^\]]*)\]", o2):
        if 'sorryAx' in blk.group(2): affected.add(byname[blk.group(1)])
    if not failed and not affected: pass
    truth = affected - {m} if False else affected
    P = {'declared_reverse_closure': rev(adjD, [m]) - {m}, 'extracted_reverse_closure': rev(adjE, [m]) - {m}, 'extracted_proof_term_edges_only': rev(adjV, [m]) - {m},
         'module_granularity_all_objects_in_range': set(range(HI)) - {m}}
    prog = {o for o in range(HI) if objs[o][0] == 3}
    P2 = {k: v - prog for k, v in P.items()}
    row = {'programme_nodes_note': 'programme proofs use `have _ := n` which Lean erases from the term: their declared dependencies are NOT enforced by Lean, so Lean truth excludes them; rows below with suffix _no_programmes compare on definitions, lemmas and theorems only', 'mutated_def_oid': m, 'symbol': objs[m][1], 'truly_failed_or_depending_on_failure': len(truth), 'truly_failed_own_proof': len(failed), 'lean_seconds': round(dt, 1)}
    for k, v in P2.items(): row[k + '_no_programmes'] = {'predicted': len(v), 'sound_(truth_subset_of_prediction)': truth <= v, 'missed': len(truth - v), 'over_invalidated': len(v - truth)}
    for k, v in P.items(): row[k] = {'predicted': len(v), 'sound_(truth_subset_of_prediction)': truth <= v, 'missed': len(truth - v), 'over_invalidated': len(v - truth)}
    res['mutations'].append(row); print(json.dumps(row), flush=True)
# (3) change classes counted on the declared graph over the whole store (no Lean): who must be re-examined
def count_change(kind, mask):
    return None
json.dump(res, open(out, 'w'), indent=1); print(json.dumps({k: v for k, v in res.items() if k != 'mutations'}, indent=1)[:2500])
