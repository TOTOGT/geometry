#!/usr/bin/env python3
"""Stage S0: unchanged PHAT v0.2 against synthetic squares at N objects. Each phase runs in its own process
(fresh interpreter, peak RSS read from the kernel) so one phase's memory cannot hide behind another's.
Nothing in phat/spec-v0.2 is modified; the decoder is imported from it."""
import json, os, resource, subprocess, sys, time, hashlib
V02 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'spec-v0.2')
LIMIT = int(float(os.environ.get('PHAT_AS_LIMIT_GB', '6.5')) * 2**30)
PHASE = r'''
import sys, os, time, json, resource, hashlib
sys.dont_write_bytecode = True
resource.setrlimit(resource.RLIMIT_AS, (%d, %d))
sys.path.insert(0, %r)
from phat import ckfu, bench4
phase, n, work = sys.argv[1], int(sys.argv[2]), sys.argv[3]
t0 = time.perf_counter(); out = {'phase': phase, 'n': n}
def done():
    out['wall_s'] = round(time.perf_counter() - t0, 3); out['peak_rss_mb'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    print(json.dumps(out))
try:
    if phase == 'generate':
        s = bench4.synth_text(n); open(work + '/family.ckfu', 'w').write(s); out['bytes'] = len(s.encode())
    elif phase == 'parse_only':
        s = open(work + '/family.ckfu').read(); d = ckfu.FP(s).decls(); out['declarations'] = len(d)
    elif phase == 'load_family':      # decode the family form into the in-memory corpus
        c = ckfu.Corpus(); s = open(work + '/family.ckfu').read()
        tt = time.perf_counter(); c.load_text(s, 'f'); out['objects'] = len(c.objects)
        out['symbols'] = len(c.reg.symbols)
        t1 = time.perf_counter(); e = ckfu.expand(c); out['expand_s'] = round(time.perf_counter() - t1, 3)
        open(work + '/explicit.ckfu', 'w').write(e); out['explicit_bytes'] = len(e.encode()); out['explicit_sha256'] = hashlib.sha256(e.encode()).hexdigest()
    elif phase == 'encode':           # explicit -> load -> encode (automatic PHAT, D)
        c = ckfu.Corpus(); s = open(work + '/explicit.ckfu').read()
        t1 = time.perf_counter(); c.load_text(s, 'e'); out['load_explicit_s'] = round(time.perf_counter() - t1, 3)
        t1 = time.perf_counter(); d = ckfu.encode(c); out['encode_s'] = round(time.perf_counter() - t1, 3)
        open(work + '/auto.ckfu', 'w').write(d); out['auto_bytes'] = len(d.encode()); out['auto_sha256'] = hashlib.sha256(d.encode()).hexdigest()
    elif phase == 'reconstruct':      # decode the automatic encoding, expand, compare with the explicit text byte for byte
        c = ckfu.Corpus(); s = open(work + '/auto.ckfu').read()
        t1 = time.perf_counter(); c.load_text(s, 'a'); out['decode_auto_s'] = round(time.perf_counter() - t1, 3)
        e = ckfu.expand(c); out['reconstruct_sha256'] = hashlib.sha256(e.encode()).hexdigest()
        out['objects'] = len(c.objects)
    done()
except MemoryError:
    out['error'] = 'MemoryError under RLIMIT_AS'; done()
'''
def run(phase, n, work):
    code = PHASE % (LIMIT, LIMIT, os.path.abspath(V02))
    p = subprocess.run([sys.executable, '-c', code, phase, str(n), work], capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.strip():
        return {'phase': phase, 'n': n, 'error': 'process failed', 'returncode': p.returncode, 'stderr_tail': p.stderr[-300:]}
    return json.loads(p.stdout.strip().splitlines()[-1])
def main():
    sizes = [int(x) for x in sys.argv[1].split(',')]; out = sys.argv[2]
    res = {'description': 'v0.2 unchanged; separate process per phase; RLIMIT_AS %.1f GB' % (LIMIT / 2**30), 'rows': []}
    for n in sizes:
        work = f'/tmp/phat_scale_work_{n}'; os.makedirs(work, exist_ok=True); row = {'n': n, 'phases': []}
        for ph in ('generate', 'parse_only', 'load_family', 'encode', 'reconstruct'):
            r = run(ph, n, work); row['phases'].append(r); print(r, flush=True)
            if 'error' in r: break
        ph = {p['phase']: p for p in row['phases']}
        if 'reconstruct_sha256' in ph.get('reconstruct', {}) and 'explicit_sha256' in ph.get('load_family', {}):
            row['reconstruction_byte_identical'] = ph['reconstruct']['reconstruct_sha256'] == ph['load_family']['explicit_sha256']
        res['rows'].append(row); json.dump(res, open(out, 'w'), indent=1)
        subprocess.run(['rm', '-rf', work])
if __name__ == '__main__': main()
