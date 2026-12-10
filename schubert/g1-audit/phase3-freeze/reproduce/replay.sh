#!/bin/bash
# Replay of the Schubert Phase III audit artifacts. Needs network (GitHub, the Mathlib cache), Lean via elan, python3 with numpy, ~20 GB disk, ~2 h CPU.
# Usage: bash replay.sh /path/to/work   (run from the root of the unpacked freeze directory)
set -euo pipefail
FREEZE=$(cd "$(dirname "$0")/.." && pwd); W=${1:?work dir}; mkdir -p "$W"; cd "$W"
echo "== 1. integrity of this freeze"; (cd "$FREEZE" && sha256sum -c SHA256SUMS --quiet) && echo FREEZE_OK
echo "== 2. baseline 2 (v9) at the frozen commit"
[ -d sv ] || git clone https://github.com/TOTOGT/schubert-verification sv
git -C sv checkout -q 74c942e63247e06987d792012dfb4d828196ead9
(cd sv && sha256sum -c SHA256SUMS --quiet) && echo BASELINE2_OK
echo "== 3. disposable Mathlib environment (pinned by the baseline's ci/ files)"
mkdir -p env && cp sv/ci/lakefile.lean sv/ci/lake-manifest.json sv/ci/lean-toolchain env/
export PATH=$HOME/.elan/bin:$PATH MATHLIB_CACHE_DIR=$W/cache
(cd env && lake exe cache get)
LP=$(cd env && lake env printenv LEAN_PATH); LEAN=$(cd env && lake env which lean)
echo "== 4. copy sources (originals untouched), add the new file, compile in the frozen build order"
rm -rf src oleans && mkdir -p src oleans transcripts
cp sv/lean/*.lean src/ && cp sv/third-party-unchanged/IdealRows.lean src/IdealRows.lean
cp "$FREEZE"/lean/LGEquivG1.lean "$FREEZE"/lean/LGEquivTargets.lean "$FREEZE"/lean/LGEquivAxioms.lean src/
export LEAN_PATH="$LP:$W/oleans"; cd src
BUILD="IdealRows LGPathBijection LGTypeC LGRows LGAdmissible LGLowerSets LGLSEquiv LGConditional LGDemazure LGDescent LGPoly LGPolyBridge LGBraidField LGBraid LGBraidC LGCoxeter LGZeroHecke LGCharacter LGCanonical LGTele LGWeight LGEndpoint LGWeightId LGFidelity LGSigned LGDefect LGCosets LGStringDefect LGWalk LGShapes LGWalkDichotomy LGUnitWalk LGUnitString LGChain LGChainLong LGChainLong2 LGChainWeight LGChainFamily LGChainFamily2 LGChainFamily3 LGChainSet LGChainShort LGChainLong3 LGBridge1 LGBridge2 LGBridge3 LGBridge4 LGBridge5 LGBridge6 LGBridge7 LGBridge8 LGFinal LGNonVacuity LGEquivG1"
for m in $BUILD; do $LEAN -o $W/oleans/$m.olean $m.lean > $W/transcripts/$m.txt 2>&1 && echo "$m rc=0" || { echo "$m FAILED"; exit 1; }; done
$LEAN LGEquivTargets.lean > $W/transcripts/LGEquivTargets.txt 2>&1
$LEAN LGEquivAxioms.lean  > $W/transcripts/LGEquivAxioms.txt 2>&1
echo "== 5. compare with the recorded results"
diff <(cat "$FREEZE"/lean/transcripts/LGEquivAxioms.txt) $W/transcripts/LGEquivAxioms.txt && echo AXIOM_REPORT_IDENTICAL
diff <(grep -E "^(===|TRANSITIVE)" "$FREEZE"/lean/transcripts/LGEquivTargets.txt) <(grep -E "^(===|TRANSITIVE)" $W/transcripts/LGEquivTargets.txt) && echo CLOSURE_REPORT_IDENTICAL
echo "== 6. numeric audit (about 5 minutes); regenerates the case table"
rm -rf $W/numeric && mkdir $W/numeric && cp "$FREEZE"/numeric/g1_numeric_v2.py "$FREEZE"/numeric/sweep.sh "$FREEZE"/numeric/aggregate.py $W/numeric/
(cd $W/numeric && sh ./sweep.sh > sweep.log 2>&1 && python3 -I aggregate.py && diff case-table.regenerated.md "$FREEZE"/numeric/case-table.md && echo CASE_TABLE_IDENTICAL_STRUCTURE)
echo "NOTE: the numeric sweep draws random points: individual sampled ranks may differ by seed handling only if the code were changed; ranks recorded are expected to be equal to aug(D_w e^{j omega}) in every case."
