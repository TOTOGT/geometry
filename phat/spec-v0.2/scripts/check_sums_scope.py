#!/usr/bin/env python3
"""Fail if a file in the declared SHA256SUMS scope is unlisted, a listed file is missing, or a hash differs. Run from the repository root.
Scope (see phat/REVIEW.md): phat/REVIEW.md, the five public pages; all of phat/site-src, phat/spec-v0.1 and phat/spec-v0.2;
the three PHAT workflows; TERMS.md; tools/terms.py. Not covered: other files directly under phat/ (frozen earlier materials) and SHA256SUMS itself."""
import hashlib, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.chdir(ROOT)
scope = ['phat/REVIEW.md', 'phat/demo.html', 'phat/index.html', 'phat/technical-review.html', 'phat/programme-overview.html', 'phat/research-record.html', '.github/workflows/phat-ci.yml',
         '.github/workflows/phat-ci-v02.yml', '.github/workflows/phat-mathlib.yml', 'TERMS.md', 'tools/terms.py']
for top in ('phat/spec-v0.1', 'phat/spec-v0.2', 'phat/site-src'):
    for d, ds, fs in os.walk(top):
        ds[:] = [x for x in ds if x not in ('__pycache__', '.lake', 'node_modules')]
        scope += [os.path.join(d, f) for f in fs if not f.endswith('.pyc')]
scope = sorted(set(scope)); bad = []
listed = {}
for line in open('SHA256SUMS', encoding='utf8'):
    h, _, p = line.rstrip('\n').partition('  ')
    if p: listed[os.path.normpath(p)] = h
for p in scope:
    if os.path.normpath(p) not in listed: bad.append(f'unlisted: {p}')
for p, h in listed.items():
    if not os.path.isfile(p): bad.append(f'listed but missing: {p}')
    elif hashlib.sha256(open(p, 'rb').read()).hexdigest() != h: bad.append(f'hash mismatch: {p}')
    elif p not in {os.path.normpath(s) for s in scope}: bad.append(f'listed but outside declared scope: {p}')
print(f'{len(scope)} files in scope, {len(listed)} listed')
for b in bad: print('FAIL:', b)
sys.exit(1 if bad else 0)
