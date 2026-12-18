"""Heat chapter register: hard-cutoff bound versus minimax radius, and the six Lean declarations as recorded in the stored receipt."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(ROOT)
DATA = os.path.join(REPO, "book6/verify/data/heat-cutoff.json")
# E_m for m = 0..12 to 7 digits. m = 6..12 are the values a second reader recomputed independently; m = 0..5 were recomputed here.
EXPECTED = ["0.3183099", "0.1591549", "0.1061033", "0.0795775", "0.0636620", "0.0530518", "0.0454742", "0.0398087", "0.0357985", "0.0434959", "0.1954905", "1.5364045", "14.8694122"]

class Heat(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.d = json.load(open(DATA, encoding="utf-8"))

    def test_hard_cutoff_table(self):
        for r, e in zip(self.d["hard_cutoff"], EXPECTED): self.assertAlmostEqual(r["E_m_value"], float(e), places=7, msg=r["m"])
        self.assertEqual(len(self.d["hard_cutoff"]), 13)

    def test_eight_mode_cutoff_is_the_best_and_is_not_the_minimax_optimum(self):
        self.assertEqual(self.d["best_hard_cutoff"]["m"], 8); self.assertAlmostEqual(float(self.d["best_hard_cutoff"]["E_m"]), 0.0357985, places=7)
        self.assertAlmostEqual(float(self.d["excess_percent"]), 4.267, places=2)
        # the two ratios answer different questions and must not be merged
        self.assertAlmostEqual(float(self.d["ratio_best_cutoff_to_saturated_minimax"]), 1.04267, places=4)
        self.assertAlmostEqual(float(self.d["ratio_8_mode_minimax_to_saturated_minimax"]), 1.03277, places=4)
        self.assertNotAlmostEqual(float(self.d["ratio_best_cutoff_to_saturated_minimax"]), float(self.d["ratio_8_mode_minimax_to_saturated_minimax"]), places=3)

    def test_committed_data_is_what_the_script_recomputes(self):
        with tempfile.TemporaryDirectory() as t:
            out = os.path.join(t, "h.json"); subprocess.run([sys.executable, os.path.join(ROOT, "book6/heat_cutoff.py"), "--repo", REPO, "--out", out], check=True, capture_output=True)
            self.assertEqual(json.load(open(out, encoding="utf-8")), self.d)

    def test_six_declarations_exist_use_standard_axioms_and_are_not_called_independently_replayed(self):
        ds = self.d["lean"]["declarations"]; self.assertEqual(len(ds), 6)
        self.assertEqual({x["name"] for x in ds}, {"HeatLoss." + n for n in ("completion", "coordinate", "pair", "obstruction", "aggregate", "infiniteRecovery")})
        for x in ds:
            src = open(os.path.join(REPO, x["file"]), encoding="utf-8").read().split("\n")
            self.assertRegex(src[x["line"] - 1], r"theorem %s\b" % x["name"].split(".")[1]); self.assertEqual(set(x["axioms"]), {"propext", "Classical.choice", "Quot.sound"})
            self.assertIn("REPLAY_PENDING", x["status"])
        for f in ("HeatLoss.lean", "HeatLimit.lean"): self.assertNotRegex(re.sub(r"--[^\n]*", "", open(os.path.join(REPO, "book6", f), encoding="utf-8").read()), r"\bsorry\b|\badmit\b")
        self.assertEqual(self.d["lean"]["leanchecker_exit_codes"], [0, 0])

    def test_page_states_the_distinction_and_the_pending_replay(self):
        t = open(os.path.join(REPO, "book6/verify/heat-register.html"), encoding="utf-8").read()
        for s in ("Two quantities", "Independent review: 0", "independent replay pending", "A stored receipt is not a live Lean run"): self.assertIn(s, t)
        self.assertNotRegex(t, r"(?i)independently (verified|replayed|reviewed)(?! ?replay)")

if __name__ == "__main__": unittest.main()
