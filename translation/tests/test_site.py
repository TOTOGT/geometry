"""The generated verification site: statuses come from evidence, missing stays missing, failures stay failed,
links resolve, the in-browser hash checks agree with Python, and tampering is visible."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "check"))
import independent_check as ic
REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the checkout this file is in, unless overridden
REF = os.environ.get("GEOMETRY_REF", "HEAD")  # the revision whose book6 pages are tested; the branch tip when run on the branch
JSDOM = os.environ.get("PA_JSDOM", "/tmp/jsd/node_modules")


def gen(root, out, tree=None):
    a = [sys.executable, os.path.join(root, "site", "gen_site.py"), "--repo", REPO, "--out", out]
    if tree: a += ["--tree", tree]
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    return r.stdout


def text(path):
    t = re.sub(r"<script.*?</script>", "", open(path, encoding="utf-8").read(), flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.mkdtemp(); cls.tree = os.path.join(cls.t, "tree"); os.makedirs(os.path.join(cls.tree, "book6"))
        subprocess.run("git -C %s archive %s book6/index.html book6/ch-geometry-of-information-loss.html book6/Heat-Recovery-v0.5.1.pdf impa-portal.html | tar -x -C %s" % (REPO, REF, cls.tree), shell=True, check=True)
        shutil.copy(os.path.join(os.path.dirname(ROOT), "vol2-toymodel.html"), os.path.join(cls.tree, "vol2-toymodel.html"))  # corrected chapter: anchors and return links are checked
        cls.site = os.path.join(cls.tree, "book6", "verify"); gen(ROOT, cls.site, cls.tree)

    def page(self, uid): return text(os.path.join(self.site, "u", uid + ".html"))

    def test_structure_and_links(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "site", "check_site.py"), self.site], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("126 pages", r.stdout)

    def test_pdf_link_and_bytes(self):
        pdf = os.path.join(self.tree, "book6", "Heat-Recovery-v0.5.1.pdf")
        self.assertTrue(open(pdf, "rb").read(5) == b"%PDF-")
        for f in ("verify/index.html", "ch-geometry-of-information-loss.html"):
            self.assertIn("Heat-Recovery-v0.5.1.pdf", open(os.path.join(self.tree, "book6", f)).read())
        src = {s["key"]: s for s in json.load(open(os.path.join(ROOT, "sources.json")))["sources"]}
        import hashlib
        self.assertEqual(hashlib.sha256(open(pdf, "rb").read()).hexdigest(), src["heat.pdf"]["sha256"])

    def test_book_pages_link_to_verification(self):
        i = open(os.path.join(self.tree, "book6", "index.html")).read()
        self.assertIn('href="verify/index.html"', i); self.assertIn('href="ch-geometry-of-information-loss.html"', i)
        self.assertIn("114 ledger units", i)
        gen(ROOT, self.site, self.tree)   # idempotent: patch blocks replaced, not duplicated
        self.assertEqual(open(os.path.join(self.tree, "book6", "index.html")).read().count("<!--pa-verify-0:begin-->"), 1)

    def test_exemplar_dossier_is_on_the_page(self):
        p = self.page("b6.pd.delta_rate")
        for needle in ["Then $\\dot\\delta", "Along the product field Y12", "theorem delta_rate : lieDelta Y12 = -3", "def lieDelta", "def Y12", "Classical.choice, Quot.sound, propext",
                       "PASS_BY_RECEIPT", "pd-delta_rate", "b6.pd.decay_ode_false", "did not run Lean", "No independent review has taken place", "Prepare a review entry", "sha256 fba0ef96"]:
            self.assertIn(needle, p.replace("record sha256 fba0ef96", "sha256 fba0ef96") if needle.startswith("sha256") else p, needle)
        d = self.page("b6.pd.decay_ode_false")
        self.assertIn("Negative result", d); self.assertIn("NEGATIVE", open(os.path.join(self.site, "index.html")).read())
        self.assertIn("separate units", p)

    def test_missing_evidence_stays_visibly_missing(self):
        g = self.page("b6.gil.05")
        self.assertIn("Source not bound", g); self.assertIn("No Lean declaration", g)
        h = open(os.path.join(self.site, "u", "b6.gil.05.html")).read()
        self.assertRegex(h, r"Source extracted</span><span class=\"chip s-miss\">MISSING")
        self.assertRegex(h, r"Lean compiled</span><span class=\"chip s-miss\">MISSING")

    def test_nothing_is_accepted_without_review(self):
        idx = open(os.path.join(self.site, "evidence.html")).read()
        self.assertNotRegex(idx, r">ACCEPTED<"); self.assertEqual(idx.count(">NOT ACCEPTED<"), 114 + 2)  # 114 rows + 2 exemplar cards
        for f in os.listdir(os.path.join(self.site, "u")):
            h = open(os.path.join(self.site, "u", f)).read()
            self.assertNotRegex(h, r"Independently reviewed</span><span class=\"chip s-ok\"")

    def test_browser_logic_agrees_with_python(self):
        r = subprocess.run(["node", os.path.join(ROOT, "site", "js_check.js"), self.site], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("296 passed, 0 failed", r.stdout)

    @unittest.skipUnless(os.path.isdir(JSDOM), "jsdom not installed")
    def test_dom_interactions(self):
        env = dict(os.environ, NODE_PATH=JSDOM)
        r = subprocess.run(["node", os.path.join(ROOT, "site", "dom_check.js"), self.site], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        bad = os.path.join(self.t, "tampered"); shutil.copytree(self.site, bad)
        p = os.path.join(bad, "data", "lean", "PhaseDrift.lean"); open(p, "w").write(open(p).read().replace("lieDelta Y12 = -3 := by", "lieDelta Y12 = -4 := by", 1))
        r = subprocess.run(["node", os.path.join(ROOT, "site", "dom_check.js"), bad, "tamper"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("tampered evidence is reported FAIL", r.stdout)

    def test_deterministic(self):
        b = os.path.join(self.t, "again"); gen(ROOT, b)
        self.assertEqual(open(os.path.join(b, "data", "manifest.json")).read(), open(os.path.join(self.site, "data", "manifest.json")).read())
        self.assertEqual(open(os.path.join(b, "index.html")).read(), open(os.path.join(self.site, "index.html")).read())


class Statuses(unittest.TestCase):
    """Statuses follow the evidence: change the evidence in a private copy and regenerate."""
    def setUp(self):
        self.t = tempfile.mkdtemp(); self.d = os.path.join(self.t, "translation")
        shutil.copytree(ROOT, self.d, ignore=shutil.ignore_patterns("__pycache__")); self.out = os.path.join(self.t, "site")

    def idx(self): return open(os.path.join(self.out, "index.html")).read()
    def pg(self, uid): return open(os.path.join(self.out, "u", uid + ".html")).read()

    def test_tampered_receipt_shows_failed(self):
        p = os.path.join(self.d, "receipts", "PhaseDrift.receipt.json"); r = json.load(open(p))
        k = next(k for k in r["axioms"] if k.endswith(".delta_rate")); r["axioms"][k] = ["sorryAx"]; json.dump(r, open(p, "w"))
        gen(self.d, self.out)
        self.assertIn("FAILED GATE", self.pg("b6.pd.delta_rate")); self.assertRegex(self.pg("b6.pd.delta_rate"), r"Lean compiled</span><span class=\"chip s-(fail|miss|part)\"")
        self.assertNotRegex(self.pg("b6.pd.delta_rate"), r"Lean proof complete</span><span class=\"chip s-ok\"")

    def test_ledger_edit_shows_failed_not_silently_accepted(self):
        p = os.path.join(self.d, "ledger", "ledger.json"); L = json.load(open(p))
        u = next(x for x in L["units"] if x["id"] == "b6.pd.delta_rate"); u["slu"] = "Along the product field the quantity delta grows without bound."
        json.dump(L, open(p, "w")); gen(self.d, self.out)
        h = self.pg("b6.pd.delta_rate"); self.assertIn("FAILED GATE", h); self.assertRegex(h, r"PHAT reconstructed</span><span class=\"chip s-fail\"")

    def test_reviews_are_shown_and_self_review_is_ignored(self):
        L = json.load(open(os.path.join(ROOT, "ledger", "ledger.json")))["units"]; u = next(x for x in L if x["id"] == "b6.pd.delta_rate"); dg = ic.digest(u)
        p = os.path.join(self.d, "ledger", "reviews.json")
        json.dump({"reviews": [{"unit": u["id"], "gate": "G1", "reviewer": "GPT", "verdict": "PASS", "evidence": "read l.436-438", "digest": dg},
                               {"unit": u["id"], "gate": "G4", "reviewer": "Claude", "verdict": "PASS", "evidence": "self", "digest": dg}]}, open(p, "w"))
        gen(self.d, self.out); h = self.pg("b6.pd.delta_rate")
        self.assertIn("G1</td><td data-h=\"Status\"><span class=\"chip s-ok\">PASS", h); self.assertIn("read l.436-438", h)
        self.assertRegex(h, r"G4</td><td data-h=\"Status\"><span class=\"chip s-miss\">NOT_ESTABLISHED")
        self.assertNotIn(">ACCEPTED<", h)


if __name__ == "__main__": unittest.main()


class CorrectionAnchors(unittest.TestCase):
    def test_broken_correction_anchor_is_caught(self):
        sys.path.insert(0, os.path.join(ROOT, "site")); import check_site
        t = tempfile.mkdtemp(); tree = os.path.join(t, "tree"); os.makedirs(os.path.join(tree, "book6"))
        shutil.copy(os.path.join(os.path.dirname(ROOT), "vol2-toymodel.html"), os.path.join(tree, "vol2-toymodel.html"))
        site = os.path.join(tree, "book6", "verify"); shutil.copytree(os.path.join(os.path.dirname(ROOT), "book6", "verify"), site)
        n, ok = check_site.check(site); self.assertEqual([p for p in ok if "vol2" in p], [])
        p = os.path.join(tree, "vol2-toymodel.html"); x = open(p, encoding="utf-8").read(); self.assertIn('id="phase-drift"', x)
        open(p, "w", encoding="utf-8").write(x.replace('id="phase-drift"', 'id="phase-drift-x"')); check_site.EXT.clear()
        n, bad = check_site.check(site); self.assertTrue([q for q in bad if "missing anchor" in q and "phase-drift" in q])
        shutil.rmtree(t)
