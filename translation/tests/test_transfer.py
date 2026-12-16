import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import copy, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import adapters, core, transfer as T

def setup(n=40):
    C = core.Corpus(); objs, pay = adapters.synthetic(n, programs=2)
    for o in objs: C.add(dict(o, cls="public"), pay[o["id"]])
    A, B = T.Institution("Alpha (simulated)", "ka"), T.Institution("Beta (simulated)", "kb"); inst = {A.name: A, B.name: B}; cu = T.Custody(); cu.register(A.name, list(C.objs), core.sha(core.canon(sorted(C.objs))))
    return C, A, B, inst, cu
def verif(C): return {i: (lambda CC, i=i: (CC.objs[i]["statement"].startswith("theorem T"), "statement shape")) for i in C.objs}

class X(unittest.TestCase):
    def test_authorized_transfer_verifies_and_reverifies(self):
        C, A, B, inst, cu = setup(); ids = [sorted(C.objs)[-1]]; au = cu.grant(A, B.name, list(C.objs)); b = T.export_bundle(C, A, cu, ids, B.name, au)
        ok, R = T.receive_bundle(b, B, inst, cu, verifiers=verif(C)); self.assertTrue(ok, [r for r in R if not r["ok"]]); self.assertTrue(any("independent re-verification" in r["check"] for r in R))
        self.assertTrue(set(b["manifest"]) >= set(ids))
    def test_unauthorized_requests_refused(self):
        C, A, B, inst, cu = setup(); ids = [sorted(C.objs)[-1]]; au = cu.grant(A, B.name, ids)
        with self.assertRaises(PermissionError): T.export_bundle(C, A, cu, ids, "Gamma (simulated)", au)                       # wrong recipient
        with self.assertRaises(PermissionError): T.export_bundle(C, A, cu, [sorted(C.objs)[0]], B.name, au)                  # outside scope
        forged = dict(au, ids=list(C.objs)); 
        with self.assertRaises(PermissionError): T.export_bundle(C, A, cu, list(C.objs), B.name, forged)                      # tampered authorization
        cu.revoke(au["id"], A.name)
        with self.assertRaises(PermissionError): T.export_bundle(C, A, cu, ids, B.name, au)                                  # revoked
    def test_epoch_scope(self):
        C, A, B, inst, cu = setup(); ids = [sorted(C.objs)[-1]]; au = cu.grant(A, B.name, ids); b = T.export_bundle(C, A, cu, ids, B.name, au); cu.bump_epoch("test")
        ok, R = T.receive_bundle(b, B, inst, cu); self.assertFalse(ok)
        with self.assertRaises(PermissionError): T.export_bundle(C, A, cu, ids, B.name, au)
    def test_corruption_detected_everywhere(self):
        C, A, B, inst, cu = setup(); ids = [sorted(C.objs)[-1]]; au = cu.grant(A, B.name, ids); b = T.export_bundle(C, A, cu, ids, B.name, au)
        n = 0
        for mut in ("object", "payload", "manifest", "drop_dep", "sig", "root"):
            x = copy.deepcopy(b)
            if mut == "object": x["objects"][0]["statement"] += " "
            elif mut == "payload": h = next(iter(x["payloads"])); x["payloads"][h] += "x"
            elif mut == "manifest": k = next(iter(x["manifest"])); x["manifest"][k] = "0" * 64
            elif mut == "drop_dep": 
                if len(x["objects"]) < 2: continue
                x["objects"] = x["objects"][1:]; x["manifest"] = {o["id"]: o["content_sha256"] for o in x["objects"]}
            elif mut == "sig": x["sig"] = "0" * 64
            else: x["root"] = "1" * 64
            self.assertFalse(T.receive_bundle(x, B, inst, cu)[0], mut); n += 1
        self.assertGreaterEqual(n, 5)
    def test_custody_chain_tamper(self):
        C, A, B, inst, cu = setup(); cu.grant(A, B.name, [sorted(C.objs)[0]]); cu.log[1]["data"]["holder"] = "Mallory"; self.assertFalse(cu.verify_chain()[0])
    def test_stale_detection_and_selective_reverification(self):
        C, A, B, inst, cu = setup(60); v = verif(C); ev = {}
        for i in C.order(): ok, d = v[i](C); T.record_evidence(C, ev, i, "PASS" if ok else "FAIL", d)
        self.assertEqual(T.stale(C, ev), [])
        rev = C.reverse(); root = max(C.objs, key=lambda i: len(rev[i])); C2 = T.with_change(C, root, statement=C.objs[root]["statement"] + " ")
        st = T.stale(C2, ev); allrev = T.closure_of(C, [root]); users = {i for i in C.objs if root in T.closure_of(C, [i])}
        self.assertEqual(set(st), users); self.assertLess(len(st), len(C.objs))
        ran = T.reverify(C2, ev, verif(C2)); self.assertEqual(set(ran), users); self.assertEqual(T.stale(C2, ev), [])
if __name__ == "__main__": unittest.main()
