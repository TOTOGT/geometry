# Baselines and commands

Existing code (branch phat-reverify, pinned c8b3e1b6 in the cloud copy; to be confirmed as pushed or merged before use): phat/perf/candidates.py (StoreC2m, build_global / StoreC2g), build_fan_csr.py, fanout/fanout_bench.py, fanout/fanout_idx_bench.py, fanout/build_psize.py, locality/placement.py, locality/real_bench.py. Frozen harness: phat/scale-100m/harness (store.py, verify_resumable.py). These are not on main at 612003a except phat/scale-100m.

Reproduction commands are those documented in each RESULT file; none is new. New code for arms F, MEMO and BMP does not exist yet. Environment record to attach to every run: nproc, free -m, df, kernel, python and sqlite versions, concurrent load, eviction method, run order seed.

Comparability: P-ctl, C2m, C2g and F are retrieval-comparable on identical stores. LEAN is comparable for storage bytes and reconstruction; a Lean retrieval operation comparable to dependency closure is not defined, so no retrieval claim against Lean is made.
