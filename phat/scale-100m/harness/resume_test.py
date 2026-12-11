#!/usr/bin/env python3
"""Interrupted-write test: SIGKILL the ingest at random moments, resume, and compare with a clean build (manifest digests,
row counts, edge counts, fidelity). Nothing lost, nothing duplicated."""
import sys, os, json, time, random, signal, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store, wl
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300000; HERE = os.path.dirname(os.path.abspath(__file__))
def build(root, timeout=None):
    p = subprocess.Popen([sys.executable, HERE + '/build.py', root, 'new10', str(N), '--tower', '--procs', '1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try: p.wait(timeout=timeout); return 'completed'
    except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); time.sleep(0.3); return 'killed'
def snap(root):
    cx = store.connect(root + '/p0.db'); r = {'obj': cx.execute("SELECT COUNT(*) FROM obj").fetchone()[0], 'names': cx.execute("SELECT COUNT(*) FROM names").fetchone()[0],
        'edges': cx.execute("SELECT COUNT(*) FROM edges").fetchone()[0], 'manifest': cx.execute("SELECT shard,n,digest,edges FROM manifest ORDER BY shard").fetchall()}; cx.close(); return r
clean, dirty = '/tmp/ps/resume_clean', '/tmp/ps/resume_dirty'
for d in (clean, dirty): shutil.rmtree(d, ignore_errors=True)
t = time.perf_counter(); build(clean); tclean = time.perf_counter() - t; c = snap(clean)
rng = random.Random(3); log = []
for i in range(4):
    to = rng.uniform(0.25, 0.7) * tclean; st = build(dirty, to)
    try: s = snap(dirty)
    except Exception as e: s = {'error': repr(e)}
    log.append({'attempt': i, 'timeout_s': round(to, 2), 'state': st, 'objects_committed': s.get('obj'), 'shards_committed': len(s.get('manifest', []))})
build(dirty); d = snap(dirty)
S = store.Store(dirty, 'new10', 1)
res = {'N': N, 'clean_build_s': round(tclean, 2), 'attempts': log, 'final_equals_clean': {'objects': d['obj'] == c['obj'] == N, 'names': d['names'] == c['names'], 'edges': d['edges'] == c['edges'], 'manifest_digests': d['manifest'] == c['manifest']},
       'acyclic_violations': S.check_acyclic_certificate(), 'dangling': S.dangling()}
print(json.dumps(res, indent=1)); json.dump(res, open(HERE + '/../results/s1-resume.json', 'w'), indent=1)
