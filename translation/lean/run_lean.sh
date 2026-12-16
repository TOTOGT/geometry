#!/bin/sh
# Run from the geometry repo root: sh translation/lean/run_lean.sh [file.lean]   (default AlgebraicBound.lean)
F=${1:-translation/lean/AlgebraicBound.lean}
exec python3 translation/lean/lean_receipt.py compile "$F" --root .
