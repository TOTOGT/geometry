#!/usr/bin/env bash
# Reproduce the PHAT x Mathlib pilot. Needs elan, network, ~8 GB disk. Does not install anything outside this directory.
set -euo pipefail
cd "$(dirname "$0")"
PYTHONPATH=.. python3 -m phat lean ../examples/mathlib/pilot.ckfu --prelude ../lean/PreludeMathlib.lean --out ../out-mathlib
cp ../out-mathlib/positive.lean PhatPilot.lean
lake exe cache get                      # official Mathlib cache; pinned by lake-manifest.json
lake env lean PhatPilot.lean | tee pilot.out   # every PHAT object, with #print axioms
if grep -q 'sorryAx\|ofReduceBool' pilot.out; then echo 'FORBIDDEN AXIOM'; exit 1; fi
grep -c "depends on axioms\|does not depend" pilot.out
lake env lean Bridge.lean               # PhatDemo.fib/fact are provably equal to Nat.fib / Nat.factorial
if lake env lean Neg.lean; then echo 'NEGATIVE CONTROL DID NOT FAIL: Nat.fib 12 = 145 was accepted'; exit 1; fi   # must FAIL
echo 'pilot: all expectations met'
