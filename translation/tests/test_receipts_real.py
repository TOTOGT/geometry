"""Receipt tests against REAL Lean output (captured from the founder's machine on 2026-12-15) and structural attacks."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, sys, tempfile, unittest, contextlib, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lean")); sys.path.insert(0, HERE)
import lean_receipt as lr
from test_receipts import Env, GOOD_SRC, GOOD_OUT

FX = os.path.join(HERE, "fixtures")
rd = lambda n: open(os.path.join(FX, n), encoding="utf-8").read()
ALLOWED = set(lr.DEFAULT_AXIOMS)


class RealOutput(unittest.TestCase):
    def test_real_success_output_accepted(self):
        why, ax = lr.judge(rd("real_AlgebraicBound_f5184d0f.lean"), rd("real_success_output.txt"), 0, ALLOWED)
        self.assertEqual(why, []); self.assertEqual(len(ax), 9)

    def test_real_11_declaration_run_accepted(self):
        why, ax = lr.judge(rd("real_AlgebraicBound_2ab88a42.lean"), rd("real_success_output_11.txt"), 0, ALLOWED)
        self.assertEqual(why, []); self.assertEqual(len(ax), 11)

    def test_real_import_error_rejected(self):
        why, _ = lr.judge(rd("real_AlgebraicBound_f5184d0f.lean"), rd("real_import_error_output.txt"), 1, ALLOWED)
        self.assertTrue(why)
        why, _ = lr.judge(rd("real_AlgebraicBound_f5184d0f.lean"), rd("real_import_error_output.txt"), 0, ALLOWED)  # the original bug: exit recorded as 0
        self.assertTrue(any("error" in w for w in why))

    def test_real_noncomputable_error_rejected_even_with_exit_zero(self):
        why, _ = lr.judge(rd("real_AlgebraicBound_f5184d0f.lean"), rd("real_noncomputable_error_output.txt"), 0, ALLOWED)
        self.assertTrue(any("error" in w for w in why))

    def test_real_output_against_wrong_source_rejected(self):
        src = rd("real_AlgebraicBound_f5184d0f.lean") + "\ntheorem extra : 1 = 1 := rfl\n"
        why, _ = lr.judge(src, rd("real_success_output.txt"), 0, ALLOWED)
        self.assertTrue(any("missing axiom report" in w for w in why))


class Inventory(unittest.TestCase):
    def test_namespace_qualification(self):
        self.assertEqual(lr.qualified_theorems("namespace A.B\ntheorem x : True := trivial\nsection\nlemma y : True := trivial\nend\ntheorem _root_.z : True := trivial\nend A.B\ntheorem w : True := trivial"),
                         ["A.B.x", "A.B.y", "z", "w"])

    def test_duplicate_report_rejected(self):
        e = Env(out=GOOD_OUT + "'T.a' depends on axioms: [propext]\n"); self.assertNotEqual(e.run(), 0); self.assertFalse(os.path.exists(e.receipt()))

    def test_unexpected_report_rejected(self):
        e = Env(out=GOOD_OUT + "'T.ghost' depends on axioms: [propext]\n"); self.assertNotEqual(e.run(), 0); self.assertFalse(os.path.exists(e.receipt()))

    def test_duplicate_declaration_rejected(self):
        e = Env(src=GOOD_SRC.replace("theorem b", "theorem a")); self.assertNotEqual(e.run(), 0)

    def test_missing_report_rejected(self):
        e = Env(out="'T.a' depends on axioms: [propext]\n"); self.assertNotEqual(e.run(), 0)


class Binding(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.exe = os.path.join(self.d, "fakelean")
        open(os.path.join(self.d, "Dep.lean"), "w").write("namespace D\ntheorem d : 1 = 1 := rfl\nend D\n")
        open(os.path.join(self.d, "Main.lean"), "w").write("import Dep\nimport Mathlib.Tactic.Ring\nnamespace M\ntheorem m : 1 = 1 := rfl\nend M\n#print axioms M.m\n")
        open(os.path.join(self.d, "lean-toolchain"), "w").write("leanprover/lean4:v4.32.0\n")
        json.dump({"packages": [{"name": "mathlib", "rev": "r1"}]}, open(os.path.join(self.d, "lake-manifest.json"), "w"))
        open(os.path.join(self.d, "canned.txt"), "w").write("'M.m' depends on axioms: [propext]\n")
        open(self.exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo v; exit 0; fi\ncat %s/canned.txt\n' % self.d); os.chmod(self.exe, 0o755)
        with contextlib.redirect_stdout(io.StringIO()):
            self.code, self.rp = lr.compile_file(os.path.join(self.d, "Main.lean"), self.d, self.exe, lr.DEFAULT_AXIOMS)
        self.rec = json.load(open(self.rp)); self.src = open(os.path.join(self.d, "Main.lean"), "rb").read()

    def test_receipt_binds_local_dependency_and_config(self):
        self.assertEqual(self.code, 0); self.assertIn("Dep", self.rec["local_dependencies"]); self.assertNotIn("Mathlib.Tactic.Ring", self.rec["local_dependencies"])
        self.assertEqual(set(self.rec["config_sha256"]), {"lean-toolchain", "lake-manifest.json"})
        self.assertEqual(lr.verify_receipt(self.rec, self.src, root=self.d), [])

    def test_modified_local_dependency_invalidates(self):
        open(os.path.join(self.d, "Dep.lean"), "a").write("-- changed\n")
        self.assertTrue(any("local dependencies changed" in p for p in lr.verify_receipt(self.rec, self.src, root=self.d)))

    def test_changed_toolchain_or_manifest_invalidates(self):
        open(os.path.join(self.d, "lean-toolchain"), "w").write("leanprover/lean4:v4.33.0\n")
        self.assertTrue(any("configuration" in p for p in lr.verify_receipt(self.rec, self.src, root=self.d)))

    def test_changed_manifest_invalidates(self):
        json.dump({"packages": [{"name": "mathlib", "rev": "r2"}]}, open(os.path.join(self.d, "lake-manifest.json"), "w"))
        self.assertTrue(any("configuration" in p for p in lr.verify_receipt(self.rec, self.src, root=self.d)))


class Interrupted(unittest.TestCase):
    def test_killed_compile(self):
        e = Env(); open(e.exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo v; exit 0; fi\ncat %s/canned.txt\nkill -9 $$\n' % e.d)
        self.assertNotEqual(e.run(), 0); self.assertFalse(os.path.exists(e.receipt()))
        self.assertIn("interrupted", " ".join(json.load(open(e.failed()))["reasons"]))

    def test_timeout(self):
        e = Env(); open(e.exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo v; exit 0; fi\nsleep 5\n')
        with contextlib.redirect_stdout(io.StringIO()):
            code, _ = lr.compile_file(e.file, e.d, e.exe, lr.DEFAULT_AXIOMS, timeout=1)
        self.assertNotEqual(code, 0); self.assertFalse(os.path.exists(e.receipt()))

    def test_partial_output_with_exit_zero(self):
        e = Env(out="'T.a' depends on axioms: [propext]\n"); self.assertNotEqual(e.run(), 0)   # truncated output: inventory incomplete


class Augmented(unittest.TestCase):
    def test_augmented_receipt_on_real_source(self):
        src = rd("real_PhaseDrift.lean"); names = lr.qualified_theorems(src)
        self.assertGreater(len(names), 20); self.assertTrue(all(n.startswith("PhaseDrift.") for n in names))
        d = tempfile.mkdtemp(); f = os.path.join(d, "PhaseDrift.lean"); open(f, "w").write(src)
        json.dump({"packages": [{"name": "mathlib", "rev": "r"}]}, open(os.path.join(d, "lake-manifest.json"), "w"))
        aug = lr.augment(src); self.assertEqual(sorted(lr.report_names("".join("'%s' does not depend on any axioms\n" % n for n in names))), sorted(names))
        canned = os.path.join(d, "c.txt"); open(canned, "w").write("".join("'%s' depends on axioms: [propext]\n" % n for n in names))
        exe = os.path.join(d, "fl"); open(exe, "w").write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo v; exit 0; fi\ncat %s\n' % canned); os.chmod(exe, 0o755)
        with contextlib.redirect_stdout(io.StringIO()):
            code, rp = lr.compile_file(f, d, exe, lr.DEFAULT_AXIOMS, aug=True)
        self.assertEqual(code, 0)
        rec = json.load(open(rp)); self.assertTrue(rec["augmented"]); self.assertEqual(rec["file_sha256"], lr.sha(src.encode()))
        self.assertEqual(lr.verify_receipt(rec, src.encode(), root=d), [])
        self.assertTrue(lr.verify_receipt(rec, (src + "\n-- x\n").encode(), root=d))
        self.assertIn("#print axioms PhaseDrift.", aug)


if __name__ == "__main__": unittest.main()
