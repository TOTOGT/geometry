import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import hashlib, json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "site")); import gen_site as gs
sha = lambda b: hashlib.sha256(b).hexdigest()

class T(unittest.TestCase):
    def test_public_receipt_has_no_machine_path_and_keeps_provenance(self):
        for n in ("PhaseDrift", "PhaseGeneral"):
            raw = open(os.path.join(ROOT, "receipts", n + ".receipt.json"), "rb").read()
            out, info = gs.sanitize_receipt(raw); d = json.loads(out)
            self.assertNotIn(gs._U.encode(), out)
            self.assertEqual(d["sanitized"]["original_file_sha256"], sha(raw)); self.assertEqual(info["original_file_sha256"], sha(raw))
            body = {k: v for k, v in d.items() if k != "body_sha256"}
            self.assertEqual(d["body_sha256"], sha(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()))
            for k in ("file_sha256", "output_sha256", "augmented_sha256", "axioms", "exit_status", "mathlib_rev"): self.assertEqual(d[k], json.loads(raw)[k])
    def test_receipt_without_paths_is_returned_unchanged(self):
        raw = b'{"schema":"lean-receipt/2"}'; out, info = gs.sanitize_receipt(raw); self.assertEqual(out, raw); self.assertIsNone(info)
    def test_original_receipts_untouched_still_contain_path(self):
        raw = open(os.path.join(ROOT, "receipts", "PhaseDrift.receipt.json"), "rb").read(); self.assertIn(gs._U.encode(), raw)
if __name__ == "__main__": unittest.main()
