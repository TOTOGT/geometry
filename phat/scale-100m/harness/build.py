#!/usr/bin/env python3
"""build.py ROOT WORKLOAD N [--tower] [--procs P] [--seed S] [--nonames]: ingest N objects into ROOT/p<i>.db (1M objects each), resumable by shard.
Records wall time, per-partition peak RSS, disk. Raw JSON appended to ROOT/build.json (failed attempts included)."""
import sys, os, json, time, shutil, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store
from multiprocessing import Pool
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('wl'); ap.add_argument('n', type=int)
    ap.add_argument('--tower', action='store_true'); ap.add_argument('--procs', type=int, default=2); ap.add_argument('--seed', type=int, default=1); ap.add_argument('--nonames', action='store_true')
    a = ap.parse_args(); os.makedirs(a.root, exist_ok=True); P = store.PSIZE
    jobs = [(os.path.join(a.root, f"p{i}.db"), a.wl, a.seed, i * P, min(a.n, (i + 1) * P), not a.nonames, 'b', a.tower) for i in range((a.n + P - 1) // P)]
    free0 = shutil.disk_usage(a.root).free; t0 = time.perf_counter(); rec = {'workload': a.wl, 'tower': a.tower, 'seed': a.seed, 'n': a.n, 'procs': a.procs, 'start': time.strftime('%F %T'), 'loadavg_at_start': os.getloadavg(), 'note': 'other jobs of this series may share the 2 cores; see loadavg', 'partitions': []}
    try:
        with Pool(a.procs) as pool:
            for r in pool.imap_unordered(store.build_partition, jobs):
                rec['partitions'].append(r); print(json.dumps(r), flush=True)
        rec['status'] = 'ok'
    except BaseException as e:
        rec['status'] = 'failed: %r' % (e,)
    rec['wall_s'] = round(time.perf_counter() - t0, 1); rec['disk_used_bytes'] = sum(os.path.getsize(os.path.join(a.root, f)) for f in os.listdir(a.root) if f.endswith('.db'))
    rec['disk_free_before'] = free0; rec['disk_free_after'] = shutil.disk_usage(a.root).free
    rec['peak_rss_mb_max_worker'] = max((p['peak_rss_mb'] for p in rec['partitions']), default=None)
    log = os.path.join(a.root, 'build.json'); L = json.load(open(log)) if os.path.exists(log) else []; L.append(rec); json.dump(L, open(log, 'w'), indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k != 'partitions'}))
if __name__ == '__main__': main()
