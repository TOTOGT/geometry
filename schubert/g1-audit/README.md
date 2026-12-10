# Schubert G1 literature audit (report only)

Draft audit of the G1 hypothesis (`GeomIdW`) in TOTOGT/schubert-verification @ 74c942e and the sealed evidence in thinkthoughts/rlt @ ef4a99aa. Neither frozen repository was modified. At the time this report was written, nothing here had been sent to collaborators. That is no longer the case: see `DISCLOSURE-LOG.md` in this directory for dated entries (links to this audit and the Phase III summary were sent to Dan Hawkley and Robin Langer by LinkedIn message on 2026-12-09, US Eastern assumed).

- SCHUBERT-LITERATURE-DEPENDENCY-AUDIT.md : Phase I inventory
- SCHUBERT-PHASE-II-CORRESPONDENCE.md : exact G1 statement, correspondence matrix, bridge spec, closure pathways, interface proposal, note for Robin and Dan
- dependency-register.json, correspondence-matrix.json : machine-readable
- g1_numeric.py + results : independent numeric test (does not use the Lean corpus), 36 cases agree

Status: G1 unresolved; no unconditional claim for Theorem 1.1(a).

## Phase III freeze

`phase3-freeze/` is the frozen Phase III package for independent replay (README, BASELINES, reports, registers, the compiled equivalence `LGEquivG1.lean`, compiler transcripts, axiom and closure reports, numeric scripts and the 68-case table, `SHA256SUMS`, `reproduce/replay.sh`). Start with `phase3-freeze/README.md`. Acceptance status is unchanged: G1 unresolved, no unconditional claim.
