# Known gaps (hand-maintained; numbers live in LEDGER-STATE.md, which is generated)

1. `Heat.tex` is in no inspected repository. gil units cite its line numbers, which cannot be checked; only Heat-Recovery-v0.5.1.pdf exists. Need the tex, or page and theorem numbers.
2. pd and pg units are about dm3_toy_model_v3 (book6/lean/transport-resonance), not the Heat-Recovery text. Whether they belong to Book VI is the founder's decision.
3. No source-fidelity, SLU or independent review exists for any unit; the independent gates G1, G4, G5 are NOT_ESTABLISHED everywhere and accepted units = 0. `ledger/review-packet.json` lists the units ready for a separate reviewer.
4. The il variable mapping (A = alpha a_j, B = beta/eps^2, s = sigma_j) is a reconstruction; the chapter does not define A, B, s, d, eta.
5. `diagonal_minimax` takes dual feasibility and the primal witness as hypotheses (certificate form). Open: rigorous certificate for the worked example, infinite-mode extension (tail reductions assembled), identification with the chapter's observation map, hard-cutoff comparison.
6. Chapter prose corrections (GPT review items A1-A6, A10, A12, E) not yet applied; see REVIEW-GPT-1.md.
7. 49 gil units are Python-checked or stated; none has a Lean statement.
8. Receipts are tamper-evident, not unforgeable; a reviewer should re-run `sh translation/lean/run_lean.sh` and `python3 translation/lean/lean_receipt.py verify`.
9. The first receipt format (v1) and the first failed run are kept as history (`AlgebraicBound.receipt.v1.json`, `failed-receipt-1.txt`, `legacy-*.txt`).
10. All 65 Lean units now rest on fail-closed v2 receipts produced on the founder's machine (AlgebraicBound 13, PhaseDrift 32, PhaseGeneral 20 declarations). The legacy receipts remain as history. Receipts are compilation evidence only.
11. The live pages were checked structurally (balanced HTML, all links, anchors and the PDF resolve), by running every in-browser hash check under node (296 checks), and by driving the interactive components in jsdom with KaTeX 0.16.11. They have not been viewed in a real browser by the translator: layout, contrast and the narrow-screen card layout are unreviewed visually. KaTeX 0.16.11 and the Noto Serif / JetBrains Mono latin subsets are vendored under site/assets/vendor with their licences (MIT, OFL) and hashed in the manifest; no page loads an external resource. The latin font subsets lack mathematical symbols, which fall back to system fonts.
12. The page that says "Lean compiled" is quoting a stored receipt. It never runs Lean. The in-browser checks verify hashes of published evidence only.
13. The unit page for a chapter claim (gil) cannot show its source passage because Heat.tex is absent; it links the PDF and says so.

