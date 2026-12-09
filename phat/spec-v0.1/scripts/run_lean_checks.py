#!/usr/bin/env python3
"""CI helper: run `lean` on every generated file, compare with the expected outcome, write results/lean-ci.json."""
import json, subprocess, sys, re, os
out = sys.argv[1] if len(sys.argv) > 1 else 'out'
man = json.load(open(os.path.join(out, 'manifest.json'))); res = []; ok = True
for m in man:
    p = subprocess.run(['lean', os.path.join(out, m['file'])], capture_output=True, text=True, timeout=900)
    got = 'pass' if p.returncode == 0 else 'fail'
    axioms = sorted(set(re.findall(r"depends on axioms: \[([^\]]*)\]", p.stdout)))
    row = {'file': m['file'], 'expect': m['expect'], 'got': got, 'rc': p.returncode, 'axiom_sets': axioms, 'sorry': any('sorryAx' in a for a in axioms)}
    row['match'] = (got == m['expect']) and not row['sorry']; ok &= row['match']; res.append(row)
    print(f"{m['file']}: expect {m['expect']} got {got} rc={p.returncode}")
    if p.returncode != 0 and m['expect'] == 'pass': print(p.stdout[-3000:], p.stderr[-1000:])
pos = [r for r in res if r['file'] == 'positive.lean']
summary = f"{sum(r['match'] for r in res)}/{len(res)} Lean files matched expectation"
json.dump({'positive_ok': bool(pos and pos[0]['match']) and ok, 'all_expectations_met': ok, 'summary': summary, 'files': res}, open('results/lean-ci.json', 'w'), indent=1)
print(summary); sys.exit(0 if ok else 1)
