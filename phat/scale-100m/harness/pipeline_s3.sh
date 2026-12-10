#!/bin/sh
# S3: 100,000,000 objects. new10 first (symbols ~ N/10), then reuse (256 symbols). Gate checked by the caller before launch.
cd "$(dirname "$0")/.."
R=/tmp/ps/s3_new10; echo "== s3 new10 $(date +%T)"
python3 harness/build.py $R new10 100000000 --tower --procs 2 | tail -1
cp $R/build.json results/s3-build-new10.json; df -h /tmp | tail -1
python3 harness/verify.py $R new10 100000000 --tower --out results/s3-verify-new10.json > /tmp/verify_s3_new10.log 2>&1
python3 harness/closure_bench.py $R new10 100000000 --tower --lean --pool 1500 --out results/s3-closure-new10.json > /tmp/closure_s3_new10.log 2>&1
df -h /tmp | tail -1
R=/tmp/ps/s3_reuse; echo "== s3 reuse $(date +%T)"
python3 harness/build.py $R reuse 100000000 --tower --procs 2 | tail -1
cp $R/build.json results/s3-build-reuse.json
python3 harness/verify.py $R reuse 100000000 --tower --out results/s3-verify-reuse.json > /tmp/verify_s3_reuse.log 2>&1
python3 harness/closure_bench.py $R reuse 100000000 --tower --pool 1500 --out results/s3-closure-reuse.json > /tmp/closure_s3_reuse.log 2>&1
echo "== s3 done $(date +%T)"
