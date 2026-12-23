import json,tempfile,unittest
from pathlib import Path
from phat_identifiers import digest,mapping_index
class Tests(unittest.TestCase):
    def test_order(self):
        self.assertEqual(digest("x",{"b":1,"a":2}),digest("x",{"a":2,"b":1}))
    def test_domains(self):
        self.assertNotEqual(digest("x",1),digest("y",1))
    def test_version(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=root/"a.json"
            obj={"local_id":"T1","L":{"decl":"Foo","file_sha256":"a"*64},"S":{"text":"same"},"oid":None}
            p.write_text(json.dumps({"objects":[obj]}));a=mapping_index([p],root)[0]
            self.assertIsNone(a["canonical_oid"]);self.assertEqual(a["status"],"provisional-provenance-only")
            obj["S"]["text"]="different";p.write_text(json.dumps({"objects":[obj]}));b=mapping_index([p],root)[0]
            self.assertEqual(a["record_id"],b["record_id"]);self.assertNotEqual(a["revision_id"],b["revision_id"])
            self.assertEqual(a["lean_artifact_id"],b["lean_artifact_id"]);self.assertNotEqual(a["slu_text_id"],b["slu_text_id"])
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);a=root/"a.json";b=root/"b.json"
            a.write_text(json.dumps({"objects":[{"local_id":"T1","oid":None}]}))
            b.write_text(json.dumps({"objects":[{"local_id":"T1","oid":None,"changed":True}]}))
            with self.assertRaises(ValueError):mapping_index([a,b],root)
if __name__=="__main__":unittest.main()
