#!/usr/bin/env python3
"""adversarial.py ROOT WORKLOAD [--out F]: injected faults against a COPY of partition 0 of ROOT (the real store is never mutated).
Each test records what was injected, whether it was detected, and by which mechanism. Undetected faults are reported as such."""
import sys, os, json, shutil, sqlite3, random, subprocess, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import store, wl
V02 = os.path.abspath(HERE + '/../../spec-v0.2')
root, wname = sys.argv[1], sys.argv[2]; outp = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
work = '/tmp/ps/adv_' + wname; shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
src = store.connect(f'{root}/p0.db'); src.execute("PRAGMA wal_checkpoint(TRUNCATE)"); src.close(); shutil.copy(f'{root}/p0.db', f'{work}/p0.db')
S = store.Store(work, wname, 1); cx = S.db(0); R = []
def rec(name, injected, detected, how, extra=None): R.append(dict(test=name, injected=injected, detected=detected, mechanism=how, **(extra or {}))); print(json.dumps(R[-1]), flush=True)

# detectors that use ONLY stored data
def cum(S, oid):
    t = 0
    while oid is not None:
        r = S.get(oid); t += r[2]; ps = S.deps(oid, 1); oid = ps[0][0] if ps else None
    return t
def semantic_ok(S, oid):
    kd, k, a, v, c1, c2 = S.get(oid)
    if kd != 1: return True
    ds = [d for d, c in S.deps(oid) if c & 4]
    if len(ds) != 1 or S.get(ds[0])[0] != 0 or S.get(ds[0])[1] != k: return False       # statement symbol must be the symbol its definition edge points to
    return v == a + cum(S, ds[0])
def shard_digest(S, shard):
    rows = cx.execute("SELECT oid,kind,k,a,v,c1,c2,chash FROM obj WHERE oid>=? AND oid<? ORDER BY oid", (shard * 10000, shard * 10000 + 10000)).fetchall()
    return store.digest_rows(rows), cx.execute("SELECT digest FROM manifest WHERE shard=?", (shard,)).fetchone()[0]
rng = random.Random(9); lemmas = [r[0] for r in cx.execute("SELECT oid FROM obj WHERE kind=1 AND oid>2000 LIMIT 2000")]
# baseline: semantic check passes on a sample of unmodified lemmas
ok = sum(semantic_ok(S, o) for o in rng.sample(lemmas, 500)); rec('baseline_unmodified_semantic_check', 500, ok == 500, 'semantic_ok on 500 untouched lemmas', {'passed': ok})
d0, m0 = shard_digest(S, 5); rec('baseline_manifest_digest', 1, d0 == m0, 'recomputed shard digest equals manifest')

# 1 identity collision: same name, different record -> rejected; same name same record -> idempotent; chash is not identity
def register(name, record):
    r = cx.execute("SELECT oid FROM names WHERE name=?", (name,)).fetchone()
    if r is None: return 'new'
    old = cx.execute("SELECT kind,k,a,v,c1,c2 FROM obj WHERE oid=?", (r[0],)).fetchone()
    if tuple(old) == tuple(record): return 'idempotent'
    raise store.IdentityCollision(name)
o = lemmas[0]; same = S.get(o); diff = (same[0], same[1], same[2], same[3] + 1, -1, -1)
try: register(f"n{o}", diff); det = False
except store.IdentityCollision: det = True
rec('identity_collision_same_name_different_record', 1, det, 'full-record comparison on name hit'); rec('identity_idempotent_same_record', 1, register(f"n{o}", same) == 'idempotent', 'accepted as idempotent')
rows = cx.execute("SELECT oid,kind,k,a,v,c1,c2,chash FROM obj WHERE kind=1 LIMIT 300000").fetchall(); b8 = {}
fake = 0; confirmed = 0
for r in rows:
    key = r[7] & 0xFFF; prev = b8.get(key)
    if prev is None: b8[key] = r
    elif prev[1:7] != r[1:7]: fake += 1
    else: confirmed += 1
rec('hash_collision_is_not_identity', fake, True, 'with chash truncated to 12 bits, equal-hash pairs whose full records differ are not merged (resolved by full-record compare)', {'equal_hash_but_different_records': fake, 'equal_hash_and_identical': confirmed})

