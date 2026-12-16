#!/usr/bin/env python3
"""Content-addressed event store with deterministic reconstruction (a PHAT-style experiment on real records).

A 'run' is a JSON document that holds large containers of records (lists or dicts).  The store keeps each
distinct record once, keyed by the sha256 of its key-order-preserving compact serialization, and keeps per run
only a shell (all non-container fields) plus ordered references.  Reconstruction rebuilds the run and the result
is accepted only if the rebuilt bytes hash to the original file's sha256.

Nothing is deduplicated by label or name: two records share a blob only if their full content is identical.
Whether identical content means a mathematically equivalent computation is a separate question (see analyze).
"""
import gzip, hashlib, json, os, time

def sha(b): return hashlib.sha256(b).hexdigest()
def ser(o): return json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode("utf-8")        # key order preserved
def sem(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")  # semantic id
FORMATS = [dict(indent=1), dict(indent=2), dict(indent=1, ensure_ascii=False), dict(indent=2, ensure_ascii=False), dict(), dict(separators=(",", ":"))]

class Store:
    def __init__(self): self.blobs = {}; self.runs = {}; self.sem_ids = {}
    def put(self, o):
        b = ser(o); h = sha(b)
        if h not in self.blobs: self.blobs[h] = b; self.sem_ids[h] = sha(sem(o))
        return h
    def ingest(self, name, raw, containers):
        doc = json.loads(raw); shell = {}; refs = {}
        for k, v in doc.items():
            if k in containers and isinstance(v, list): refs[k] = ["L", [self.put(x) for x in v]]
            elif k in containers and isinstance(v, dict): refs[k] = ["D", [[kk, self.put(vv)] for kk, vv in v.items()]]
            else: shell[k] = v
        fmt = next((f for f in FORMATS if json.dumps(doc, **f).encode("utf-8") == raw or (json.dumps(doc, **f) + "\n").encode("utf-8") == raw), None)
        nl = fmt is not None and (json.dumps(doc, **fmt) + "\n").encode("utf-8") == raw
        self.runs[name] = {"order": list(doc.keys()), "shell": shell, "refs": refs, "format": fmt, "trailing_newline": nl, "sha256": sha(raw), "bytes": len(raw)}
        return self.runs[name]
    def reconstruct(self, name):
        r = self.runs[name]; doc = {}
        for k in r["order"]:
            if k in r["refs"]:
                kind, items = r["refs"][k]
                doc[k] = [json.loads(self.blobs[h]) for h in items] if kind == "L" else {kk: json.loads(self.blobs[h]) for kk, h in items}
            else: doc[k] = r["shell"][k]
        if r["format"] is None: return None
        return (json.dumps(doc, **r["format"]) + ("\n" if r["trailing_newline"] else "")).encode("utf-8")
    def verify_all(self):
        out = {}
        for n, r in self.runs.items():
            t = time.perf_counter(); b = self.reconstruct(n); dt = time.perf_counter() - t
            out[n] = {"byte_identical": b is not None and sha(b) == r["sha256"], "format_found": r["format"] is not None, "seconds": round(dt, 4)}
        return out
    def footprint(self):
        blob_bytes = sum(len(b) for b in self.blobs.values())
        idx = json.dumps({n: {"order": r["order"], "shell": r["shell"], "refs": r["refs"], "format": r["format"], "trailing_newline": r["trailing_newline"], "sha256": r["sha256"]} for n, r in self.runs.items()}, separators=(",", ":")).encode()
        packed = b"".join(self.blobs[h] + b"\n" for h in sorted(self.blobs))
        return {"unique_blobs": len(self.blobs), "blob_bytes": blob_bytes, "index_bytes": len(idx), "store_bytes": blob_bytes + len(idx),
                "store_gzip_bytes": len(gzip.compress(packed, 9)) + len(gzip.compress(idx, 9))}


# ---------------------------------------------------------------- packed encoding (designed AFTER the first measurement showed that
# 64-hex references cost as much as the records themselves; reported separately from the baseline)
def _vi(n):
    out = bytearray()
    while True:
        b = n & 0x7f; n >>= 7
        if n: out.append(b | 0x80)
        else: out.append(b); return bytes(out)
def _zz(n): return (n << 1) ^ (n >> 63)
def _unvi(buf, i):
    n = 0; s = 0
    while True:
        b = buf[i]; i += 1; n |= (b & 0x7f) << s; s += 7
        if not b & 0x80: return n, i
def _unzz(n): return (n >> 1) ^ -(n & 1)

def pack(store):
    """Pack: unique blobs once in first-occurrence order; each run container becomes zigzag-varint deltas of pack positions.
    Returns (pack_bytes, index_bytes, meta).  Hashes are not stored: identity is recomputed from the blob."""
    pos = {}; order = []
    for n, r in store.runs.items():
        for k in r["order"]:
            if k in r["refs"]:
                kind, items = r["refs"][k]
                for it in (items if kind == "L" else [h for _, h in items]):
                    if it not in pos: pos[it] = len(order); order.append(it)
    packed = b"".join(_vi(len(store.blobs[h])) + store.blobs[h] for h in order)
    idx = bytearray(); meta = {}
    for n, r in store.runs.items():
        m = {"order": r["order"], "shell": r["shell"], "format": r["format"], "trailing_newline": r["trailing_newline"], "sha256": r["sha256"], "refs": {}}
        for k, (kind, items) in r["refs"].items():
            seq = items if kind == "L" else [h for _, h in items]; prev = 0; start = len(idx)
            for h in seq: idx += _vi(_zz(pos[h] - prev)); prev = pos[h]
            m["refs"][k] = {"kind": kind, "n": len(seq), "off": start, "len": len(idx) - start, "keys": None if kind == "L" else [kk for kk, _ in items]}
        meta[n] = m
    return packed, bytes(idx), meta

def unpack_run(packed, idx, meta, name):
    blobs = []; i = 0
    while i < len(packed):
        ln, i = _unvi(packed, i); blobs.append(packed[i:i + ln]); i += ln
    m = meta[name]; doc = {}
    for k in m["order"]:
        if k in m["refs"]:
            ref = m["refs"][k]; i = ref["off"]; prev = 0; seq = []
            for _ in range(ref["n"]):
                d, i = _unvi(idx, i); prev += _unzz(d); seq.append(json.loads(blobs[prev]))
            doc[k] = seq if ref["kind"] == "L" else dict(zip(ref["keys"], seq))
        else: doc[k] = m["shell"][k]
    return (json.dumps(doc, **m["format"]) + ("\n" if m["trailing_newline"] else "")).encode("utf-8")

def pack_report(store):
    packed, idx, meta = pack(store); shell = json.dumps({n: {kk: v for kk, v in m.items() if kk != "refs"} | {"refs": {k: {a: b for a, b in r.items() if a != "keys"} for k, r in m["refs"].items()}} for n, m in meta.items()}, separators=(",", ":")).encode()
    keys = json.dumps({n: {k: r["keys"] for k, r in m["refs"].items() if r["keys"]} for n, m in meta.items()}, separators=(",", ":")).encode()
    ok = {n: sha(unpack_run(packed, idx, meta, n)) == store.runs[n]["sha256"] for n in store.runs}
    raw = len(packed) + len(idx) + len(shell) + len(keys)
    gz = len(gzip.compress(packed, 9)) + len(gzip.compress(idx, 9)) + len(gzip.compress(shell, 9)) + len(gzip.compress(keys, 9))
    return {"pack_bytes": len(packed), "index_bytes": len(idx), "shell_bytes": len(shell), "dict_keys_bytes": len(keys), "total_bytes": raw, "total_gzip_bytes": gz, "all_byte_identical_from_packed_bytes_only": all(ok.values()), "per_run": ok}
