#!/usr/bin/env python3
"""Functionally equivalent conventional baseline for a family of runs in which smaller runs reuse records of the largest.

Baseline B: gzip(base run) + gzip(metadata), where metadata holds, for every other run, its shell, key order, JSON format,
container positions into the base run (delta varints) and literal records for anything not found in the base.  Rebuilding any
run requires decompressing and parsing the base.  Compared with the content-addressed packed store (eventstore.pack) on:
total bytes, one-record retrieval, complete reconstruction, and adding a new run.  Everything is verified byte-identical.
Usage: baseline_subset.py --base w12 --containers checks,skipped_unreliable,values,errors,grid --out report.json w5.json w8.json ... w12.json
"""
import argparse, gzip, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eventstore as es

def encode(base_name, raws, C):
    base = json.loads(raws[base_name]); bpos = {}
    for k in C:
        v = base.get(k)
        if isinstance(v, list): bpos[k] = {es.ser(x): i for i, x in enumerate(v)}
        elif isinstance(v, dict): bpos[k] = {es.ser(x): kk for kk, x in v.items()}
    meta = {}; idx = bytearray()
    for n, raw in raws.items():
        if n == base_name: continue
        doc = json.loads(raw); st = es.Store(); st.ingest(n, raw, set()); r0 = st.runs[n]; m = {"order": r0["order"], "shell": {}, "format": r0["format"], "nl": r0["trailing_newline"], "sha256": r0["sha256"], "cont": {}}
        for k, v in doc.items():
            if k not in C or not isinstance(v, (list, dict)): m["shell"][k] = v; continue
            items = list(v.items()) if isinstance(v, dict) else [(None, x) for x in v]; prev = 0; start = len(idx); lit = []; keys = []
            for j, (kk, x) in enumerate(items):
                p = bpos.get(k, {}).get(es.ser(x)); keys.append(kk)
                if p is None: lit.append([j, x]); idx += es._vi(0)
                else:
                    if isinstance(p, str): lit.append([j, x]); idx += es._vi(0); continue
                    idx += es._vi(es._zz(p - prev) + 1); prev = p
            m["cont"][k] = {"kind": "D" if isinstance(v, dict) else "L", "n": len(items), "off": start, "keys": keys if isinstance(v, dict) else None, "lit": lit}
        meta[n] = m
    return gzip.compress(raws[base_name], 9), gzip.compress(json.dumps(meta, separators=(",", ":")).encode(), 9) + gzip.compress(bytes(idx), 9), meta, bytes(idx)

def decode(base_gz, meta, idx, name, base_name):
    base = json.loads(gzip.decompress(base_gz)); m = meta[name]; doc = {}
    for k in m["order"]:
        if k not in m["cont"]: doc[k] = m["shell"][k]; continue
        c = m["cont"][k]; lit = {j: x for j, x in c["lit"]}; i = c["off"]; prev = 0; seq = []
        for j in range(c["n"]):
            d, i = es._unvi(idx, i)
            if j in lit: seq.append(lit[j]); continue
            prev += es._unzz(d - 1); b = base[k]; seq.append(b[prev] if isinstance(b, list) else list(b.values())[prev])
        doc[k] = seq if c["kind"] == "L" else dict(zip(c["keys"], seq))
    return (json.dumps(doc, **m["format"]) + ("\n" if m["nl"] else "")).encode("utf-8")

