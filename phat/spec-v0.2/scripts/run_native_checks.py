#!/usr/bin/env python3
"""Fail-closed checks for the Lean-native pilot (lean-native/). Compiles PhatCore, then runs the demo and each control.
Every control states its expected outcome and the message it must contain. Exit 0 only if all hold."""
import json, os, re, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); nd = os.path.join(here, 'lean-native')
lean = os.environ.get('PHAT_LEAN', 'lean'); env = dict(os.environ, LEAN_PATH=nd)
def run(args): return subprocess.run([lean] + args, capture_output=True, text=True, cwd=nd, env=env, timeout=300)
fails, rows = [], []
for core in ('PhatCore', 'PhatCoreScoped'):
    p = run([f'{core}.lean', '-o', f'{core}.olean'])
    if p.returncode != 0: fails.append(f'{core} did not compile: {(p.stdout + p.stderr)[-300:]}')
CASES = [  # file, expect rc==0?, regex that must match output, forbidden regex
    ('Demo.lean', True, r"'phat_dbl_def' does not depend on any axioms(?s:.*)'phat_pi_ge_three' does not depend", r'error'),
    ('Demo2.lean', True, r"'phat_sq_def' does not depend on any axioms", r'error'),
    ('Demo3.lean', False, r"unexpected token 'for'; expected phats", None),
    ('negatives/nn1_wrong_slu.lean', False, r'\[E_MATH_MISMATCH\]', None),
    ('negatives/nn2_ambiguous_pi.lean', False, r'Ambiguous term', None),
    ('negatives/nn3_collision.lean', False, r'`phat_a` has already been declared', None),
    ('negatives/nn4_unresolved.lean', False, r'Unknown identifier `triple`', None),
    ('negatives/nn5_altered_lean.lean', False, r'\[E_LEAN_MISMATCH\]', None),
    ('negatives/pn6_accepted.lean', True, r"'phat_ok_misleading_note' does not depend on any axioms", r'error'),
    ('pollution_unscoped.lean', False, r"unexpected token 'the'; expected identifier", None),
    ('pollution_scoped.lean', True, r'^$', r'error'),
]
for f, ok, must, forbid in CASES:
    p = run([f]); out = p.stdout + p.stderr
    good = (p.returncode == 0) == ok and re.search(must, out, re.M) is not None and not (forbid and re.search(forbid, out))
    rows.append({'file': f, 'rc': p.returncode, 'expected_rc_zero': ok, 'ok': bool(good)})
    if not good: fails.append(f'{f}: rc={p.returncode}, wanted rc==0:{ok}, pattern {must!r}\n{out[:400]}')
print(json.dumps({'lean': run(['--version']).stdout.strip(), 'cases': rows, 'failures': fails}, indent=1))
sys.exit(1 if fails else 0)
