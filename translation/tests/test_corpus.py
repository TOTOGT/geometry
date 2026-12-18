import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import adapters, core, render

def mk(n=60, mod=None):
    C = core.Corpus(); objs, pay = adapters.synthetic(n)
    for o in objs:
        if mod and o["id"] == mod: o = dict(o, statement=o["statement"] + " X")
        C.add(o, pay[o["id"]])
    return C
G = lambda v="miss": {k: v for k in core.GATES}
B = dict(program="p", kind="lemma", cls="public", title="t", statement="s")

class T(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(dir="/tmp")
    def tearDown(self): shutil.rmtree(self.d, ignore_errors=True)
    def test_valid_synthetic_corpus(self): self.assertEqual(mk().problems(), [])
    def test_cycle_and_dangling_detected(self):
        C = core.Corpus(); C.add(dict(B, gates=G(), id="a", depends=["b"])); C.add(dict(B, gates=G(), id="b", depends=["a"])); self.assertTrue(any("cycle" in p[1] for p in C.problems()))
        C2 = core.Corpus(); C2.add(dict(B, gates=G(), id="a", depends=["zz"])); self.assertTrue(any("dangling" in p[1] for p in C2.problems()))
    def test_review_gate_cannot_be_self_promoted(self):
        C = core.Corpus(); C.add(dict(B, gates=G("ok"), id="a", translator="me", reviews=[{"reviewer": "me", "digest": "x"}])); self.assertTrue(any("review gate" in p[1] for p in C.problems()))
    def test_candidate_correspondence_cannot_be_verified(self):
        g = G(); g["slu"] = "ok"; C = core.Corpus(); C.add(dict(B, gates=g, id="a", correspondence="candidate")); self.assertTrue(any("candidate" in p[1] for p in C.problems()))
    def test_synthetic_must_be_flagged(self):
        C = core.Corpus(); C.add(dict(B, program="synthetic-x", gates=G(), id="a")); self.assertTrue(any("synthetic" in p[1] for p in C.problems()))
    def test_public_tree_has_no_restricted_material_and_links_resolve(self):
        C = mk(); st = render.build(C, self.d, cache={}); pub = os.path.join(self.d, "public"); blob = b""
        for r, _, fs in os.walk(pub):
            for f in fs:
                if f.endswith((".html", ".json")): blob += open(os.path.join(r, f), "rb").read()
        for i, o in C.objs.items():
            if o["cls"] == "restricted": self.assertNotIn(('"%s"' % i).encode(), blob); self.assertNotIn(o["statement"].encode(), blob)
        for tree in ("public", "restricted"):
            for r, _, fs in os.walk(os.path.join(self.d, tree)):
                for f in fs:
                    if f.endswith(".html"):
                        for v in re.findall(r'(?:href|src)="([^"#]+)', open(os.path.join(r, f), encoding="utf-8").read()):
                            self.assertFalse(re.match(r"[a-z]+:", v), v); self.assertTrue(os.path.exists(os.path.normpath(os.path.join(r, v))), (f, v))
        self.assertEqual(render.verify(pub, st["public"]["root_sha256"]), [])
    def test_deterministic(self):
        a = render.build(mk(), os.path.join(self.d, "a"), cache={}); b = render.build(mk(), os.path.join(self.d, "b"), cache={})
        self.assertEqual({k: v["root_sha256"] for k, v in a.items()}, {k: v["root_sha256"] for k, v in b.items()})
    def test_incremental_rewrites_only_affected_pages(self):
        cache = {}; C = mk(); render.build(C, self.d, cache=cache); s0 = render.build(C, self.d, cache=cache)
        self.assertEqual(sum(v["rendered"] for v in s0.values()), 0)
        rev = C.reverse(); oid = max(C.objs, key=lambda i: len(rev[i])); s1 = render.build(mk(mod=oid), self.d, cache=cache)
        n = sum(v["rendered"] for v in s1.values()); self.assertGreaterEqual(n, 2); self.assertLessEqual(n, 2 * (len(rev[oid]) + 1))
    def test_corruption_is_detected(self):
        st = render.build(mk(), self.d, cache={}); pub = os.path.join(self.d, "public"); pin = st["public"]["root_sha256"]
        g = next(os.path.join(r, x) for r, _, fs in os.walk(os.path.join(pub, "o")) for x in fs)
        b = bytearray(open(g, "rb").read()); b[10] ^= 1; open(g, "wb").write(bytes(b)); self.assertTrue(render.verify(pub, pin))
        open(os.path.join(pub, "manifest.json"), "ab").write(b" "); self.assertTrue(any("pinned root" in p for p in render.verify(pub, pin)))
    def test_payload_sharing(self):
        s = mk(200).storage(); self.assertLess(s["shared_total_bytes"], s["inlined_total_bytes"]); self.assertLess(s["payload_blobs"], s["payload_references"])
    def test_closure(self):
        C = mk(80)
        for i in list(C.objs)[:20]:
            seen, st = set(), list(C.objs[i]["depends"])
            while st:
                n = st.pop()
                if n not in seen: seen.add(n); st += C.objs[n]["depends"]
            self.assertEqual(set(C.closure(i)), seen)
if __name__ == "__main__": unittest.main()

class BrandOptIn(unittest.TestCase):
    def test_brand_is_off_by_default_and_on_when_set(self):
        import render
        self.assertIsNone(render.BRAND); a = render.shell("t", "<p>x</p>", 0, "restricted"); self.assertNotIn("record-signature", a)
        render.BRAND = {"book_label": "X", "record_brand": ["PHAT", "LƎ∀N", "SLU"], "brands": [{"key": "phat", "name": "PHAT LƎ∀N SLU", "is": "id"}]}
        try:
            b = render.shell("t", "<p>x</p>", 0, "restricted")
            self.assertIn("PHAT LƎ∀N SLU", b); self.assertIn("RESTRICTED", b); self.assertIn('class="brands"', b)
        finally: render.BRAND = None
