"""End-to-end: a well-formed receipt (produced by lean_receipt.py with a stand-in compiler) is ingested by tl.py and the
independent checker; any tampering is not."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "lean"))
import lean_receipt as lr
REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the checkout this file is in, unless overridden


class Ingest(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(); self.d = os.path.join(self.t, "translation")
        shutil.copytree(ROOT, self.d, ignore=shutil.ignore_patterns("__pycache__", "*.receipt.json", "*.failed.json"))
        self.lean = os.path.join(self.d, "lean", "AlgebraicBound.lean")
        names = lr.qualified_theorems(open(self.lean).read())
        canned = os.path.join(self.t, "canned.txt"); open(canned, "w").write("".join("'%s' depends on axioms: [propext, Classical.choice, Quot.sound]\n" % n for n in names))
        self.exe = os.path.join(self.t, "fakelean")
        open(self.exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo "Lean (stand-in)"; exit 0; fi\ncat %s\n' % canned); os.chmod(self.exe, 0o755)
        with contextlib.redirect_stdout(io.StringIO()):
            self.code, self.rp = lr.compile_file(self.lean, REPO, self.exe, lr.DEFAULT_AXIOMS)
        self.n = len(names)

    def sh(self, *a):
        return subprocess.run([sys.executable] + list(a), cwd=self.d, capture_output=True, text=True)

    def units(self):
        self.assertEqual(self.sh("tl.py", "build", "--repo", REPO).returncode, 0)
        return {u["id"]: u for u in json.load(open(os.path.join(self.d, "ledger", "ledger.json")))["units"] if u["id"].startswith("b6.il.")}

    def test_valid_receipt_is_ingested(self):
        self.assertEqual(self.code, 0)
        u = self.units(); self.assertEqual(len(u), self.n)
        self.assertTrue(all(x["lean"]["status"] == "KERNEL_CHECKED" for x in u.values()))
        r = self.sh("check/independent_check.py", "--repo", REPO, "--out", os.path.join(self.t, "g.json"))
        g = json.load(open(os.path.join(self.t, "g.json")))["units"]
        self.assertTrue(all(g[i]["gates"]["G3"]["status"] == "PASS_BY_RECEIPT" for i in u))
        self.assertTrue(all(not g[i]["accepted"] for i in g))

    def test_tampered_receipt_is_not_ingested(self):
        r = json.load(open(self.rp)); r["axioms"][next(iter(r["axioms"]))] = []; open(self.rp, "w").write(json.dumps(r))
        u = self.units(); self.assertTrue(all(x["lean"]["status"] == "WRITTEN_NOT_COMPILED" for x in u.values()))

    def test_receipt_for_other_source_is_not_ingested(self):
        open(self.lean, "a").write("\n-- edit\n")
        r = self.sh("tl.py", "build", "--repo", REPO)   # source pin no longer matches: build must not mark anything compiled
        led = json.load(open(os.path.join(self.d, "ledger", "ledger.json")))["units"] if r.returncode == 0 else []
        self.assertFalse(any(u["lean"]["status"] == "KERNEL_CHECKED" for u in led if u["id"].startswith("b6.il.")))

    def test_tampered_pd_receipt_fails_g3(self):
        shutil.copytree(os.path.join(ROOT, "receipts"), os.path.join(self.d, "receipts"), dirs_exist_ok=True)
        p = os.path.join(self.d, "receipts", "PhaseDrift.receipt.json"); r = json.load(open(p))
        r["axioms"][next(iter(r["axioms"]))] = ["sorryAx"]; open(p, "w").write(json.dumps(r))
        out = os.path.join(self.t, "g2.json"); self.sh("check/independent_check.py", "--repo", REPO, "--out", out)
        g = json.load(open(out))["units"]
        self.assertTrue(any(v["gates"]["G3"]["status"] == "FAIL" for k, v in g.items() if k.startswith("b6.pd.")))


if __name__ == "__main__": unittest.main()
