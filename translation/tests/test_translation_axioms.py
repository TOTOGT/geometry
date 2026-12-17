"""The declaration-level axiom gate on the Lean files the translation ledger records: expected counts agree with the sources,
the gate accepts the stored author-side outputs, and it rejects the failure shapes. Runs no Lean."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, subprocess, sys, tempfile, unittest
REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GATE = os.path.join(REPO, "tools/axiom_gate.py")
WF = open(os.path.join(REPO, ".github/workflows/lean-translation-axioms.yml"), encoding="utf-8").read()
FILES = {"grodzins": "book7/Grodzins.lean", "heatloss": "book6/HeatLoss.lean", "heatlimit": "book6/HeatLimit.lean"}

def prints(f):
    code = re.sub(r"--[^\n]*", "", open(os.path.join(REPO, f), encoding="utf-8").read()); return re.findall(r"^#print axioms ([\w.]+)", code, re.M)

def gate(text, n):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "r.txt"); open(p, "w", encoding="utf-8").write(text)
        return subprocess.run([sys.executable, GATE, p, str(n)], capture_output=True, text=True).returncode

class Axioms(unittest.TestCase):
    def test_expected_counts_in_the_workflow_equal_the_print_lines_in_the_sources(self):
        got = {m.group(1): int(m.group(2)) for m in re.finditer(r"axiom_gate\.py /tmp/ax/(\w+)\.txt (\d+)", WF)}
        self.assertEqual(got, {k: len(prints(f)) for k, f in FILES.items()}); self.assertEqual(sorted(got.values()), [1, 3, 5])

    def _stored(self):
        g = open(os.path.join(REPO, "book7/lean-receipts/grodzins-2026-12-16/build.txt"), encoding="utf-8").read()
        rc = json.load(open(os.path.join(REPO, "book6/heat-receipt.json"), encoding="utf-8"))
        h = [x["output"] for x in rc if x["command"][0] == "lean" and x["command"][-1].startswith("Heat") and "axioms" in x["output"]]
        return g, h[0], h[1]

    def test_gate_accepts_the_stored_author_side_outputs(self):
        g, h1, h2 = self._stored()
        self.assertEqual((gate(g, 3), gate(h1, 5), gate(h2, 1)), (0, 0, 0))

    def test_gate_rejects_sorry_native_decide_a_declared_axiom_and_a_wrong_count(self):
        g, _, _ = self._stored()
        self.assertEqual(gate(g.replace("Quot.sound", "sorryAx"), 3), 1)
        self.assertEqual(gate(g.replace("Quot.sound", "Lean.ofReduceBool"), 3), 1)
        self.assertEqual(gate(g.replace("Quot.sound", "Grodzins.someAxiom"), 3), 1)
        self.assertEqual(gate(g, 4), 1)

    def test_every_declaration_the_inventory_and_heat_register_name_is_printed(self):
        inv = next(x for x in json.load(open(os.path.join(REPO, "book7/verify/data/inventory.json"), encoding="utf-8"))["records"] if x["id"] == "b7.ch-grodzins")
        # Grodzins.lean prints inside `namespace Grodzins`, so its print lines are unqualified
        self.assertEqual(sorted(t["name"].split(".")[-1] for t in inv["lean_receipt"]["theorems"]), sorted(prints(FILES["grodzins"])))
        heat = json.load(open(os.path.join(REPO, "book6/verify/data/heat-cutoff.json"), encoding="utf-8"))["lean"]["declarations"]
        self.assertEqual(sorted(d["name"] for d in heat), sorted(prints(FILES["heatloss"]) + prints(FILES["heatlimit"])))

if __name__ == "__main__": unittest.main()
