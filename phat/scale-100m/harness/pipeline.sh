#!/bin/sh
# pipeline.sh SCALE N WORKLOADS...  : build -> verify -> closure bench (+ L side) -> adversarial, raw JSON to results/
cd "$(dirname "$0")/.."; SC=$1; N=$2; shift 2
for W in "$@"; do
  R=/tmp/ps/${SC}_$W; echo "== $SC $W $N $(date +%T)"
  python3 harness/build.py $R $W $N --tower --procs 2 | tail -1
  python3 harness/verify.py $R $W $N --tower --out results/$SC-verify-$W.json > /tmp/verify_${SC}_$W.log 2>&1
  python3 harness/closure_bench.py $R $W $N --tower --lean --pool 800 --out results/$SC-closure-$W.json > /tmp/closure_${SC}_$W.log 2>&1
  cp $R/build.json results/$SC-build-$W.json
  df -h /tmp | tail -1
done
