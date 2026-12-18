set -eu
export LEAN_PATH="$PWD:${LEAN_PATH:-}"
lean --version
for m in Grodzins HeatLoss HeatLimit Candidate Profile Trace; do
 lean -o "$m.olean" "$m.lean"
done
lean Dump.lean
python3 check.py
lean Control.lean
python3 controls.py
for m in Grodzins HeatLoss HeatLimit Candidate Profile; do
 leanchecker "$m"
 echo "$m checker passed"
done
