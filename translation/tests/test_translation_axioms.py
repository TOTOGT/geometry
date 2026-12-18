"""The declaration-level axiom gate on the Lean files the translation ledger records: expected counts agree with the sources,
the gate accepts the stored author-side outputs, and it rejects the failure shapes. Runs no Lean."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, subprocess, sys, tempfile, unittest
REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GATE = os.path.join(REPO, "tools/axiom_gate.py")
WF = open(os.path.join(REPO, ".github/workflows/lean-translation-axioms.yml"), encoding="utf-8").read()
FILES = {"grodzins": "book7/Grodzins.lean", "heatloss": "book6/HeatLoss.lean", "heatlimit": "book6/HeatLimit.lean",
         "candidate": "book8/lean-candidates/tribonacci-2026-12-16/Candidate.lean", "profile": "book8/lean-candidates/profile-audit-2026-12-16/Profile.lean"}

def prints(f):
    code = re.sub(r"--[^\n]*", "", open(os.path.join(REPO, f), encoding="utf-8").read()); return re.findall(r"^#print axioms ([\w.]+)", code, re.M)

def gate(text, n):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "r.txt"); open(p, "w", encoding="utf-8").write(text)
        return subprocess.run([sys.executable, GATE, p, str(n)], capture_output=True, text=True).returncode

class Axioms(unittest.TestCase):
    def test_expected_counts_in_the_workflow_equal_the_print_lines_in_the_sources(self):
        got = {m.group(1): int(m.group(2)) for m in re.finditer(r"axiom_gate\.py /tmp/ax/(\w+)\.txt (\d+)", WF)}
        self.assertEqual(got, {k: len(prints(f)) for k, f in FILES.items()}); self.assertEqual(sorted(got.values()), [1, 3, 5, 6, 7])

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

class Receipts(unittest.TestCase):
    CI = os.path.join(REPO, "book6/lean-receipts/ci-axioms-run-49962562659")
    TRI = os.path.join(REPO, "book8/lean-candidates/tribonacci-2026-12-16")

    def test_repository_ci_outputs_pass_the_gate_and_match_the_committed_sources(self):
        rd = lambda n: open(os.path.join(self.CI, n), encoding="utf-8").read()
        self.assertEqual((gate(rd("grodzins.txt"), 3), gate(rd("heatloss.txt"), 5), gate(rd("heatlimit.txt"), 1)), (0, 0, 0))
        import hashlib
        man = rd("MANIFEST.txt"); self.assertIn("commit: fdb425a4a25f35247e2f5637b029215f60a4c863", man)
        for h, f in re.findall(r"^([0-9a-f]{64})  (\S+)$", man, re.M):
            self.assertEqual(hashlib.sha256(open(os.path.join(REPO, f), "rb").read()).hexdigest(), h, f)

    def test_the_ci_artifact_zip_is_byte_identical_to_the_recorded_hash(self):
        import hashlib, json
        z = hashlib.sha256(open(os.path.join(self.CI, "translation-lean-axioms.zip"), "rb").read()).hexdigest()
        self.assertEqual(z, "cafc440d217c70989bfa28ebc2f5457e7aec40f54b1dc9f729a445f3e9b2efba")

    def test_tribonacci_candidate_supplied_files_verify_and_logs_are_clean(self):
        import hashlib
        for line in open(os.path.join(self.TRI, "SHA256SUMS"), encoding="utf-8"):
            h, f = line.split(); self.assertEqual(hashlib.sha256(open(os.path.join(self.TRI, f), "rb").read()).hexdigest(), h, f)
        rd = lambda n: open(os.path.join(self.TRI, n), encoding="utf-8").read().strip()
        self.assertEqual((rd("build.exit"), rd("checker.exit")), ("0", "0"))
        self.assertEqual(gate(open(os.path.join(self.TRI, "build.log"), encoding="utf-8").read(), 6), 0)

    def test_candidate_prints_the_six_declarations_and_the_original_is_not_the_candidate(self):
        names = prints_in(os.path.join(self.TRI, "Candidate.lean"))
        self.assertEqual(sorted(names), sorted(["NuclearPhysicsB." + n for n in ["η_gt_one", "η_characteristic", "weight_strictAnti"]] + ["weight_le_one", "no_natural_amplification", "signed_gain"]))
        self.assertNotEqual(open(os.path.join(self.TRI, "Candidate.lean"), "rb").read(), open(os.path.join(self.TRI, "TribonacciMeasure.lean"), "rb").read())

def prints_in(path):
    code = re.sub(r"--[^\n]*", "", open(path, encoding="utf-8").read()); return re.findall(r"^#print axioms ([\w.\u03b7\u2080-\u209f]+)", code, re.M)

class ProfileAudit(unittest.TestCase):
    PA = os.path.join(REPO, "book8/lean-candidates/profile-audit-2026-12-16")

    def test_supplied_files_verify_exits_are_zero_and_logs_pass_the_gate(self):
        import hashlib
        for line in open(os.path.join(self.PA, "SHA256SUMS"), encoding="utf-8"):
            h, f = line.split(); self.assertEqual(hashlib.sha256(open(os.path.join(self.PA, f), "rb").read()).hexdigest(), h, f)
        for e in ("profile-check.exit", "candidate-check.exit"): self.assertEqual(open(os.path.join(self.PA, e)).read().split()[0], "0")
        self.assertEqual(gate(open(os.path.join(self.PA, "profile.log"), encoding="utf-8").read(), 7), 0)
        self.assertEqual(gate(open(os.path.join(self.PA, "candidate.log"), encoding="utf-8").read(), 6), 0)

    def test_profile_prints_seven_declarations_and_imports_the_unchanged_candidate(self):
        import hashlib
        code = open(os.path.join(self.PA, "Profile.lean"), encoding="utf-8").read()
        self.assertEqual(sorted(re.findall(r"^#print axioms ([\w.]+)", code, re.M)), sorted(["index_neg", "gain_exact", "L6", "L7", "ratio_eq", "ratio_lt_one", "ratio_increasing"]))
        self.assertNotIn("sorry", re.sub(r"--[^\n]*", "", code))
        tri = os.path.join(REPO, "book8/lean-candidates/tribonacci-2026-12-16/Candidate.lean")
        self.assertEqual(hashlib.sha256(open(os.path.join(self.PA, "Candidate.lean"), "rb").read()).hexdigest(), hashlib.sha256(open(tri, "rb").read()).hexdigest())

    def test_the_readout_calibration_constant_and_the_analytic_value(self):
        from math import sqrt, isclose
        x = 1 / 3; raw = x ** 1.5
        self.assertTrue(isclose(raw, 1 / (3 * sqrt(3)))); self.assertTrue(isclose(2.62 / raw, 13.6139, rel_tol=1e-5))
        # equal enclosed mass, spherical symmetry (editor check, not a Lean result): constant 1.75
        self.assertTrue(isclose((1 / 2) / (1 / 3.5), 1.75)); self.assertLess(1.75 * raw, 1)

if __name__ == "__main__": unittest.main()
