# Harris recovery package: integration status (candidate, not live)

Received 2026-12-16 from GPT as `Book-VI-Harris-Recovery.zip`. Stored here byte for byte, except `book6/Heat-Recovery-v0.5.1.pdf`, which is omitted because it is identical to `book6/Heat-Recovery-v0.5.1.pdf` already in the repository (compared with cmp). `SHA256SUMS` therefore lists one file that is not present here; every other listed file matched at receipt.

## What was checked by Claude
- SHA256SUMS: every file in the zip matched at receipt.
- `HeatLimit.lean` in the zip is identical to the separately attached `HeatLimit.lean`.
- Read by hand: `HeatLoss.infiniteRecovery` applies `HeatLoss.coordinate` to each coordinate, sums the finite prefixes with `Finset.sum_add_distrib`, and passes to the series with `summable_of_sum_range_le` and `tsum_le_of_sum_range_le`. No `sorry` in `HeatLoss.lean` or `HeatLimit.lean`. The hypothesis `1 <= A i + B * (s i)^2` is the one `coordinate` needs.

## What was NOT checked
- Lean was not run by Claude. The receipt (`heat-receipt.json`) is a GPT-side run on x86 Linux, Lean 4.32.0, with the axioms `propext`, `Classical.choice`, `Quot.sound`. It is an author-run receipt, not an independent replay. Replay under the pinned Mac Lean and Mathlib is pending.
- The 45 script checks, the certificate numbers (0.035458599835 at 8 modes, 0.034353467053 at 9, 0.034333482662 at 10 to 12) and the 475 reconstructed lines were not rerun.
- H55B Lemma 5.4 was not read by Claude. The package calls it an analogy only; it is recorded that way in `translation/references/register.json` and is not a dependency.

## Why the chapter on main was not replaced
The package chapter (`book6/ch-geometry-of-information-loss.html`, 78,980 bytes) replaces the live one (23,025 bytes) and changes its SHA-256 from `90d1db31...` to `847d3606...`. The translation ledger pins the live chapter (`gil.html`) and its records file (`gil.records`) by hash, and 114 units cite passages of the live chapter. Replacing it in place would stale those bindings and drop the verification block on the live page. The package README asks for the ledger to be updated separately after source review, so the candidate is kept here and main is unchanged.

## To promote
1. Review the candidate chapter and keep the verification block and navigation of the live page.
2. Replay the six Lean declarations under the pinned toolchain.
3. Archive the live chapter version, then re-pin `gil.html` and `gil.records` and rebind the affected units.
4. The 19 supplementary records stay separate from the 49 original script records and are not a theorem count.