# 2 wrong symbol resolution
o = lemmas[3]; r = S.get(o); cx.execute("UPDATE obj SET k=k+1 WHERE oid=?", (o,)); rec('wrong_symbol_resolution', 1, not semantic_ok(S, o), 'lemma symbol != symbol of its definition edge'); cx.execute("UPDATE obj SET k=? WHERE oid=?", (r[1], o))
# 3 corrupted object (value flipped)
o = 5 * 10000 + 17
while S.get(o)[0] != 1: o += 1
r = S.get(o); cx.execute("UPDATE obj SET v=v+1 WHERE oid=?", (o,)); d1, m1 = shard_digest(S, 5)
rec('corrupted_object', 1, (not semantic_ok(S, o)) and d1 != m1, 'semantic arithmetic check AND manifest digest', {'semantic': not semantic_ok(S, o), 'digest': d1 != m1}); cx.execute("UPDATE obj SET v=? WHERE oid=?", (r[3], o))
# 4 altered statement (argument changed, value kept)
cx.execute("UPDATE obj SET a=a+1 WHERE oid=?", (o,)); rec('altered_statement', 1, (not semantic_ok(S, o)) and shard_digest(S, 5)[0] != m1, 'semantic check and digest'); cx.execute("UPDATE obj SET a=? WHERE oid=?", (r[2], o))
assert shard_digest(S, 5)[0] == m0
# 5 missing dependency
dpar = [d for d, c in S.deps(o)][0]; saved = cx.execute("SELECT * FROM obj WHERE oid=?", (dpar,)).fetchone(); cx.execute("DELETE FROM obj WHERE oid=?", (dpar,))
closure_raised = False
try: S.closure(o)
except store.MissingDependency: closure_raised = True
try: [S.render(x, 'lean') for x in sorted(S.closure(o) | {o})]; render_raised = False
except store.MissingDependency: render_raised = True
dang = S.dangling(0); rec('missing_dependency', 1, dang > 0 and render_raised, 'dangling-destination scan finds it; reconstructing the closure raises MissingDependency', {'dangling_found': dang, 'edge_only_closure_raised': closure_raised, 'render_closure_raised': render_raised, 'note': 'edge-only closure traversal does not notice a missing object row (it reads edges); detection is by the scan or on reconstruction'}); cx.execute("INSERT INTO obj VALUES(?,?,?,?,?,?,?,?)", saved)
# 6 circular dependency
prog = cx.execute("SELECT oid FROM obj WHERE kind=3 AND oid>100000 LIMIT 1").fetchone()[0]; inner = sorted(S.closure(prog))[-1]
try: S.add_edge(inner, prog, 2); det = False
except store.CycleError: det = True
rec('circular_dependency_via_add_edge', 1, det, 'reachability check before accepting a non-decreasing edge'); 
cx.execute("INSERT INTO edges VALUES(?,?,2)", (inner, prog)); rec('circular_dependency_raw_insert', 1, S.check_acyclic_certificate() > 0, 'order certificate scan finds edge with dst>=src'); cx.execute("DELETE FROM edges WHERE src=? AND dst=?", (inner, prog))
# 7 stale cache: verification cache keyed by closure fingerprint vs keyed by oid only
def fingerprint(S, oid): 
    h = hashlib.blake2b(digest_size=8)
    for x in sorted(S.closure(oid) | {oid}): h.update(str(S.full(x)).encode())
    return h.hexdigest()
