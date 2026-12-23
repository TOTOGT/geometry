#!/usr/bin/env bash
# Run a selected Collatz reX proof and its named kernel axiom gate.
# Compatible with Bash 3.2. Fail on missing files, missing named declarations,
# compilation failure or an unexpected axiom. No claim is made for other targets.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-baseline}" in
  baseline)
    source_file=Orthogenesis/Collatz/ShortcutSelection.lean
    expected=33
    names=()
    ;;
  c1)
    source_file=Orthogenesis/Collatz/CutRankExact.lean
    expected=2
    names=(ShortcutSelection.cut_rank_exact ShortcutSelection.cut_rank_bound_sharp)
    ;;
  c2)
    source_file=Orthogenesis/Collatz/SharpenedCoupling.lean
    expected=2
    names=(ShortcutSelection.coupling_disagreement_eq ShortcutSelection.block_tv_sharp)
    ;;
  *) echo "Usage: bash tools/verify-collatz-rex.sh [baseline|c1|c2]" >&2; exit 2 ;;
esac
if [ ! -f "$source_file" ]; then
  echo "PENDING: $source_file does not yet exist; no verification performed." >&2
  exit 2
fi
command -v lake >/dev/null || { echo "Lean/Lake not available; no verification performed." >&2; exit 2; }
report_dir="${COLLATZ_REX_REPORT_DIR:-tools/verify-audit/$(date +%F)/collatz-rex}"
mkdir -p "$report_dir"
report_file="$report_dir/$(basename "$source_file" .lean).axioms.txt"
# A copied report is not a current replay. Always overwrite the output for a run.
printf '%s\n' "Source: $source_file" "Commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)" "Toolchain: $(cat lean-toolchain)" > "$report_file.meta"
lake env lean --version >> "$report_file.meta"
python3 - "$source_file" >> "$report_file.meta" <<'PY'
import hashlib, pathlib, sys
for name in [sys.argv[1], "lean-toolchain", "lakefile.lean", "lake-manifest.json", "Orthogenesis/Collatz/ShortcutSelection.lean"]:
    p = pathlib.Path(name)
    if p.is_file():
        print(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + name)
PY
if [ "$expected" -eq 33 ]; then
  if ! lake env lean "$source_file" > "$report_file" 2>&1; then
    cat "$report_file"; exit 1
  fi
else
  lake build Orthogenesis.Collatz.ShortcutSelection
  probe_dir="$(mktemp -d)"
  trap 'rm -rf "$probe_dir"' EXIT
  cp "$source_file" "$probe_dir/probe.lean"
  for name in "${names[@]}"; do printf '\n#print axioms %s\n' "$name" >> "$probe_dir/probe.lean"; done
  if ! lake env lean "$probe_dir/probe.lean" > "$report_file" 2>&1; then
    cat "$report_file"; exit 1
  fi
fi
cat "$report_file"
python3 tools/axiom_gate.py "$report_file" "$expected"
echo "Verified axiom reports only for $source_file at this run; read statements independently."
