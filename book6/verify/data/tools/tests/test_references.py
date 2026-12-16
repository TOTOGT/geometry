"""Reference register discipline from the Harris foundations directive: nothing is 'verified' without the bytes, section and pages
recorded; the directive file is kept byte for byte; counts of references and dependencies are reported separately from Opus objects."""
import os, json, hashlib, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = json.load(open(os.path.join(ROOT, "references", "register.json"), encoding="utf-8"))

class Register(unittest.TestCase):
    def test_directive_is_byte_identical(self):
        b = open(os.path.join(ROOT, REG["directive"]), "rb").read()
        self.assertEqual(hashlib.sha256(b).hexdigest(), REG["directive_sha256"])

    def test_five_references_with_ids(self):
        self.assertEqual([r["id"] for r in REG["references"]], ["H55A", "H55B", "H137", "H282", "HAG"])

    def test_no_verification_without_evidence(self):
        for r in REG["references"]:
            if r["status"] == "verified":
                for k in ("pdf_sha256", "theorem_or_section", "printed_page", "pdf_page", "version"):
                    self.assertTrue(r.get(k), "%s verified without %s" % (r["id"], k))
            else:
                self.assertEqual(r["status"], "pending")

    def test_matched_dependencies_are_classified_and_proved(self):
        ok = {"exact match", "specialization", "generalization", "analogy", "conflict", "unresolved"}
        for d in REG["dependencies"]:
            self.assertIn(d["relation"], ok)
            if d["relation"] != "unresolved": self.assertTrue(d.get("connecting_implication"), d.get("id"))
            self.assertIn(d["reference"], [r["id"] for r in REG["references"]])

    def test_counts_present_and_not_mixed_with_opus_objects(self):
        self.assertEqual(set(REG["counts"]), {"references_inspected", "dependencies_matched", "mismatches", "corrections", "open_obligations"})
