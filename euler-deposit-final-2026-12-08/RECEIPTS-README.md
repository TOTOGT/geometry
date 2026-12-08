# R10 receipt archives: what they are and what they establish

Two ORIGINAL GitHub Actions artifacts from workflow run 47867017691 (repository TOTOGT/DM3-lab, branch f8-unconditional-euler-ci, commit 46c6cae37e560ddeb5f666eb1a7a27baafd91767, 7 Dec 2026). Neither file was modified; both were re-hashed on 8 Dec 2026 and match the values recorded on 7 Dec.

| File | Bytes | SHA-256 |
|---|---|---|
| f8u-final-evidence.zip (artifact 16084811112) | 16,195 | 1d6efeffea3b1d8e4b836e1e4224eb3c7fc562d6074d4bfcd0603033205c5996 |
| f8u-final-receipt.zip (artifact 16085436514) | 3,120,030 | 0a5f850bab47aa517ec4e2d4a44b085d11dad9fb8e7f629192e14b33405aa816 |

(Deposit names drop the artifact suffix; contents are byte-identical to the originals. CHECKED: sha256 of both.)

## f8u-final-evidence.zip (9 files)
The sources and compiler output of the certified entry point: F8Final.lean, F8Final.olean, F8Final.out, F8Verify.lean, SinglePrime.lean, the gate script f8u_verify_gate.py, lake-manifest.json, PINS.txt, SHA256SUMS. The internal SHA256SUMS verifies on all 8 listed files (CHECKED).
Establishes: the exact Lean text of the theorem and its adapter, and the compiler's printed statement and axiom report: `F8Final.euler_1747_unconditional`, `F8Final.singlePrime_adapter` and `RPCert.singlePrimeRP_certified` each depend only on [propext, Classical.choice, Quot.sound].
Does not establish: that the .olean was produced from those sources by anyone other than the CI job; anything about the imported libraries.

## f8u-final-receipt.zip (49 files)
The CI job's own record: the same evidence (f8-evidence/), F8Verify.out (statement matches the book's predicate; controls A and B rejected with type mismatches; control C `NegC.t` depends on the extra axiom `cheat`, i.e. is classified non-standard), F8Verify.gate.txt (GATE PASS), classification.txt (chain_ok=true, rp_status=PASS), the pins (Lean v4.35.0, Mathlib 56a00585…, RamanujanPetersson dd91d581…, Stacks c496df0d…), the L9 checkpoint metadata (artifact 15916696948, compat key a2d4cdfb9e6b, digest match), and the runner logs under rep/ (about 60 MB of tar metadata).
Establishes: that the CI job reported a kernel-checked theorem with standard axioms, a passing gate and a passing chain, as recorded by the job itself.
Does not establish: an independent replay. These are artifacts of the same CI run, not a second, separate source-level check. Outstanding: independent source-level replay, an external audit of the Ramanujan–Petersson development the proof imports, and specialist mathematical review. The theorem is one statement by the F8 route; it is not a Lean proof of RPEigenAll in general and does not certify this book.

## Redistribution
Contents are the author's own Lean sources, scripts and CI output, plus metadata that names third-party dependencies by repository and commit (lake-manifest.json, pins). No third-party source files are included. No file carries its own licence header. Deposited under the deposit's licence, CC BY-NC-ND 4.0, as part of the record (author to confirm; see RIGHTS-AUDIT.md). The run-6 and run-9 receipts are not deposited.
