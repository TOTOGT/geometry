import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import eventstore as es

def synth(n, off=0, indent=1):   # SYNTHETIC records, not research data
    d = {"W": n, "checks": [{"name": "s%d" % (i + off), "resid": i * 1e-12, "ok": True} for i in range(n)], "values": {"s%d" % i: i / 7 for i in range(n)}, "seconds": 1.5}
    return (json.dumps(d, indent=indent)).encode()

class T(unittest.TestCase):
    C = {"checks", "values"}
    def test_roundtrip_byte_identical(self):
        st = es.Store(); raws = {"a": synth(20), "b": synth(50), "c": synth(30, 0, 2)}
        for k, v in raws.items(): st.ingest(k, v, self.C)
        for k, v in raws.items(): self.assertEqual(st.reconstruct(k), v)
        p, i, m = es.pack(st)
        for k, v in raws.items(): self.assertEqual(es.unpack_run(p, i, m, k), v)
    def test_shared_records_stored_once(self):
        st = es.Store(); st.ingest("a", synth(20), self.C); st.ingest("b", synth(50), self.C)
        self.assertEqual(len(st.blobs), 50 + 50)       # 50 checks + 50 values; the 20-record run adds nothing
    def test_same_label_different_content_not_merged(self):
        a = json.loads(synth(5)); b = json.loads(synth(5)); b["checks"][2]["resid"] = 9.9
        st = es.Store(); st.ingest("a", json.dumps(a, indent=1).encode(), self.C); st.ingest("b", json.dumps(b, indent=1).encode(), self.C)
        self.assertEqual(len(st.blobs), 5 + 5 + 1)
        self.assertEqual(st.reconstruct("b"), json.dumps(b, indent=1).encode())
    def test_corrupted_blob_detected(self):
        st = es.Store(); raw = synth(10); st.ingest("a", raw, self.C)
        p, i, m = es.pack(st); bad = bytearray(p); bad[20] ^= 1
        try: out = es.unpack_run(bytes(bad), i, m, "a")
        except Exception: return
        self.assertNotEqual(es.sha(out), m["a"]["sha256"])
    def test_corrupted_index_detected(self):
        st = es.Store(); raw = synth(10); st.ingest("a", raw, self.C)
        p, i, m = es.pack(st); bad = bytearray(i); bad[3] ^= 1
        try: out = es.unpack_run(p, bytes(bad), m, "a")
        except Exception: return
        self.assertNotEqual(es.sha(out), m["a"]["sha256"])
    def test_unknown_format_is_reported_not_faked(self):
        raw = b'{"W": 1,   "checks": [{"name":"x"}],"values":{}}'
        st = es.Store(); st.ingest("a", raw, self.C)
        self.assertIsNone(st.reconstruct("a")); self.assertFalse(st.verify_all()["a"]["format_found"])
if __name__ == "__main__": unittest.main()
