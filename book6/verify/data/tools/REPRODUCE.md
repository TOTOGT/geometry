# Reproduce (from a clone containing branch `book6-translation-ledger`, baseline `04a5759c`)

```
git checkout book6-translation-ledger
cd translation
python3 tl.py fetch --repo ..                                   # every pinned input still hashes as pinned
python3 tl.py build --repo .. && python3 tl.py validate --repo ..   # ledger rebuild + rules R1-R11
python3 tl.py deps                                              # dependency map
python3 check/independent_check.py --repo .. --out ledger/gates.json   # independent checker, five gates per unit
GEOMETRY_REPO=.. python3 -m unittest discover -s tests          # 11 unit + 16 adversarial + 15 receipt tests
python3 tl.py rerun-gil --repo ..                               # re-executes the chapter script (Python 3)
python3 check/make_review_packet.py                             # packets for the separate reviewer
python3 check/identity_check.py                                 # symbolic + exact-rational check of the identity
# Lean (needs the geometry repo's Lake project, Lean 4.32.0, Mathlib pin):
sh translation/lean/run_lean.sh                                 # fail-closed: writes AlgebraicBound.receipt.json or AlgebraicBound.failed.json
python3 translation/tl.py build --repo . && python3 translation/tl.py validate --repo .   # ingests the receipt
```
The pinned inputs live on other branches (book6-phase-drift-lean, book6-phasegeneral-green, book6-transport-resonance, phat-scale-100m); the repository needs those commits. Lean is not required for these commands. To re-check the Lean layer, replay `book6/lean/transport-resonance/general-coupling/phasegeneral-README.md` (Lean 4.32.0, Mathlib 81a5d257c8e4) and `book6/lean/phase-drift/verify.sh`.

## Live pages (generated from the ledger)
```
git worktree add ../geometry-verify book6-translation-ledger && cd ../geometry-verify
python3 translation/site/gen_site.py --repo . --out book6/verify --tree .   # regenerates pages and the link blocks in book6/index.html and the chapter
git status --short book6                                                    # empty if the committed pages match the ledger and evidence
python3 translation/site/check_site.py book6/verify                         # HTML structure, every link and anchor, manifest hashes
node translation/site/js_check.js book6/verify                              # runs every in-browser hash check under node
python3 -m http.server 8000                                                 # open http://localhost:8000/book6/verify/
```
Interactive behaviour (filters, expand, review-entry form, tamper detection, KaTeX) is tested with jsdom: `NODE_PATH=<dir with jsdom and katex@0.16.11> node translation/site/dom_check.js book6/verify`.
