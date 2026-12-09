# PHAT-001 / PHAT-002: reproduction against the v0.1 script (baseline tag phat-v0.1-baseline, commit 0b599022)

Method: a stand-in `lean` that prints canned output, run through the v0.1 `scripts/run_lean_checks.py`.

| defect | input | v0.1 result | hardened result |
|---|---|---|---|
| PHAT-001 | manifest `[]` | prints "0/0 Lean files matched expectation", exit 0 (silently passes) | exit 1: "manifest is empty", plus missing-file reasons |
| PHAT-002 | positive file whose only report is `depends on axioms: [Lean.ofReduceBool, propext]` | exit 0, `positive_ok: true` | exit 1: `disallowed axioms ['Lean.ofReduceBool']` |

Hardened-script regression tests: `tests/test_ci_gate.py` (22 tests). While writing them one more defect in my first hardened draft was caught: a missing positive file on disk skipped the failure record and passed. It is fixed and covered by `test_PHAT001_positive_file_missing_on_disk`.
