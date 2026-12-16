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
