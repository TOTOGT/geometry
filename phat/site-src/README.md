# Website sources

Generator for the public PHAT pages at https://totogt.github.io/geometry/phat/.

- `build_all.py` writes `../index.html`, `../technical-review.html` and `../demo.html`; `--check` fails if the committed pages are not an exact rebuild.
- Numbers, tables and charts come from `../spec-v0.2/results/benchmark-v02.json`. Nothing is typed in by hand except prose.
- `demo-data.json` holds output recorded from the PHAT interpreter and from Lean 4.32.0 that the demonstration page displays. The page labels it as recorded, not computed.
- `../programme-overview.html` and `../research-record.html` are maintained by hand and are not generated.
- `../spec-v0.2/scripts/check_consistency.py` (run by `reproduce.sh`, no arguments, no environment variable) checks the quoted figures against the measured data.

Python 3 standard library only. To update after new benchmark data: replace `benchmark-v02.json`, run `python3 phat/site-src/build_all.py`, then regenerate `SHA256SUMS` and run `check_consistency.py`.
