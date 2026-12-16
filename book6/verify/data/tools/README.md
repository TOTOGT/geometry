# Translation ledger: PHAT, Lean, SLU (Book VI first)

Persistent, resumable record of how each statement of the opus is represented in three layers. The original text is authoritative. This directory adds tools and a ledger; it replaces no existing format (it reads the existing `.records.json` files, the `phasegeneral-PHAT-SLU.json` line store, Lean files and axiom receipts, all pinned in `sources.json` by commit and sha256).

Resume: `python3 tl.py fetch --repo <geometry repo>` (pins still match?), then `validate`, `report`, `obligations`. State and open work are in `LEDGER-STATE.md`.

| command | what it does |
|---|---|
| `fetch` | check every pinned input still hashes to its recorded sha256 |
| `build` | (re)build `ledger/ledger.json`; keeps human-set correspondence statuses and closed obligations |
| `validate` | rules R1-R11: unique ids, acyclic resolved dependencies, no EQUIVALENCE_PROVED without a Lean equivalence proof, no KERNEL_CHECKED without an axiom receipt or with `sorryAx`, run status copied from the run, unresolved source needs an open obligation, record line equals declaration line, line-store hashes match |
| `deps` | dependency map: nodes, edges, dangling, cycles |
| `sync --ref key=commit` | re-hash inputs at other commits; mark changed units and their dependents stale |
| `obligations` | open obligations by code |
| `rerun-gil` | re-execute the chapter script from the pinned commit and compare per-line status with the stored run log |

Correspondence statuses: UNREVIEWED, SYNTACTIC_MATCH (the PHAT record's statement text occurs in the Lean declaration; the only status `build` assigns), CANDIDATE, EQUIVALENCE_PROVED (requires a `lean-equivalence-proof` evidence entry with declaration and receipt), DISPUTED, UNRESOLVED. Kernel-checked, byte-identical reconstruction and a matching hash never raise this status: they show validity or fidelity of a representation, not that a formal statement means what the source says.

Not done by these tools, by design: judging that an SLU gloss, a Lean statement and the source passage say the same thing; deriving a Lean statement from prose. Those are recorded as obligations (FIDELITY_UNREVIEWED, LEAN_ABSENT, SOURCE_UNRESOLVED).

Lean is not installed where these tools were run. Lean status is taken from the stored axiom receipts (`#print axioms` output at the pinned commit), not from a fresh compile here; replay instructions are in `book6/lean/transport-resonance/general-coupling/phasegeneral-README.md`.

`ledger/findings.json` carries the PHAT 100M findings (negative and inconclusive results included) with their pinned source; it is immutable by convention. Nothing here asserts compression, scalability or a computational advantage.

## Lean receipts (fail-closed)
`lean/lean_receipt.py compile FILE --root <lake project>` is the only way a Lean result enters the ledger. It deletes any previous success receipt, runs `lake env lean`, and writes `FILE.receipt.json` only when: the executable ran with exit status 0; no error lines; no sorry warning; the source has no sorry/admit/axiom/native_decide; every theorem/lemma has a `#print axioms` report; all axioms are in the allowed set (propext, Classical.choice, Quot.sound). Otherwise it writes `FILE.failed.json` and exits nonzero. The receipt binds the file sha256, Lean version, Mathlib revision (from lake-manifest.json), exact command, exit status, full output, per-declaration axioms and a body hash. `tests/test_receipts.py` (15 tests) covers missing executable, invalid import, invalid proof, error text with exit 0, sorry (source and warning), custom axiom, sorryAx, unauthorised axiom, missing declaration report, missing manifest, stale-receipt removal and tampering.
Limit: hashes make a receipt tamper-evident, not unforgeable; a reviewer should re-run the command (`REPRODUCE.md`) rather than trust the file. Text receipts from the first script (`legacy-*.txt`, `failed-receipt-1.txt`) are kept as history and are ignored by the tools.

Receipt schema `lean-receipt/2` additionally binds: the transitive closure of local imports (module, path, sha256), the project configuration hashes (lakefile.*, lake-manifest.json, lean-toolchain) and the project root. The declaration inventory must be exact: every namespace-qualified theorem/lemma has exactly one `#print axioms` report, with no duplicate, missing or unexpected report; interrupted (signal) or timed-out compiles never produce a success receipt. `tests/test_receipts_real.py` replays real Lean output captured on 2026-12-15 (the successful run, the missing-module run, the noncomputable-definition run), and `tests/test_ingest.py` runs receipt -> ledger -> independent checker end to end with a stand-in compiler. A receipt is compilation evidence only; it says nothing about whether the statement means what the book says (gates G1, G4, G5).

## Live verification pages (site/)
`site/gen_site.py` renders the ledger, the independent checker's gates (recomputed at generation time), the stored receipts, the pinned sources and `ledger/reviews.json` into static HTML: an index of all units, one page per unit (source passage, SLU, PHAT record, Lean declaration and definitions, receipt, dependencies, nine separate statuses, five gates, obligations, review dossier, in-browser hash checks), an obligations page and a reproduce page, plus every evidence file under `data/` with a hash manifest. Book-specific text is in `site/book6.site.json`; the components (`site/assets/`) and the generator take any ledger. `check_site.py`, `js_check.js`, `dom_check.js` and `tests/test_site.py` test the output.

## Directives

Permanent Opus directives are kept verbatim in `directives/` (see `directives/README.md`). The mathematical foundations and exposition directive (Harris references H55A, H55B, H137, H282, HAG) applies to every volume; its reference register is `references/register.json`, which starts with every reference pending.