def timeit(f, n=5):
    best = 1e9
    for _ in range(n):
        t = time.perf_counter(); r = f(); best = min(best, time.perf_counter() - t)
    return best, r

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("runs", nargs="+"); ap.add_argument("--base", required=True); ap.add_argument("--containers", required=True); ap.add_argument("--out")
    a = ap.parse_args(); C = set(a.containers.split(",")); raws = {os.path.basename(p).split("-w")[-1].split("-")[0] and "w" + os.path.basename(p).split("-w")[-1].split("-")[0]: open(p, "rb").read() for p in a.runs}
    order = sorted(raws, key=lambda x: int(x[1:])); raws = {k: raws[k] for k in order}
    raw_total = sum(map(len, raws.values())); raw_gz = sum(len(gzip.compress(r, 9)) for r in raws.values())
    bgz, mgz, meta, idx = encode(a.base, raws, C)
    ok = {n: es.sha(decode(bgz, meta, idx, n, a.base)) == meta[n]["sha256"] for n in meta}; ok[a.base] = es.sha(gzip.decompress(bgz)) == es.sha(raws[a.base])
    # PHAT packed store, with an explicit blob offset table (uint32) so single records can be fetched without scanning
    st = es.Store()
    for n, r in raws.items(): st.ingest(n, r, C)
    packed, pidx, pmeta = es.pack(st); offs = []; i = 0
    while i < len(packed): offs.append(i); ln, j = es._unvi(packed, i); i = j + ln
    rep = es.pack_report(st); phat_total = rep["total_bytes"] + 4 * len(offs); phat_gz = rep["total_gzip_bytes"] + len(gzip.compress(b"".join(o.to_bytes(4, "little") for o in offs), 9))
    pok = rep["all_byte_identical_from_packed_bytes_only"]
    base_name = a.base; target = "w8"; k0 = 100   # fetch check number 100 of w8
    def get_conv(): doc = json.loads(gzip.decompress(bgz)); m = meta[target]; c = m["cont"]["checks"]; i = c["off"]; prev = 0
    def conv_one():
        base = json.loads(gzip.decompress(bgz)); c = meta[target]["cont"]["checks"]; i = c["off"]; prev = 0
        for j in range(k0 + 1):
            d, i = es._unvi(idx, i); prev += es._unzz(d - 1)
        return base["checks"][prev]
    def phat_one():
        ref = pmeta[target]["refs"]["checks"]; i = ref["off"]; prev = 0
        for j in range(k0 + 1):
            d, i = es._unvi(pidx, i); prev += es._unzz(d)
        o = offs[prev]; ln, s = es._unvi(packed, o); return json.loads(packed[s:s + ln])
    t1, r1 = timeit(conv_one); t2, r2 = timeit(phat_one)
    t3, _ = timeit(lambda: [decode(bgz, meta, idx, n, a.base) for n in meta] + [gzip.decompress(bgz)], 3)
    t4, _ = timeit(lambda: [es.unpack_run(packed, pidx, pmeta, n) for n in pmeta], 3)
    # adding the base run last (what happened historically): PHAT appends, baseline must re-encode everything against the new base
    small = {n: r for n, r in raws.items() if n != a.base}; sbase = max(small, key=lambda x: int(x[1:]))
    st4 = es.Store()
    for n, r in small.items(): st4.ingest(n, r, C)
    p4, i4, m4 = es.pack(st4); appended = packed[:len(p4)] == p4
    b4gz, m4gz, _, _ = encode(sbase, small, C)
    out = {"runs": {n: len(r) for n, r in raws.items()}, "raw_bytes": raw_total, "raw_gzip_bytes": raw_gz, "gzip_base_alone_bytes": len(bgz),
           "conventional_total_bytes": len(bgz) + len(mgz), "conventional_vs_raw": round((len(bgz) + len(mgz)) / raw_total, 4), "conventional_all_byte_identical": all(ok.values()),
           "phat_packed_total_bytes_with_offsets": phat_total, "phat_packed_gzip_bytes": phat_gz, "phat_vs_raw": round(phat_total / raw_total, 4), "phat_all_byte_identical": pok,
           "retrieve_one_record_seconds": {"conventional": round(t1, 5), "phat": round(t2, 5), "same_record": r1 == r2},
           "reconstruct_all_runs_seconds": {"conventional": round(t3, 5), "phat": round(t4, 5)},
           "add_largest_run_last": {"phat_prefix_unchanged_bytes_appended": len(packed) - len(p4) if appended else None, "phat_prefix_preserved": appended,
                                    "conventional_bytes_rewritten": len(bgz) + len(mgz), "conventional_prior_total": len(b4gz) + len(m4gz)}}
    print(json.dumps(out, indent=1))
    if a.out: json.dump(out, open(a.out, "w"), indent=1, sort_keys=True)
if __name__ == "__main__": main()
