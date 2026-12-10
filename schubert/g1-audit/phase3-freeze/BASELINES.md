# The two original frozen baselines (recorded separately from the audit artifacts)

Neither supersedes the other. Both were used strictly read-only in this audit; no file of either was changed, and no commit or push was made to either.

| | Baseline 1 | Baseline 2 |
|---|---|---|
| Repository | https://github.com/thinkthoughts/rlt | https://github.com/TOTOGT/schubert-verification |
| Commit | `ef4a99aa58a9c7a94dca1befa6a72db6a81031de` | `74c942e63247e06987d792012dfb4d828196ead9` |
| Tag | none recorded here | `preliminary-review-v9` (per the project freeze register) |
| Author of commit | Dan Hawkley, 7 Dec 2026 ("Publish LG-007G sealed verification evidence") | Pablo, 9 Dec 2026 ("Professional README; correct module counts (53+6); evidence step only on success; regenerate manifest") |
| Role | Dan's publication and sealed research evidence (`research/lg-001`, namespace `RltLg`; evidence `research/lg-001/evidence/007g`) | Independent Lean formalization v9 (namespace `DM3LG`; carries the G1 hypothesis `GeomIdW` explicitly) |
| Toolchain recorded | Lean 4.34.1, Mathlib d13f23b (evidence 007g `fresh/lean-version.txt`, `mathlib-lock.json`) | Lean 4.32.0, Mathlib v4.32.0 (`lean-toolchain`, `ci/lake-manifest.json`, rev `81a5d257c8e410db227a6665ed08f64fea08e997`) |
| Own status statement | build and axiom audit PASS; acceptance PENDING (`fresh/status.txt`) | CI reproduction recorded in `FREEZE-STATUS.md` (GitHub Actions run 48228936859 on an earlier commit 6fdbb68: 53 modules + 6 audit modules, 818 declarations, 0 non-standard axioms) |
| Integrity file | `research/lg-001/evidence/007g/SHA256SUMS` | `SHA256SUMS`, `TRANSCRIPTS.sha256` |

Check that a clone matches the baseline before any replay:

```
git clone https://github.com/TOTOGT/schubert-verification && cd schubert-verification && git checkout 74c942e63247e06987d792012dfb4d828196ead9 && sha256sum -c SHA256SUMS --quiet && echo BASELINE2_OK
git clone https://github.com/thinkthoughts/rlt && cd rlt && git checkout ef4a99aa58a9c7a94dca1befa6a72db6a81031de && (cd research/lg-001/evidence/007g && sha256sum -c SHA256SUMS --quiet) && echo BASELINE1_OK
```

(The checks above were run by the author on the clones used for this audit for baseline 2 and gave rc=0; the evidence-007g SHA256SUMS command is included for replay and its result is not claimed here.)
