"""The typeset statements must be faithful to the ledger statements at token level, and experiments must stay labelled as illustrations."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "site"))
import present as P

class Present(unittest.TestCase):
    def units(self): return [u for u in json.load(open(os.path.join(ROOT, "ledger", "ledger.json")))["units"] if u["id"].startswith("b6.")]
    def stmt(self, u): return (u["lean"].get("statement") if u["lean"]["status"] != "NONE" else u["math"]) or ""
    def test_every_statement_is_token_faithful(self):
        bad = [(u["id"], P.fidelity(self.stmt(u))) for u in self.units() if P.fidelity(self.stmt(u))]
        self.assertEqual(bad, [])
    def test_application_is_not_fused(self):
        t = P.lean_tex("theorem t : lieDelta Y12 = -3 * delta p")
        self.assertIn("\\mathrm{lieDelta}\\,\\mathrm{Y12}", t); self.assertIn("\\delta\\,p", t)
        self.assertEqual(P.fidelity("f x y = g (x + y)"), [])
    def test_dropping_a_token_is_detected(self):
        orig = P.lean_tex
        try:
            P.lean_tex = lambda s: "\\mathrm{lieDelta}"
            self.assertTrue(P.fidelity("lieDelta Y12 = 3"))
        finally: P.lean_tex = orig
    def test_dotted_and_starred(self):
        self.assertIn("\\mathrm{Finset.range}", P.lean_tex("∑ j ∈ Finset.range n, f j")); self.assertNotIn("\\cdot\\,}", P.lean_tex("error(x*) = ||x*||"))
    def test_experiments_are_labelled_illustrations(self):
        src = open(os.path.join(ROOT, "site", "present.py"), encoding="utf-8").read()
        self.assertEqual(src.count('<span class="dot d-fail">Illustration</span>'), 1)  # in the shared ex() template, applied to every experiment
        self.assertIn("Illustrative model", src); self.assertIn("not themselves verified results", src)
if __name__ == "__main__": unittest.main()


class BookCorrections(unittest.TestCase):
    """Editorial rule: every refutation is addressed in the book where the claim appears; every library card,
    subject page and unit page links to that correction, and the correction links back to its evidence."""
    def setUp(self):
        self.root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); self.repo = os.path.dirname(self.root)
        self.cfg = json.load(open(os.path.join(self.root, "site", "book6.site.json"), encoding="utf-8"))

    def test_every_refutation_has_a_correction(self):
        led = json.load(open(os.path.join(self.root, "ledger", "ledger.json"), encoding="utf-8"))["units"]
        corr = self.cfg.get("corrections", {})
        neg = [u["id"] for u in led if "\u00ac" in (u.get("lean", {}).get("statement") or "")]
        self.assertTrue(neg)
        self.assertEqual([i for i in neg if i not in corr], [])

    def test_correction_anchors_exist_and_link_back(self):
        for uid, ref in self.cfg.get("corrections", {}).items():
            page, _, anchor = ref.partition("#")
            txt = open(os.path.join(self.repo, page), encoding="utf-8").read()
            self.assertIn('id="%s"' % anchor, txt, "%s: anchor missing" % uid)
            self.assertIn("book6/verify/u/%s.html" % uid, txt, "%s: no link back to evidence" % uid)


class BrandRegister(unittest.TestCase):
    NAMES = ["PHAT LƎ∀N SLU", "dm³-lab", "G⁶", "G6 LLC", "Principia Orthogona", "Imaginary Origin", "AXLE", "LAW3M"]

    def test_canonical_spellings_are_exact(self):
        cfg = json.load(open(os.path.join(ROOT, "site", "book6.site.json"), encoding="utf-8"))
        self.assertEqual([b["name"] for b in cfg["brands"]], self.NAMES)
        self.assertEqual("".join(cfg["record_brand"]), "PHATLƎ∀NSLU")

    def test_every_generated_page_carries_the_brand_row(self):
        site = os.path.join(os.path.dirname(ROOT), "book6", "verify")
        if not os.path.isdir(site): self.skipTest("site not generated here")
        for f in ("index.html", "library.html", "s/pd.html", "u/b6.pd.decay_ode_false.html"):
            t = open(os.path.join(site, f), encoding="utf-8").read()
            for n in self.NAMES: self.assertIn(">%s</span>" % n, t, "%s lacks %s" % (f, n))
