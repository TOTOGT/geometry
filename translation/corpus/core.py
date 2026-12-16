"""Corpus core: one object model for every research programme (mathematical objects, computational events, proof receipts,
reviews, engineering parameters, authorization records), a content-addressed payload store, dependency graph and validation.

Design rules (from the founder's directives):
  * five gates are kept separate and never merged into one score: source, phat, slu, lean, review
  * 'review' can be 'ok' only through a recorded review by a reviewer other than the translator
  * a candidate correspondence is never reported as verified equivalence
  * every object is public or restricted; restricted material can never be rendered into the public tree
  * identity is by content hash, not by label; labels are display only
"""
import gzip, hashlib, json

GATES = ("source", "phat", "slu", "lean", "review")
GSTATE = ("ok", "part", "miss", "fail")
KINDS = ("requirement", "definition", "theorem", "lemma", "computation", "event", "receipt", "review", "parameter", "authorization", "inventory")
CLASSES = ("public", "restricted")

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

class Corpus:
    def __init__(self): self.objs = {}; self.blobs = {}
    # -- payload store: identical bytes stored once, referenced by hash
    def blob(self, data):
        if isinstance(data, str): data = data.encode("utf-8")
        h = sha(data); self.blobs.setdefault(h, data); return h
    def add(self, o, payloads=()):
        o = dict(o); o["payload_refs"] = sorted({self.blob(p) for p in payloads}) if payloads else o.get("payload_refs", [])
        o.setdefault("depends", []); o.setdefault("synthetic", False); o.setdefault("reviews", []); o.setdefault("negative", False)
        o.pop("content_sha256", None); o["content_sha256"] = sha(canon(o))
        if o["id"] in self.objs: raise ValueError("duplicate id " + o["id"])
        self.objs[o["id"]] = o; return o["id"]
    # -- graph
    def order(self):
        """Topological order (dependencies first); raises on cycles or dangling dependencies."""
        seen, out, st = set(), [], {}
        for root in sorted(self.objs):
            stack = [(root, iter(sorted(self.objs[root]["depends"])))]
            if root in seen: continue
            st[root] = 1
            while stack:
                n, it = stack[-1]
                for d in it:
                    if d not in self.objs: raise ValueError("dangling dependency %s -> %s" % (n, d))
                    if st.get(d) == 1: raise ValueError("dependency cycle through " + d)
                    if d not in seen and d not in st:
                        st[d] = 1; stack.append((d, iter(sorted(self.objs[d]["depends"])))); break
                else:
                    stack.pop(); st[n] = 2; seen.add(n); out.append(n)
        return out
    def reverse(self):
        r = {i: [] for i in self.objs}
        for i, o in self.objs.items():
            for d in o["depends"]: r[d].append(i)
        for v in r.values(): v.sort()
        return r
    def closure_bits(self):
        """Transitive dependency sets as Python-int bitsets, computed once for the whole DAG."""
        order = self.order(); ix = {n: k for k, n in enumerate(order)}; bits = {}
        for n in order:
            b = 0
            for d in self.objs[n]["depends"]: b |= bits[d] | (1 << ix[d])
            bits[n] = b
        return order, ix, bits
    def closure(self, i):
        order, ix, bits = self.closure_bits(); b = bits[i]; return [n for n in order if b >> ix[n] & 1]
    # -- validation: returns a list of problems (empty = consistent)
    def problems(self):
        P = []
        for i, o in sorted(self.objs.items()):
            if o.get("cls") not in CLASSES: P.append((i, "class must be public or restricted"))
            if o.get("kind") not in KINDS: P.append((i, "unknown kind %r" % o.get("kind")))
            g = o.get("gates", {})
            if tuple(sorted(g)) != tuple(sorted(GATES)): P.append((i, "gates must be exactly %s" % ",".join(GATES)))
            for k, v in g.items():
                if v not in GSTATE: P.append((i, "gate %s has invalid state %r" % (k, v)))
            if g.get("review") == "ok" and not [r for r in o["reviews"] if r.get("reviewer") and r.get("reviewer") != o.get("translator") and r.get("digest") == o["content_sha256"][:16]]:
                P.append((i, "review gate ok without a recorded independent review bound to this content"))
            if g.get("slu") == "ok" and o.get("correspondence") == "candidate": P.append((i, "candidate correspondence reported as verified"))
            if not o.get("synthetic") and o.get("program", "").startswith("synthetic"): P.append((i, "synthetic program not flagged synthetic"))
            if o.get("content_sha256") != sha(canon({k: v for k, v in o.items() if k != "content_sha256"})): P.append((i, "content hash does not match"))
            for h in o.get("payload_refs", []):
                if h not in self.blobs: P.append((i, "missing payload " + h[:12]))
                elif sha(self.blobs[h]) != h: P.append((i, "corrupted payload " + h[:12]))
        try: self.order()
        except ValueError as e: P.append(("-", str(e)))
        return P
    def overall(self, i):
        g = self.objs[i]["gates"]
        if "fail" in g.values(): return "fail"
        return "ok" if all(v == "ok" for v in g.values()) else ("miss" if all(v == "miss" for v in g.values()) else "part")
    # -- storage accounting: shared payloads vs inline copies
    def storage(self):
        recs = sum(len(canon(o)) for o in self.objs.values()); shared = sum(len(b) for b in self.blobs.values())
        inline = sum(len(self.blobs[h]) for o in self.objs.values() for h in o["payload_refs"])
        refs = sum(len(o["payload_refs"]) for o in self.objs.values())
        return {"objects": len(self.objs), "record_bytes": recs, "payload_unique_bytes": shared, "payload_blobs": len(self.blobs), "payload_references": refs,
                "payload_if_inlined_bytes": inline, "shared_total_bytes": recs + shared, "inlined_total_bytes": recs + inline,
                "shared_gzip_bytes": len(gzip.compress(b"".join(canon(o) for _, o in sorted(self.objs.items())) + b"".join(self.blobs[h] for h in sorted(self.blobs)), 6)),
                "inlined_gzip_bytes": len(gzip.compress(b"".join(canon(o) + b"".join(self.blobs[h] for h in o["payload_refs"]) for _, o in sorted(self.objs.items())), 6))}
