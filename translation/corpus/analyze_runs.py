#!/usr/bin/env python3
"""Measure what a content-addressed store actually saves on a set of real run files, and test equivalence of repeats.
Usage: python3 analyze_runs.py --containers checks,skipped_unreliable,values,errors,grid --key name --out report.json run1.json run2.json ...
Reports (never assumes): raw vs store bytes, gzip of raw vs gzip of store, byte-identical reconstruction per run,
and for every label that occurs in more than one run whether the full records are identical."""
import argparse, collections, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eventstore as es

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("runs", nargs="+"); ap.add_argument("--containers", required=True); ap.add_argument("--key", default="name"); ap.add_argument("--out"); ap.add_argument("--shared", default="grid")
    a = ap.parse_args(); C = set(a.containers.split(",")); st = es.Store(); raws = {}
    for p in a.runs:
        raw = open(p, "rb").read(); n = os.path.basename(p); raws[n] = raw; st.ingest(n, raw, C)
    ver = st.verify_all(); fp = st.footprint(); raw_total = sum(len(r) for r in raws.values())
    raw_gzip = sum(len(gzip.compress(r, 9)) for r in raws.values())
    occ = collections.defaultdict(list)       # label -> [(run, content hash)]
    for n, r in st.runs.items():
        kind_items = r["refs"].get("checks")
        if kind_items:
            for h in kind_items[1]: occ[json.loads(st.blobs[h])[a.key]].append((n, h))
    rep = {l: v for l, v in occ.items() if len(v) > 1}
    identical = sum(1 for v in rep.values() if len({h for _, h in v}) == 1); differing = len(rep) - identical
    total_occ = sum(len(v) for v in occ.values()); shared_params = {}
    for n, r in st.runs.items(): shared_params[n] = es.sha(es.ser(r["shell"].get(a.shared) if a.shared in r["shell"] else r["refs"].get(a.shared)))
    out = {"runs": {n: {"bytes": st.runs[n]["bytes"], "sha256": st.runs[n]["sha256"], **ver[n]} for n in st.runs},
           "raw_bytes": raw_total, "raw_gzip_bytes": raw_gzip, **fp,
           "store_vs_raw": round(fp["store_bytes"] / raw_total, 4), "store_gzip_vs_raw_gzip": round(fp["store_gzip_bytes"] / raw_gzip, 4),
           "all_reconstructions_byte_identical": all(v["byte_identical"] for v in ver.values()),
           "label_occurrences": total_occ, "distinct_labels": len(occ), "repeated_occurrences": total_occ - len(occ),
           "labels_in_more_than_one_run": len(rep), "repeated_labels_with_identical_full_records": identical, "repeated_labels_with_differing_records": differing,
           "parameter_container_hash_per_run": shared_params, "parameters_identical_across_runs": len(set(shared_params.values())) == 1}
    print(json.dumps(out, indent=1)); 
    if a.out: json.dump(out, open(a.out, "w"), indent=1)
if __name__ == "__main__": main()