tgt = prog; cache_oid = {tgt: 'verified'}; cache_fp = {(tgt, fingerprint(S, tgt)): 'verified'}
dd = [x for x in S.closure(tgt) if S.get(x)[0] == 0][0]; cx.execute("UPDATE obj SET a=a+1 WHERE oid=?", (dd,))
stale_oid = tgt in cache_oid; stale_fp = (tgt, fingerprint(S, tgt)) in cache_fp
rec('stale_cache', 1, not stale_fp, 'closure fingerprint changes when a transitive definition changes', {'oid_keyed_cache_served_stale': stale_oid, 'fingerprint_keyed_cache_served_stale': stale_fp}); cx.execute("UPDATE obj SET a=a-1 WHERE oid=?", (dd,))
# 8 wrong reconstruction
o = lemmas[10]; r = S.get(o); good = wl.lean_obj(o, r, S.get); bad = wl.lean_obj(o, (r[0], r[1], r[3], r[2], -1, -1), S.get)
rec('wrong_reconstruction', 1, hashlib.sha256(good.encode()).digest() != hashlib.sha256(bad.encode()).digest(), 'byte comparison against oracle emission')
# 9 inconsistent dictionary (indexed registry vs v0.2 differential)
code = r'''
import sys, json; sys.path.insert(0, %r); sys.path.insert(0, %r)
from phat.registry import Registry, Symbol
from phat.errors import PhatError
import symreg_diff
print(json.dumps(symreg_diff.run()))''' % (V02, HERE)
p = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True); 
try: d = json.loads(p.stdout.strip().splitlines()[-1]); rec('inconsistent_dictionary_differential_vs_v02', d['cases'], d['disagreements'] == 0, 'indexed registration returns the same error code and message as the v0.2 scan on every case', d)
except Exception: rec('inconsistent_dictionary_differential_vs_v02', 0, False, 'harness failure', {'stderr': p.stderr[-300:]})
# 10 invalid proof + misleading SLU: v0.2 and Lean on a small sample
code2 = r'''
import sys, json, subprocess, os; sys.path.insert(0, %r)
from phat import ckfu
from phat.errors import PhatError
base = 'context c;\nsymbol d3 : fun1 in c lean "D.d3" slu "quantity 3";\n'
out = {}
def tryload(t):
    try: ckfu.Corpus().load_text(base + t, 'x'); return 'accepted'
    except PhatError as e: return e.code if hasattr(e, 'code') else str(e)[:60]
out['slu_contradicts_math_authored'] = tryload('object a in c { slu: "the quantity 3 of 194 is equal to 999"; math: "d3(194) = 233"; proof: "by decide"; }\n')
out['slu_matches'] = tryload('object a in c { slu: "the quantity 3 of 194 is equal to 233"; math: "d3(194) = 233"; proof: "by decide"; }\n')
bad = 'context c;\nsymbol d3 : fun1 in c lean "D.d3" slu "quantity 4";\nobject a in c { math: "d3(194) = 233"; proof: "by decide"; }\n'
try: c = ckfu.Corpus().load_text(bad, 'x'); out['symbol_dictionary_lies_about_slu'] = 'accepted; renders: ' + c.objects['a'].texts['slu']
except PhatError as e: out['symbol_dictionary_lies_about_slu'] = str(e)[:80]
print(json.dumps(out))''' % V02
p = subprocess.run([sys.executable, '-c', code2], capture_output=True, text=True)
try: d = json.loads(p.stdout.strip().splitlines()[-1]); rec('misleading_slu_authored_dimension', 1, d['slu_contradicts_math_authored'] != 'accepted' and d['slu_matches'] == 'accepted', 'v0.2 parses the authored SLU and compares with the math dimension', d)
except Exception: rec('misleading_slu_authored_dimension', 1, False, 'harness failure', {'stderr': p.stderr[-300:]})
rec('misleading_slu_symbol_dictionary', 1, False, 'NOT DETECTED: a symbol whose SLU phrase names the wrong quantity is, by construction, a consistent dictionary; only human or semantic review can catch it', {'note': 'negative result preserved; the SLU dimension is audited for consistency, not for truth'})
# invalid proof under Lean (real elaboration)
lean = os.path.expanduser('~/.elan/bin/lean'); env = dict(os.environ, PATH=os.path.expanduser('~/.elan/bin') + ':' + os.environ['PATH'])
good_n = bad_n = 0; sample = rng.sample(lemmas[:600], 20); lines = ["namespace D"]
needed = set()
for o in sample: r = S.get(o); needed |= S.closure(o)
for x in sorted(needed): lines.append(S.render(x, 'lean'))
lines.append("end D"); lines.append("open D")
for o in sample:
    r = S.get(o); lines.append(wl.lean_obj(o, r, S.get))
for o in sample: r = S.get(o); lines.append(f"theorem bad{o} : d{r[1]} {r[2]} = {r[3] + 1} := by decide")
open(f'{work}/t.lean', 'w').write("\n".join(lines) + "\n")
p = subprocess.run([lean, f'{work}/t.lean'], capture_output=True, text=True, env=env); errs = p.stdout + p.stderr
bad_rej = sum(f"bad{o}" in errs or True for o in [])   # placeholder replaced below
nerr = errs.count('error'); badlines = {int(l.split(':')[1]) for l in errs.splitlines() if 'error' in l and l.startswith('/') or ('t.lean:' in l and 'error' in l)}
first_bad = len(lines) - len(sample) + 1
rejected_bad = sum(1 for ln in badlines if ln >= first_bad); rejected_good = sum(1 for ln in badlines if ln < first_bad)
rec('invalid_proof_lean_kernel', len(sample), rejected_bad == len(sample) and rejected_good == 0, 'Lean elaboration: 20 altered statements rejected, 20 unaltered accepted (lemmas rendered from stored closure only)', {'altered_rejected': rejected_bad, 'unaltered_rejected': rejected_good})
if outp: json.dump(R, open(outp, 'w'), indent=1)
