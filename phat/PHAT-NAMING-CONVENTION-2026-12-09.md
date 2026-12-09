# PHAT naming convention (2026-12-09)

Status: naming decision by Pablo Nogueira Grossi (STATED), recorded by Claude. It changes terminology only; it does not modify the frozen manifesto v2. It supersedes the name assignments in section 1 of PHAT-SLU-DESIGN-NOTE-2026-12-07-v2.md and 2026-12-09-v3.md, where "CKFU" was used for the language itself. Purpose: one name per thing, so that distinct objects are not confused (one "stick" vs a "bat").

| thing | name |
|---|---|
| the language | **PHAT** |
| file extension of PHAT sources | **.ckfu** |
| the spoken / human-language dimension | **SLU** |
| the Lean-specific reconstruction and verification implementation | PHAT Lean (unchanged) |
| gchain and gseries (Principia Orthogona objects) | **OPEN: need different names so they do not collide with the above** |

Notes (ANNOTATION, Claude):
- "CKFU" now appears only as the extension. In the two design notes, read "CKFU" (as the language) as "PHAT"; the notes are kept unchanged, as is the convention for superseded versions.
- Previously PHAT also meant "the general architecture of cumulative knowledge" (manifesto v2, frozen). With PHAT now also the name of the language, the manifesto's usage is untouched, but prose should say "the PHAT language" or "the PHAT programme" when the distinction matters.
- Open item: the replacement names for gchain and gseries have not been chosen. Until they are, keep their current names confined to Principia Orthogona documents and do not use them in PHAT/SLU documents.
- Nothing here is implemented: no PHAT grammar, no .ckfu parser, no SLU tooling exists yet.
