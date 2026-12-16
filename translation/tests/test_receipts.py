"""Regression tests for the Lean receipt tool: no failure mode may leave or produce a success receipt."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, stat, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lean"))
import lean_receipt as lr

GOOD_SRC = "namespace T\ntheorem a : 1 = 1 := rfl\ntheorem b : 2 = 2 := rfl\nend T\n#print axioms T.a\n#print axioms T.b\n"
GOOD_OUT = "'T.a' depends on axioms: [propext]\n'T.b' does not depend on any axioms\n"


class Env:
    def __init__(self, src=GOOD_SRC, out=GOOD_OUT, code=0, with_exe=True, manifest=True):
        self.d = tempfile.mkdtemp()
        self.file = os.path.join(self.d, "T.lean")
        open(self.file, "w").write(src)
        if manifest: json.dump({"packages": [{"name": "mathlib", "rev": "abc123"}]}, open(os.path.join(self.d, "lake-manifest.json"), "w"))
        self.exe = os.path.join(self.d, "fakelean")
        self.set(out, code, with_exe)

    def set(self, out, code, with_exe=True):
        open(os.path.join(self.d, "canned.txt"), "w").write(out)
        if with_exe:
            open(self.exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo "Lean (version 4.32.0 fake)"; exit 0; fi\ncat %s/canned.txt\nexit %d\n' % (self.d, code))
            os.chmod(self.exe, 0o755)
        elif os.path.exists(self.exe): os.remove(self.exe)

    def run(self, allowed=None):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            return lr.compile_file(self.file, self.d, self.exe, allowed or lr.DEFAULT_AXIOMS)[0]

    def receipt(self): return os.path.join(self.d, "T.receipt.json")
    def failed(self): return os.path.join(self.d, "T.failed.json")


class Receipts(unittest.TestCase):
    def assertFailsClosed(self, e):
        self.assertNotEqual(e.run(), 0)
        self.assertFalse(os.path.exists(e.receipt())); self.assertTrue(os.path.exists(e.failed()))

    def test_success_and_verify(self):
        e = Env(); self.assertEqual(e.run(), 0)
        r = json.load(open(e.receipt()))
        self.assertEqual(r["mathlib_rev"], "abc123"); self.assertEqual(r["exit_status"], 0)
        self.assertEqual(r["file_sha256"], lr.sha(open(e.file, "rb").read())); self.assertIn("fakelean", r["command"][0])
        self.assertEqual(lr.verify_receipt(r, open(e.file, "rb").read()), [])

    def test_missing_executable(self): self.assertFailsClosed(Env(with_exe=False))
    def test_invalid_import(self): self.assertFailsClosed(Env(out="T.lean:1:0: error: object file 'X.olean' of module Mathlib.Nope does not exist\n", code=1))
    def test_invalid_proof(self): self.assertFailsClosed(Env(out="T.lean:2:30: error: type mismatch\n", code=1))
    def test_error_text_with_exit_zero(self): self.assertFailsClosed(Env(out="T.lean:2:1: error: boom\n" + GOOD_OUT, code=0))
    def test_sorry_warning(self): self.assertFailsClosed(Env(out="T.lean:2:8: warning: declaration uses 'sorry'\n" + GOOD_OUT))
    def test_sorry_in_source(self): self.assertFailsClosed(Env(src=GOOD_SRC.replace("rfl", "by sorry", 1)))
    def test_custom_axiom_in_source(self): self.assertFailsClosed(Env(src="axiom foo : False\n" + GOOD_SRC))
    def test_sorryAx_reported(self): self.assertFailsClosed(Env(out="'T.a' depends on axioms: [sorryAx]\n'T.b' does not depend on any axioms\n"))
    def test_unauthorised_axiom(self): self.assertFailsClosed(Env(out="'T.a' depends on axioms: [propext, MyAxiom]\n'T.b' does not depend on any axioms\n"))
    def test_missing_declaration_report(self): self.assertFailsClosed(Env(out="'T.a' depends on axioms: [propext]\n"))
    def test_missing_manifest(self): self.assertFailsClosed(Env(manifest=False))

    def test_failed_rerun_removes_stale_success(self):
        e = Env(); self.assertEqual(e.run(), 0); self.assertTrue(os.path.exists(e.receipt()))
        e.set("T.lean:1:0: error: broken\n", 1)
        self.assertNotEqual(e.run(), 0)
        self.assertFalse(os.path.exists(e.receipt()))

    def test_verify_rejects_tampering(self):
        e = Env(); e.run(); r = json.load(open(e.receipt())); src = open(e.file, "rb").read()
        self.assertTrue(lr.verify_receipt(r, src + b"\n-- edit\n"))                     # different source bytes
        for k, v in (("exit_status", 1), ("status", "FAILED"), ("mathlib_rev", "other"), ("output", GOOD_OUT + "x")):
            t = dict(r); t[k] = v; self.assertTrue(lr.verify_receipt(t, src), k)       # body / hash no longer recompute
        t = dict(r); t["axioms"] = {"T.a": [], "T.b": []}; t["body_sha256"] = lr.body_sha(t)
        self.assertTrue(lr.verify_receipt(t, src))                                      # forged axiom table, rehashed: caught by re-judging the output

    def test_verify_rejects_forged_success_for_failing_output(self):
        e = Env(); e.run(); r = json.load(open(e.receipt())); src = open(e.file, "rb").read()
        r["output"] = "T.lean:1:0: error: x\n" + r["output"]; r["output_sha256"] = lr.sha(r["output"].encode()); r["body_sha256"] = lr.body_sha(r)
        self.assertTrue(lr.verify_receipt(r, src))


if __name__ == "__main__": unittest.main()
