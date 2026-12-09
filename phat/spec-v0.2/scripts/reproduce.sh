#!/usr/bin/env bash
# One command from a clean checkout of phat/spec-v0.2: tests, Lean gate, native pilot, consistency, optional benchmark.
# Needs: Python 3.10+ (standard library only) and Lean 4 at the version in lean/lean-toolchain on PATH (elan or a toolchain bin dir).
# Usage: scripts/reproduce.sh [--bench] [--mathlib]
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== versions"; python3 --version; lean --version; cat lean/lean-toolchain
echo "== Python tests (normal, -O)"; python3 -B -m unittest discover -s tests 2>&1 | tail -3; python3 -B -O -m unittest discover -s tests 2>&1 | tail -3
echo "== Lean gate: generate and check the v0.2 corpora (A+B+S)"
python3 -B -m phat lean examples/arith.ckfu examples/corpus_b.ckfu examples/structures/sequences.ckfu --prelude lean/PreludeV2.lean --out out-v02
python3 -B scripts/run_lean_checks.py out-v02 --inventory ci/lean-inventory-v02.json --results results-run
echo "== Lean-native pilot"; python3 -B scripts/run_native_checks.py >/dev/null && echo "native pilot: all controls behaved as expected"
echo "== published numbers vs measured data (v0.1 and v0.2 series)"; python3 -B scripts/check_consistency.py
echo "== website pages are a rebuild of their sources"; python3 -B ../site-src/build_all.py --check
if [[ "${1:-}" == "--bench" || "${2:-}" == "--bench" ]]; then echo "== four-architecture benchmark (about 25 min)"; python3 -B -m phat.bench4 --out results-run/benchmark-v02.json; fi
if [[ "${1:-}" == "--mathlib" || "${2:-}" == "--mathlib" ]]; then echo "== Mathlib pilot (needs elan, network, ~8 GB)"; bash mathlib-pilot/run.sh; fi
echo "== sha256 of every generated Lean file"; (cd out-v02 && sha256sum *.lean manifest.json)
echo "reproduce: done"
