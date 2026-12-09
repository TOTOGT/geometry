#!/usr/bin/env python3
"""Regenerate the PHAT overview, technical review and demonstration pages.

Inputs: ../spec-v0.2/results/benchmark-v02.json (all numbers and charts) and demo-data.json (recorded
interpreter and Lean output shown on the demonstration page). Output: ../index.html,
../technical-review.html, ../demo.html.
programme-overview.html and research-record.html are maintained by hand and are not generated.

  python3 phat/site-src/build_all.py           write the pages
  python3 phat/site-src/build_all.py --check   exit 1 if the committed pages differ from a rebuild
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_index, build_tech, build_demo
def fix(s): return s.replace('</a><a href="#', '</a> <a href="#')
PAGES = (('index.html', build_index), ('technical-review.html', build_tech), ('demo.html', build_demo))
bad = 0
for name, mod in PAGES:
    path = os.path.join(os.path.dirname(HERE), name); new = fix(mod.build())
    if '--check' in sys.argv:
        same = os.path.exists(path) and open(path, encoding='utf8').read() == new
        print(('same   ' if same else 'DIFFERS'), name); bad += (not same)
    else:
        open(path, 'w', encoding='utf8').write(new); print('wrote', path)
sys.exit(1 if bad else 0)
