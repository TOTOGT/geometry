#!/usr/bin/env python3
"""Scale benchmark on SYNTHETIC objects (labelled; they state no mathematics).  python3 bench.py [--sizes 100,1000,10000] [--out report.json]
Measures: full and incremental generation, storage (shared payloads vs inline), search, dependency traversal, determinism, corruption
detection, public/restricted separation.  Timings are wall-clock on whatever machine runs it and are not portable."""
import argparse, json, os, random, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adapters, core, render

NODE_SEARCH = r"""const fs=require('fs');const t0=process.hrtime.bigint();const X=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const t1=process.hrtime.bigint();
const qs=['theorem','synthetic-1','o00042','D7','forall x','lemma','synthetic-3 computation','zzzz'];let hits=0;const t2=process.hrtime.bigint();
for(let r=0;r<50;r++)for(const q of qs){const s=q.toLowerCase();for(const x of X){if(x.s.indexOf(s)>=0)hits++}}
const t3=process.hrtime.bigint();console.log(JSON.stringify({parse_ms:Number(t1-t0)/1e6,queries:qs.length*50,total_ms:Number(t3-t2)/1e6,per_query_ms:Number(t3-t2)/1e6/(qs.length*50),hits}))"""

def build_corpus(n, mod=None):
    C = core.Corpus(); objs, pay = adapters.synthetic(n)
    for o in objs:
        if mod and o["id"] == mod[0]: o = dict(o, statement=o["statement"] + " (edited)")
        C.add(o, pay[o["id"]])
    return C

def size(d): return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs)

def run(n, work):
    R = {"objects": n, "synthetic": True}; t = time.perf_counter(); C = build_corpus(n); R["build_corpus_s"] = round(time.perf_counter() - t, 3)
    t = time.perf_counter(); P = C.problems(); R["validate_s"] = round(time.perf_counter() - t, 3); R["problems"] = len(P)
    d1 = os.path.join(work, "a%d" % n); cache = {}
    t = time.perf_counter(); st = render.build(C, d1, cache=cache); R["full_generation_s"] = round(time.perf_counter() - t, 3)
    R["pages"] = {k: v["objects"] for k, v in st.items()}; R["output_bytes"] = {k: size(os.path.join(d1, k)) for k in st}
    t = time.perf_counter(); st0 = render.build(C, d1, cache=cache); R["incremental_no_change"] = {"seconds": round(time.perf_counter() - t, 3), "rendered": sum(v["rendered"] for v in st0.values()), "skipped": sum(v["skipped"] for v in st0.values())}
    rev = C.reverse(); leaf = next(i for i in sorted(C.objs, reverse=True) if not rev[i] and C.objs[i]["cls"] == "public"); hub_ = max(C.objs, key=lambda i: len(rev[i]))
    for name, oid in (("edit_leaf", leaf), ("edit_most_used", hub_)):
        C2 = build_corpus(n, mod=(oid, 1)); t = time.perf_counter(); s2 = render.build(C2, d1, cache=cache)
        R["incremental_" + name] = {"object": oid, "direct_dependents": len(rev[oid]), "seconds": round(time.perf_counter() - t, 3), "rendered": sum(v["rendered"] for v in s2.values()), "of_pages": sum(v["objects"] for v in s2.values())}
        render.build(C, d1, cache=cache)       # restore
    d2 = os.path.join(work, "b%d" % n); st2 = render.build(C, d2, cache={})
    R["deterministic"] = all(st[k]["root_sha256"] == st2[k]["root_sha256"] for k in st)
    R["storage"] = C.storage(); R["storage"]["sharing_saves_pct"] = round(100 * (1 - R["storage"]["shared_total_bytes"] / R["storage"]["inlined_total_bytes"]), 1)
    si = os.path.join(d1, "public", "search-index.json"); R["search_index_bytes"] = os.path.getsize(si)
    try: R["search_node"] = json.loads(subprocess.run(["node", "-e", NODE_SEARCH, "x", si], capture_output=True, text=True, timeout=120).stdout)
    except Exception as e: R["search_node"] = "unavailable: %s" % e
    t = time.perf_counter(); order, ix, bits = C.closure_bits(); R["closure_all_s"] = round(time.perf_counter() - t, 3)
    rnd = random.Random(1); t = time.perf_counter(); sizes = [bin(bits[i]).count("1") for i in rnd.sample(sorted(C.objs), min(1000, n))]; R["closure_1000_sample_s"] = round(time.perf_counter() - t, 4); R["max_closure_size_sample"] = max(sizes)
    # corruption: random single byte flips / deletions, verified against the pinned root
    root = os.path.join(d1, "public"); pin = st["public"]["root_sha256"]; files = [os.path.join(r, f) for r, _, fs in os.walk(root) for f in fs]; det = 0; trials = 200
    for k in range(trials):
        f = rnd.choice(files); b = bytearray(open(f, "rb").read())
        if not b: continue
        j = rnd.randrange(len(b)); b[j] ^= 1 << rnd.randrange(8); open(f, "wb").write(bytes(b))
        if render.verify(root, pin): det += 1
        b[j] ^= 0; shutil.copyfile(os.path.join(d2, "public", os.path.relpath(f, root)), f)
    R["corruption"] = {"trials": trials, "detected": det, "with_pinned_root": True}
    # separation: nothing restricted may appear in the public tree
    restricted = [i for i, o in C.objs.items() if o["cls"] == "restricted"]; leaks = 0; blob = b""
    for r_, _, fs in os.walk(root):
        for f in fs:
            if f.endswith((".html", ".json")): blob += open(os.path.join(r_, f), "rb").read()
    for i in restricted[:300]:
        if ('"%s"' % i).encode() in blob or ("o/" + render.slug(i) + ".html").encode() in blob or C.objs[i]["statement"].encode() in blob or C.objs[i]["title"].encode() + b"<" in blob: leaks += 1
    R["public_tree_leaks_of_restricted_objects_checked_300"] = leaks
    shutil.rmtree(d1); shutil.rmtree(d2); return R

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sizes", default="100,1000,10000"); ap.add_argument("--out"); a = ap.parse_args(); work = tempfile.mkdtemp(prefix="corpusbench")
    res = [run(int(s), work) for s in a.sizes.split(",")]; shutil.rmtree(work, ignore_errors=True); print(json.dumps(res, indent=1))
    if a.out: json.dump(res, open(a.out, "w"), indent=1, sort_keys=True)
if __name__ == "__main__": main()
