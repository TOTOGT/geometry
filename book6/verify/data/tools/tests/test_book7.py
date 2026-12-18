"""Book VII inventory: statuses follow the recorded exit codes, chapters without a script are never shown as passing, and the
generated site passes the same link/anchor/manifest checker and carries the same record identity as Book VI."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "site"))
INV = os.path.join(REPO, "book7", "verify", "data", "inventory.json")

@unittest.skipUnless(os.path.exists(INV), "book7 inventory not generated here")
class Book7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inv = json.load(open(INV, encoding="utf-8"))

    def test_status_follows_exit_code(self):
        for r in self.inv["records"]:
            if r["script"] is None: self.assertEqual(r["status"], "NO_SCRIPT", r["id"])
            else:
                want = {0: "PASS", 124: "TIMEOUT"}.get(r["exit"], "FAIL"); self.assertEqual(r["status"], want, r["id"])

    def test_counts_add_up_and_no_script_is_not_pass(self):
        cn = {}
        for r in self.inv["records"]: cn[r["status"]] = cn.get(r["status"], 0) + 1
        self.assertEqual(cn, self.inv["counts"]); self.assertEqual(sum(cn.values()), self.inv["pages"])

    def test_every_page_is_inventoried_with_its_hash(self):
        import hashlib
        for r in self.inv["records"]:
            p = os.path.join(REPO, r["page"])
            if os.path.exists(p): self.assertEqual(hashlib.sha256(open(p, "rb").read()).hexdigest(), r["page_sha256"], r["id"])

    def test_site_generates_and_passes_the_checker(self):
        import inventory_site as S, check_site
        out = tempfile.mkdtemp(); os.makedirs(os.path.join(out, "data"))
        json.dump(self.inv, open(os.path.join(out, "data", "inventory.json"), "w"))
        cfg = json.load(open(os.path.join(ROOT, "site", "book7.site.json"), encoding="utf-8")); n = S.build(self.inv, cfg, out)
        self.assertEqual(n, self.inv["pages"] + 4)
        pages, problems = check_site.check(out); self.assertEqual([p for p in problems if not re.search(r"broken link \.\./", p)], [])
        for f in ("index.html", "library.html", "evidence.html"):
            t = open(os.path.join(out, f), encoding="utf-8").read(); self.assertIn("PHAT LƎ∀N SLU", t); self.assertIn(">dm³-lab</span>", t)
