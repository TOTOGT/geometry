#!/bin/sh
# Reproduce: Lean 4.32.0, no Mathlib.  Run from this directory.  Prints ALL GREEN only if every step passes.
command -v lean >/dev/null 2>&1 || PATH="$HOME/lean/lean-4.32.0-linux/bin:/home/claude/lean/lean-4.32.0-linux/bin:$PATH"
command -v lean >/dev/null 2>&1 || { echo "FAIL: lean not found"; exit 1; }
lean PhaseDrift.lean > axioms.log 2>&1 || { echo "FAIL: lean returned nonzero"; exit 1; }
if grep -q 'error' axioms.log; then echo "FAIL: compile errors"; exit 1; fi
if grep -q 'sorryAx' axioms.log; then echo "FAIL: sorry present"; exit 1; fi
n=$(grep -c "depends on axioms: \[propext, Classical.choice, Quot.sound\]" axioms.log)
m=$(grep -c "does not depend on any axioms" axioms.log)
echo "theorems with standard axioms only: $n (axiom-free: $m); #print lines: $(grep -c '^#print axioms' PhaseDrift.lean)"
[ $((n+m)) -eq "$(grep -c '^#print axioms' PhaseDrift.lean)" ] || { echo "FAIL: axiom report count mismatch"; exit 1; }
lean -o PhaseDrift.olean PhaseDrift.lean || { echo "FAIL: olean"; exit 1; }
LEAN_PATH=. leanchecker PhaseDrift || { echo "FAIL: leanchecker"; exit 1; }
k=$(LEAN_PATH=. lean Controls.lean 2>&1 | grep -c ': error:')
[ "$k" -eq 5 ] || { echo "FAIL: controls rejected $k of 5"; exit 1; }
echo "controls: 5 of 5 false claims rejected"
python3 -I coupling_check.py || { echo "FAIL: numerics"; exit 1; }
echo "ALL GREEN (kernel-checked algebra; analytic gaps listed in FIDELITY.md)"
