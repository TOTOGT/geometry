import copy, json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import tl


def unit(i, deps=()):
    u = tl.mk(i)
    u["role"] = "supporting-lemma"
    u["source"] = {"resolved": True}
    u["lean"] = {"status": "NONE"}
    u["obligations"] = [tl.ob("LEAN_ABSENT", "x")]
    u["depends"] = list(deps)
    return u


class Pure(unittest.TestCase):
    def test_decls(self):
        d = tl.lean_decls("theorem a (x : Nat) :\n  x = x := rfl\ndef b : Nat := 1\n")
        self.assertEqual(d["a"]["line"], 1); self.assertEqual(d["a"]["statement"], "theorem a (x : Nat) : x = x")
        self.assertIn("b", d)

    def test_axioms(self):
        a = tl.parse_axioms("'X.a' depends on axioms: [propext, sorryAx]\n'X.b' does not depend on any axioms\n")
        self.assertEqual(a["X.a"], ["propext", "sorryAx"]); self.assertEqual(a["X.b"], [])

    def test_tex_lines(self):
        t = "a\nb\nc\nd"
        self.assertEqual(tl.tex_lines(t, "2-3"), (True, "b\nc"))
        self.assertFalse(tl.tex_lines(t, "9")[0]); self.assertFalse(tl.tex_lines(t, "x")[0])

    def test_clean(self):
        self.assertEqual(tl.validate({"units": [unit("a"), unit("b", ["a"])]}), [])

    def test_equivalence_needs_proof(self):
        u = unit("a"); u["correspondence"] = {"status": "EQUIVALENCE_PROVED", "evidence": []}
        self.assertTrue(any("R3" in e for e in tl.validate({"units": [u]})))
        u["correspondence"]["evidence"] = [{"kind": "lean-equivalence-proof", "decl": "X.eq", "receipt": "r"}]
        self.assertEqual(tl.validate({"units": [u]}), [])

    def test_compilation_alone_is_not_equivalence(self):
        u = unit("a"); u["lean"] = {"status": "KERNEL_CHECKED", "axioms": []}
        u["obligations"] = []
        self.assertEqual(tl.validate({"units": [u]}), [])
        self.assertEqual(u["correspondence"]["status"], "UNREVIEWED")

    def test_sorry_rejected(self):
        u = unit("a"); u["lean"] = {"status": "KERNEL_CHECKED", "axioms": ["sorryAx"]}
        self.assertTrue(any("R4" in e for e in tl.validate({"units": [u]})))

    def test_cycle_and_dangling(self):
        errs = tl.validate({"units": [unit("a", ["b"]), unit("b", ["a"]), unit("c", ["zz"])]})
        self.assertTrue(any("cycle" in e for e in errs)); self.assertTrue(any("dangling" in e for e in errs))

    def test_unresolved_source_needs_obligation(self):
        u = unit("a"); u["source"] = {"resolved": False}
        self.assertTrue(any("R6" in e for e in tl.validate({"units": [u]})))

    def test_status_is_run_status(self):
        u = unit("a"); u["verification"] = {"tier": "script-checked", "status": "PASS", "run_line": "FAIL x", "run_line_in_log": True}
        self.assertTrue(any("R5" in e for e in tl.validate({"units": [u]})))


class Sync(unittest.TestCase):
    def test_stale_propagation(self):
        d = tempfile.mkdtemp(); g = lambda *a: subprocess.run(["git", "-C", d] + list(a), check=True, capture_output=True, text=True).stdout.strip()
        g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
        open(d + "/src.txt", "w").write("one"); g("add", "."); g("commit", "-qm", "1"); c1 = g("rev-parse", "HEAD")
        open(d + "/src.txt", "w").write("two"); g("commit", "-qam", "2"); c2 = g("rev-parse", "HEAD")
        w = tempfile.mkdtemp()
        tl.SOURCES, tl.LEDGER = w + "/s.json", w + "/l.json"
        tl.save(tl.SOURCES, {"sources": [{"key": "k", "commit": c1, "path": "src.txt", "sha256": tl.sha(b"one")}]})
        a, b, c = unit("a"), unit("b", ["a"]), unit("c")
        a["source"]["authoritative_file"] = "src.txt"
        tl.save(tl.LEDGER, {"units": [a, b, c]})
        class A: repo = d; ref = ["k=" + c2]
        tl.cmd_sync(A)
        st = {u["id"]: u["stale"] for u in tl.load(tl.LEDGER)["units"]}
        self.assertEqual(st, {"a": True, "b": True, "c": False})
        class B: repo = d; ref = None
        tl.cmd_sync(B)
        self.assertFalse(any(u["stale"] for u in tl.load(tl.LEDGER)["units"]))


if __name__ == "__main__":
    unittest.main()
