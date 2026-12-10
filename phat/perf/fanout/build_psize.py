#!/usr/bin/env python3
"""build_psize.py PSIZE ROOT WL N [build.py args] : the frozen build with a different partition size (same code path; only store.PSIZE changes)."""
import sys, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scale-100m', 'harness'); sys.path.insert(0, H)
import store; store.PSIZE = int(sys.argv[1]); sys.argv = [sys.argv[0]] + sys.argv[2:]
import build; build.main()
