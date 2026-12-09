#!/usr/bin/env python3
"""Stand-in for `lean` used ONLY to regression-test the CI gate logic. It proves nothing about Lean."""
import json, os, re, sys
if '--version' in sys.argv: print('Lean (version %s, fake test double)' % os.environ.get('FAKE_LEAN_VERSION', '4.32.0')); sys.exit(0)
path = sys.argv[-1]; b = os.path.basename(path); src = open(path, encoding='utf8').read().splitlines()
mode = json.loads(os.environ.get('FAKE_MODES', '{}')).get(b, 'default')
REASON = {'neg_altered_statement.lean': "tactic 'decide' proved that the proposition is false", 'neg_altered_statement_iff.lean': 'type mismatch Iff.rfl',
          'neg_wrong_decoding.lean': 'type mismatch Iff.rfl', 'neg_incompatible_declaration.lean': "'PhatDemo.piApprox' has already been declared"}
if b.startswith('neg_'):
    ml = [i + 1 for i, l in enumerate(src) if l.strip() == '-- PHAT-NEGATIVE-BEGIN']
    if mode == 'neg_passes': sys.exit(0)
    line = 3 if mode == 'neg_early_error' else (ml[0] + 1 if ml else 1)
    why = 'unknown identifier foo' if mode in ('neg_wrong_reason', 'neg_reason_in_warning') else REASON[b]
    print(f"{b}:{line}:0: error: {why}")
    if mode == 'neg_reason_in_warning': print(f"{b}:1:0: warning: {REASON[b]}")
    sys.exit(1)
names = [m.group(1) for l in src for m in [re.match(r'theorem (phat\w*)', l)] if m]
out = []
for n in names:
    if mode.startswith('drop_report:') and n == mode.split(':', 1)[1]: continue
    if mode.startswith('axioms:'): out.append(f"'{n}' depends on axioms: [{mode.split(':', 1)[1]}]")
    elif n.endswith('dbl_def'): out.append(f"'{n}' does not depend on any axioms")
    else: out.append(f"'{n}' depends on axioms: [propext, Classical.choice, Quot.sound]")
    if mode == 'dup_report': out.append(out[-1])
if mode == 'pos_sorry': out.append("warning: declaration uses 'sorry'")
if mode == 'pos_error': print(f"{b}:9:0: error: boom"); sys.exit(1)
print("\n".join(out)); sys.exit(0)
