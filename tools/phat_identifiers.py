#!/usr/bin/env python3
"""Deterministic PHAT identifier index. No semantic identity from free prose.

The existing PHAT codec owns canonical statement/object validation. For
untranslated knowledge-object mappings, register provisional provenance IDs
only; never fill their canonical rid/oid fields.
"""
from dataclasses import asdict
import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

def canonical_json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def digest(domain, value):
    return hashlib.sha256(domain.encode("ascii")+b"\0"+canonical_json(value)).hexdigest()

def mapping_index(paths, root):
    records={}
    for p in sorted(paths):
        data=json.loads(p.read_text(encoding="utf-8"))
        for o in data["objects"]:
            local=o["local_id"]
            # Keep the source scope stable; local IDs remain separate from PHAT identities.
            key=("collatz",local)
            r={"local_id":local,"record_id":digest("phat-provenance-record-v1",list(key)),
               "revision_id":digest("phat-provenance-revision-v1",o),
               "canonical_oid":None,"claimed_oid":o.get("oid"),
               "status":"provisional-provenance-only" if o.get("oid") is None else "claimed-oid-not-validated-by-index",
               "source_mapping":str(p.relative_to(root)),
               "lean_artifact_id":None,"slu_text_id":None}
            l=o.get("L") or {};s=o.get("S") or {}
            if l.get("decl") and l.get("file_sha256"):
                r["lean_artifact_id"]=digest("lean-source-declaration-v1",[l["decl"],l["file_sha256"]])
            if s.get("text") is not None:
                r["slu_text_id"]=digest("slu-verbatim-text-v1",s["text"])
            if key in records:
                if records[key]["revision_id"]!=r["revision_id"]:
                    raise ValueError(f"conflicting revisions for {local}; select latest pinned mapping explicitly")
                continue
            records[key]=r
    return [records[k] for k in sorted(records)]

def codec_index(paths, codec_root):
    if not paths: return []
    sys.path.insert(0,str(codec_root))
    from phat import ckfu, equiv
    from phat.ast import sexpr
    c=ckfu.load([str(p) for p in paths])
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"roundtrip.ckfu";p.write_text(ckfu.encode(c),encoding="utf-8")
        differences=equiv.diff(c,ckfu.load([str(p)]))
    if differences:raise ValueError(f"PHAT roundtrip mismatch: {differences}")
    # The codec owns the declared identity. The digest is a versioned snapshot,
    # not the doc-47 oid (which requires verified inter-representation certificates).
    return [{"codec_object_id":i,"contexts":list(o.ctxs),"canonical_statement":sexpr(o.canon),
             "dependencies":equiv.deps(o),"codec_snapshot_sha256":digest("phat-codec-v0.2-snapshot-v1",
              {"id":i,"contexts":list(o.ctxs),"statement":sexpr(o.canon),"dependencies":equiv.deps(o),
               "proof":o.proof,"texts":o.texts,"symbols":{d:asdict(c.reg.symbols[d]) for d in equiv.deps(o)},
               "context_graph":{x:list(c.reg.contexts[x]) for x in c.reg.visible(o.ctxs)}}),
             "status":"decoder-roundtrip-checked-not-kernel-checked"}
            for i,o in sorted(c.objects.items())]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=Path.cwd())
    ap.add_argument("--mapping",type=Path,action="append",default=[])
    ap.add_argument("--ckfu",type=Path,action="append",default=[])
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--check",action="store_true")
    a=ap.parse_args();root=a.root.resolve()
    paths=[(root/p).resolve() for p in a.mapping]
    codec=[(root/p).resolve() for p in a.ckfu]
    if not paths and not codec:ap.error("provide --mapping and/or --ckfu")
    data={"index_version":"phat-identifier-index-v1","scope":"provenance identities and native v0.2 codec validation; not canonical doc-47 OID generation",
          "mapping_records":mapping_index(paths,root),"codec_records":codec_index(codec,root/"phat/spec-v0.2")}
    output=json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+"\n";out=(root/a.out).resolve()
    if a.check:
        if not out.exists() or out.read_text(encoding="utf-8")!=output:raise SystemExit("identifier index drift; regenerate explicitly")
    else:
        out.parent.mkdir(parents=True,exist_ok=True);out.write_text(output,encoding="utf-8")
    print(f"{len(data['mapping_records'])} provenance records; {len(data['codec_records'])} codec records")

if __name__=="__main__":main()
