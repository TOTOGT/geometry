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
