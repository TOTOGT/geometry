#!/bin/sh
# Reproduce the general-coupling checks.  Core Lean 4.32.0 only; python3 with sympy for contact_check.py.  Run from this directory.
command -v lean >/dev/null 2>&1 || PATH="$HOME/lean/lean-4.32.0-linux/bin:/home/claude/lean/lean-4.32.0-linux/bin:$PATH"
command -v lean >/dev/null 2>&1 || { echo "FAIL: lean not found"; exit 1; }
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
lean -o "$t/Coupled.olean" Coupled.lean > "$t/c.out" 2>&1 || { cat "$t/c.out"; echo "FAIL: Coupled.lean"; exit 1; }
if grep -qE 'error|sorryAx' "$t/c.out"; then cat "$t/c.out"; echo "FAIL: error or sorry"; exit 1; fi
n=$(grep -c "depends on axioms: \[propext, Classical.choice, Quot.sound\]" "$t/c.out")
[ "$n" -eq "$(grep -c '^#print axioms' Coupled.lean)" ] || { echo "FAIL: axiom report count"; exit 1; }
LEAN_PATH="$t" leanchecker Coupled || { echo "FAIL: leanchecker"; exit 1; }
k=$(lean CoupledControls.lean 2>&1 | grep -c ': error'); [ "$k" -eq 4 ] || { echo "FAIL: controls rejected $k of 4"; exit 1; }
echo "Coupled.lean: $n theorems, standard axioms only, leanchecker ok, controls 4 of 4 rejected"
python3 -I general_check.py > "$t/g.out" || { cat "$t/g.out"; echo "FAIL: general_check.py"; exit 1; }
echo "general_check.py: $(grep -c '^PASS' "$t/g.out") PASS, 0 FAIL"
python3 -I contact_check.py > "$t/k.out" || { cat "$t/k.out"; echo "FAIL: contact_check.py"; exit 1; }
grep -q 'CONTROL passed' "$t/k.out" && echo "contact_check.py: residual nonzero for the family; control accepted"
echo "ALL GREEN (PhaseGeneral.lean is a DRAFT and is not part of this run)"
