#!/usr/bin/env python3
"""Build a multi-programme hub from real sources.
  cli.py --ledger translation/ledger/ledger.json [--ek-package pkg.tgz] [--synthetic N] --out OUT
Public tree: public objects only.  Restricted tree: everything, bannered, noindex.
Writes OUT/PUBLICATION-MANIFEST.json (public ids, restricted count only); nothing restricted is written into OUT/public."""
import argparse, io, json, os, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adapters, core, render

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ledger"); ap.add_argument("--ek-package"); ap.add_argument("--synthetic", type=int, default=0); ap.add_argument("--out", required=True)
    a = ap.parse_args(); C = core.Corpus()
    if a.ledger:
        for o in adapters.book6_ledger(a.ledger): C.add(o)
    if a.ek_package:
        tf = tarfile.open(fileobj=io.BytesIO(open(a.ek_package, "rb").read()), mode="r:gz"); F = {m.name.split("/", 1)[1]: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
        objs, pay = adapters.ek_package(F)
        for o in objs: C.add(o, pay.get(o["id"], ()))
    if a.synthetic:
        objs, pay = adapters.synthetic(a.synthetic)
        for o in objs: C.add(o, pay[o["id"]])
    st = render.build(C, a.out, cache={})
    man = {"schema": "corpus-publication-manifest/1", "public": sorted(i for i, o in C.objs.items() if o["cls"] == "public"), "restricted_count": sum(o["cls"] == "restricted" for o in C.objs.values()),
           "roots": {k: v["root_sha256"] for k, v in st.items()}, "rule": "restricted ids are not listed; the public tree contains public objects only"}
    open(os.path.join(a.out, "PUBLICATION-MANIFEST.json"), "w").write(json.dumps(man, indent=1, sort_keys=True))
    print(json.dumps(st, indent=1))
if __name__ == "__main__": main()
