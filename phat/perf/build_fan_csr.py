import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candidates as C, store
root, psize, nparts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
store.PSIZE = psize
t = time.time(); tot = 0
for p in range(nparts): tot += C.build_csr(root, p, psize)
t1 = time.time() - t
t = time.time(); n = C.build_global(root, nparts, psize); t2 = time.time() - t
assert n == tot
print(f"{root} psize={psize} parts={nparts} edges={tot} per_partition_csr_s={t1:.1f} global_s={t2:.1f}", flush=True)
