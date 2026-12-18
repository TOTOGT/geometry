"""Declaration-level dependency trace: the stored run is intact, the tracer's own checker and four controls pass on it, mutations are
rejected, the registered roots equal the declarations the axiom gate counts, and the browsable records are what the generator rebuilds.
Runs no Lean; the Lean run itself is the other agent's stored output, not a replay."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, unittest
REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EV = os.path.join(REPO, "book6/lean-receipts/dependency-trace-2026-12-18"); TL = os.path.join(REPO, "tools/dep_trace")
FILES = ["book7/Grodzins.lean", "book6/HeatLoss.lean", "book6/HeatLimit.lean", "book8/lean-candidates/tribonacci-2026-12-16/Candidate.lean", "book8/lean-candidates/profile-audit-2026-12-16/Profile.lean"]

def load(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C = load(os.path.join(TL, "check.py"), "dep_trace_check")
def sha(p):
    with open(p, "rb") as fh: return hashlib.sha256(fh.read()).hexdigest()
def prints(f):
    code = re.sub(r"--[^\n]*", "", open(os.path.join(REPO, f), encoding="utf-8").read()); return re.findall(r"^#print axioms ([\w.\u0370-\u03ff]+)", code, re.M)
ROOTS = open(os.path.join(EV, "roots.txt"), encoding="utf-8").read().splitlines()
def graph_lines(): return open(os.path.join(EV, "graph.jsonl"), encoding="utf-8").read().splitlines()
def run_check(lines, roots=None):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "g.jsonl"); open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n"); return C.check(p, roots or ROOTS)

class StoredRun(unittest.TestCase):
    def test_every_stored_file_matches_its_checksum(self):
        n = 0
        for line in open(os.path.join(EV, "SHA256SUMS"), encoding="utf-8").read().splitlines():
            h, f = line.split(None, 1); self.assertEqual(sha(os.path.join(EV, f.strip())), h, f); n += 1
        self.assertEqual(n, 18)

    def test_tool_copies_are_byte_identical_to_the_stored_ones(self):
        for f in ("Trace.lean", "Dump.lean", "Control.lean", "check.py", "controls.py", "roots.txt", "replay.sh"): self.assertEqual(sha(os.path.join(TL, f)), sha(os.path.join(EV, f)), f)

    def test_lean_sources_equal_the_branch_copies(self):
        for f in FILES: self.assertEqual(sha(os.path.join(REPO, f)), sha(os.path.join(EV, os.path.basename(f))), f)

    def test_receipt_states_what_was_and_was_not_done(self):
        r = json.load(open(os.path.join(REPO, "book6/lean-receipts/dependency-trace-2026-12-18.json"), encoding="utf-8"))
        self.assertEqual(r["independent_review"], 0); self.assertIs(r["rechecked_in_this_repository"]["lean_run_here"], False)
        self.assertEqual(r["zip_sha256_supplied"], "3f39ddd853b9d1e8dd288de1aa35929337f2002197a4f7ff4607edb89a5210a7")
        self.assertIn("not CI", r["evidence_status"]); self.assertEqual(r["reported_by_the_run"]["leanchecker_passes"], "5/5")

class Graph(unittest.TestCase):
    def test_checker_passes_and_equals_the_stored_summary(self):
        self.assertEqual(json.loads(json.dumps(run_check(graph_lines()))), json.load(open(os.path.join(EV, "summary.json"), encoding="utf-8")))

    def test_roots_are_the_22_declarations_the_axiom_gate_counts(self):
        want = sorted(n.split(".")[-1] for f in FILES for n in prints(f)); self.assertEqual(len(want), 22)
        self.assertEqual(sorted(r.split(".")[-1] for r in ROOTS), want)

    def test_every_root_reaches_only_standard_axioms(self):
        for n, r in run_check(graph_lines()).items(): self.assertLessEqual(set(r["axioms"]), {"propext", "Classical.choice", "Quot.sound"}, n)

    def test_the_four_stored_controls_pass(self):
        with tempfile.TemporaryDirectory() as t:
            for f in ("check.py", "controls.py", "clean.jsonl", "dirty.jsonl"): shutil.copy(os.path.join(TL, f) if f.endswith(".py") else os.path.join(EV, f), t)
            p = subprocess.run([sys.executable, "controls.py"], cwd=t, capture_output=True, text=True); self.assertEqual(p.returncode, 0, p.stderr); self.assertIn("4 controls passed", p.stdout)

    def test_mutations_are_rejected(self):
        L = graph_lines(); ax = ["propext", "Classical.choice", "Quot.sound"]
        # a root reaches an axiom that is not allowed: add the node and the edge, and record it in the root's axiom list
        bad = []
        for l in L:
            k, (n, d) = json.loads(l)
            if k == "root" and n == "Profile.L7": d = d + ["sorryAx"]
            if k == "theorem" and n == "Profile.L7": d = [d[0], d[1] + ["sorryAx"]]
            bad.append(json.dumps([k, [n, d]], ensure_ascii=False))
        bad.append(json.dumps(["axiom", ["sorryAx", [[], []]]]))
        with self.assertRaises(ValueError) as e: run_check(bad)
        self.assertIn("unexpected axiom", str(e.exception))
        with self.assertRaises(ValueError): run_check(L, ROOTS[:-1])                 # a registered root missing from the expected list
        with self.assertRaises(ValueError): run_check(L, ROOTS + [ROOTS[0]])         # duplicate expected name
        with self.assertRaises(ValueError): run_check(L + [L[-1]])                   # duplicate node
        with self.assertRaises(ValueError): run_check([l for l in L if not l.startswith('["root",["Profile.L6"')])  # missing root record
        # an unused unauthorized axiom elsewhere in the graph is an orphan, and the checker refuses orphans
        with self.assertRaises(ValueError): run_check(L + [json.dumps(["axiom", ["orphanAx", [[], []]]])])

class Records(unittest.TestCase):
    def test_data_equals_what_the_generator_rebuilds(self):
        with tempfile.TemporaryDirectory() as t:
            out = os.path.join(t, "d.json"); subprocess.run([sys.executable, os.path.join(REPO, "translation/book6/dependency_trace.py"), "--repo", REPO, "--out", out], check=True, capture_output=True)
            self.assertEqual(json.load(open(out, encoding="utf-8")), json.load(open(os.path.join(REPO, "book6/verify/data/dependency-trace.json"), encoding="utf-8")))

    def test_counts_and_known_reachability(self):
        d = json.load(open(os.path.join(REPO, "book6/verify/data/dependency-trace.json"), encoding="utf-8")); by = {x["name"]: x for x in d["declarations"]}
        self.assertEqual((d["roots"], d["distinct_constants"], d["independent_review"]), (22, 16615, 0))
        self.assertEqual({k: by[k]["constants"] for k in ("Grodzins.collision", "Grodzins.noDecoder", "HeatLoss.infiniteRecovery", "Profile.L7", "Profile.ratio_lt_one")},
                         {"Grodzins.collision": 291, "Grodzins.noDecoder": 296, "HeatLoss.infiniteRecovery": 13665, "Profile.L7": 16075, "Profile.ratio_lt_one": 16015})
        self.assertIn("NuclearPhysicsB.η_gt_one", by["Profile.L7"]["reaches_roots"]); self.assertIn("Profile.L7", by["NuclearPhysicsB.η_gt_one"]["reached_by_roots"])
        self.assertEqual(by["HeatLoss.infiniteRecovery"]["file"], "book6/HeatLimit.lean")

    def test_page_and_its_link_keep_the_status_honest(self):
        t = open(os.path.join(REPO, "book6/verify/dependencies.html"), encoding="utf-8").read()
        for s in ("Independent review: 0", "STORED_OUTPUT", "not a live Lean run", "classifies nothing in the 107-claim register", "How to read the counts"): self.assertIn(s, t)
        self.assertNotRegex(t, r"(?i)independently (verified|replayed|reviewed)")
        self.assertIn('href="dependencies.html"', open(os.path.join(REPO, "book6/verify/heat-register.html"), encoding="utf-8").read())

    def test_euler_adaptation_is_labelled_untested_and_not_assumed_compatible(self):
        t = open(os.path.join(TL, "euler1747/README.md"), encoding="utf-8").read()
        for s in ("UNTESTED", "v4.35.0", "No Lean run", "is assumed to carry over"): self.assertIn(s, t)
        self.assertEqual(len(open(os.path.join(TL, "euler1747/roots.txt"), encoding="utf-8").read().split()), 4)

if __name__ == "__main__": unittest.main()
