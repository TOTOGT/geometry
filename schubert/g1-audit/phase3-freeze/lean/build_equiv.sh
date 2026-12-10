#!/bin/bash
# Disposable compile of the v9 dependency chain + LGEquivG1 (copy of frozen sources; originals untouched).
export LEAN_PATH="/tmp/sch3/mathlib-env/.lake/packages/Cli/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/batteries/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/Qq/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/aesop/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/proofwidgets/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/importGraph/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/LeanSearchClient/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/plausible/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/packages/mathlib/.lake/build/lib/lean:/tmp/sch3/mathlib-env/.lake/build/lib/lean:/root/.elan/toolchains/leanprover--lean4---v4.32.0/lib/lean:/tmp/sch3/oleans"
LEAN=/root/.elan/toolchains/leanprover--lean4---v4.32.0/bin/lean
mkdir -p /tmp/sch3/oleans /tmp/sch3/transcripts
cd /tmp/sch3/work/src
BUILD="IdealRows LGPathBijection LGTypeC LGRows LGAdmissible LGLowerSets LGLSEquiv LGConditional LGDemazure LGDescent LGPoly LGPolyBridge LGBraidField LGBraid LGBraidC LGCoxeter LGZeroHecke LGCharacter LGCanonical LGTele LGWeight LGEndpoint LGWeightId LGFidelity LGSigned LGDefect LGCosets LGStringDefect LGWalk LGShapes LGWalkDichotomy LGUnitWalk LGUnitString LGChain LGChainLong LGChainLong2 LGChainWeight LGChainFamily LGChainFamily2 LGChainFamily3 LGChainSet LGChainShort LGChainLong3 LGBridge1 LGBridge2 LGBridge3 LGBridge4 LGBridge5 LGBridge6 LGBridge7 LGBridge8 LGFinal LGNonVacuity LGEquivG1"
for m in $BUILD; do s=$(date +%s); nice -n 19 $LEAN -o /tmp/sch3/oleans/$m.olean $m.lean > /tmp/sch3/transcripts/$m.txt 2>&1; echo "$m rc=$? $(($(date +%s)-s))s"; done
nice -n 19 $LEAN LGEquivTargets.lean > /tmp/sch3/transcripts/LGEquivTargets.txt 2>&1; echo "LGEquivTargets rc=$?"
echo BUILD_DONE
