# phat/trunk-experiment

Stage 1 harness for the preregistration in ../trunk-prereg (read AMENDMENTS.md there first).
- trunk_bench.py: builds the indexes from the frozen generator, runs the arms, integrity, timing, cross-trunk statistics, invalidation checks; writes result.json.
- analyze.py: applies the preregistered criteria to result.json and writes analysis.md.
Run (about the same on any Linux machine with Python 3 and numpy; pyroaring optional):
  python3 phat/trunk-experiment/trunk_bench.py OUT --n 10000000
  python3 phat/trunk-experiment/analyze.py OUT/result.json
CI: .github/workflows/phat-trunk-stage1.yml (runs on a push of this branch that touches the workflow file, or by manual dispatch).
Nothing here modifies phat/scale-100m.
