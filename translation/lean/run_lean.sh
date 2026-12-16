#!/bin/sh
# Run on the machine that has Lean (desktop geometry repo): compiles AlgebraicBound.lean and writes the receipt the ledger reads.
# Usage (from the geometry repo root, inside its Lake/Mathlib environment):  sh translation/lean/run_lean.sh
set -e
F=translation/lean/AlgebraicBound.lean; R=translation/lean/AlgebraicBound.receipt.txt
H=$(shasum -a 256 $F | cut -d' ' -f1)
{ echo "# sha256 $H"; echo "# $(lake env lean --version)"; lake env lean $F; echo "# exit 0"; } > $R 2>&1 || { echo "compile FAILED; see $R"; exit 1; }
echo "receipt written: $R"
