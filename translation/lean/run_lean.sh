#!/bin/sh
# Compile AlgebraicBound.lean inside the geometry repo's Lake environment and write a receipt the ledger can read.
# Run from the geometry repo root:  sh translation/lean/run_lean.sh
F=translation/lean/AlgebraicBound.lean; R=translation/lean/AlgebraicBound.receipt.txt; X=translation/lean/AlgebraicBound.failed.txt
H=$(shasum -a 256 $F | cut -d' ' -f1); V=$(lake env lean --version)
rm -f $R $X
if lake env lean $F > /tmp/ab.out 2>&1; then
  { echo "# sha256 $H"; echo "# $V"; cat /tmp/ab.out; echo "# exit 0"; } > $R
  echo "OK: receipt written to $R"; cat /tmp/ab.out
else
  { echo "# sha256 $H"; echo "# $V"; cat /tmp/ab.out; echo "# exit 1"; } > $X
  echo "COMPILE FAILED (output saved to $X):"; cat /tmp/ab.out; exit 1
fi
