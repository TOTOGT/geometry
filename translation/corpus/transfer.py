"""Simulated institutions, epoch-scoped custody and authorization, verified transfer, stale-evidence detection and dependency-aware
re-verification, all on corpus objects.  GENERIC and public-safe: it knows nothing about any research programme.

SIMULATION LABELS (do not remove).  HMAC-SHA256 with per-institution secrets stands in for digital signatures: it shows the protocol logic,
it is not public-key cryptography and not the CADASTRONAUT implementation.  The custody chain is an append-only hash chain kept in memory.
Epoch scoping follows the description in the registers (an authorization is valid for one epoch only); the actual CADASTRONAUT rules are not
reproduced here, and composition with witness-state persistence and quorum reconfiguration is an open security obligation.
No live language model takes part in any step: every check is deterministic code."""
import hashlib, hmac, json
from core import Corpus, canon, sha

class Institution:
    def __init__(self, name, secret): self.name = name; self._k = secret.encode() if isinstance(secret, str) else secret; self.simulated = True
    def sign(self, msg): return hmac.new(self._k, msg if isinstance(msg, bytes) else msg.encode(), hashlib.sha256).hexdigest()
    def check(self, msg, sig): return hmac.compare_digest(self.sign(msg), sig)

class Custody:
    """Append-only hash chain of custody events with an epoch counter."""
    def __init__(self): self.log = []; self.epoch = 1; self._add("genesis", {})
    def _add(self, kind, data):
        prev = self.log[-1]["hash"] if self.log else "0" * 64
        e = {"n": len(self.log), "kind": kind, "data": data, "epoch": self.epoch, "prev": prev}; e["hash"] = sha(canon({k: v for k, v in e.items() if k != "hash"})); self.log.append(e); return e
    def verify_chain(self):
        prev = "0" * 64
        for i, e in enumerate(self.log):
            if e["n"] != i or e["prev"] != prev or e["hash"] != sha(canon({k: v for k, v in e.items() if k != "hash"})): return False, "chain broken at entry %d" % i
            prev = e["hash"]
        return True, "ok"
    def bump_epoch(self, reason): self.epoch += 1; return self._add("epoch", {"reason": reason})
    def register(self, who, ids, root): return self._add("register", {"holder": who, "ids": sorted(ids), "root": root})
    def grant(self, grantor, grantee, ids, scope="verify"):
        a = {"grantor": grantor.name, "grantee": grantee, "ids": sorted(ids), "scope": scope, "epoch": self.epoch}; a["id"] = sha(canon(a))[:16]; a["sig"] = grantor.sign(canon({k: v for k, v in a.items() if k != "sig"}))
        self._add("grant", a); return a
    def revoke(self, auth_id, by): return self._add("revoke", {"auth": auth_id, "by": by})
    def revoked(self, auth_id): return any(e["kind"] == "revoke" and e["data"]["auth"] == auth_id for e in self.log)
    def granted(self, auth):
        return any(e["kind"] == "grant" and e["data"] == auth for e in self.log)

def closure_of(C, ids):
    out, st = set(), list(ids)
    while st:
        n = st.pop()
        if n not in out: out.add(n); st += C.objs[n]["depends"]
    return out

def export_bundle(C, sender, custody, ids, requester, auth):
    """The sender refuses unless the authorization is genuine, current-epoch, unrevoked, addressed to the requester and covers the request."""
    ok, why = authorize(custody, {sender.name: sender}, auth, requester, ids, sender.name)
    if not ok: raise PermissionError(why)
    full = sorted(closure_of(C, ids)); recs = [C.objs[i] for i in full]
    pay = {h: C.blobs[h].decode("utf-8") for i in full for h in C.objs[i]["payload_refs"]}
    man = {i: C.objs[i]["content_sha256"] for i in full}; root = sha(canon(man))
    b = {"sender": sender.name, "recipient": requester, "auth": auth, "epoch": custody.epoch, "requested": sorted(ids), "objects": recs, "payloads": pay, "manifest": man, "root": root}
    b["sig"] = sender.sign(canon({"root": root, "auth": auth["id"], "to": requester, "epoch": custody.epoch})); return b

def authorize(custody, institutions, auth, requester, ids, grantor_name):
    if auth.get("grantor") != grantor_name: return False, "authorization was not issued by the sender"
    g = institutions.get(auth.get("grantor"))
    if g is None or not g.check(canon({k: v for k, v in auth.items() if k != "sig"}), auth.get("sig", "")): return False, "authorization signature invalid"
    if not custody.granted(auth): return False, "authorization is not in the custody log"
    if custody.revoked(auth["id"]): return False, "authorization revoked"
    if auth["epoch"] != custody.epoch: return False, "authorization is for epoch %d, current epoch is %d" % (auth["epoch"], custody.epoch)
    if auth["grantee"] != requester: return False, "authorization is addressed to %s, not %s" % (auth["grantee"], requester)
    if not set(ids) <= set(auth["ids"]): return False, "request exceeds the authorized objects: %s" % sorted(set(ids) - set(auth["ids"]))[:3]
    return True, "authorized"

def receive_bundle(b, recipient, institutions, custody, verifiers=None):
    """Recipient side.  Returns (accepted, checks).  Nothing the sender claims about gates is imported; the recipient records its own results."""
    R = []; add = lambda n, ok, d="": R.append({"check": n, "ok": bool(ok), "detail": d})
    s = institutions.get(b.get("sender"))
    add("sender signature", s is not None and s.check(canon({"root": b.get("root"), "auth": b.get("auth", {}).get("id"), "to": b.get("recipient"), "epoch": b.get("epoch")}), b.get("sig", "")))
    ok, why = authorize(custody, institutions, b.get("auth", {}), recipient.name, b.get("requested", []), b.get("sender")); add("authorization", ok, why)
    add("bundle addressed to recipient and current epoch", b.get("recipient") == recipient.name and b.get("epoch") == custody.epoch, "bundle epoch %s, current %s" % (b.get("epoch"), custody.epoch))
    add("custody chain intact", *custody.verify_chain())
    man = {o["id"]: o["content_sha256"] for o in b.get("objects", [])}; add("manifest root recomputes", sha(canon(man)) == b.get("root") and man == b.get("manifest"))
    bad = [o["id"] for o in b["objects"] if sha(canon({k: v for k, v in o.items() if k != "content_sha256"})) != o["content_sha256"]]; add("every object hash recomputes (PHAT identity)", not bad, ",".join(bad[:3]))
    bp = [h for h, t in b["payloads"].items() if sha(t.encode()) != h]; add("every payload hash recomputes", not bp, ",".join(x[:12] for x in bp[:3]))
    need = {h for o in b["objects"] for h in o["payload_refs"]}; add("all referenced payloads present", need <= set(b["payloads"]))
    ids = set(man); miss = sorted({d for o in b["objects"] for d in o["depends"]} - ids); add("dependency closure complete", not miss, ",".join(miss[:3]))
    if all(r["ok"] for r in R) and verifiers:
        C = Corpus()
        for o in b["objects"]: C.objs[o["id"]] = o
        C.blobs = {h: t.encode() for h, t in b["payloads"].items()}
        for i in C.order():
            f = verifiers.get(i)
            if f: r, d = f(C); add("independent re-verification: " + i, r, d)
    return all(r["ok"] for r in R), R

# ---- stale evidence and dependency-aware re-verification
def with_change(C, oid, **fields):
    """A new corpus version in which one object differs (its content hash therefore changes)."""
    N = Corpus(); N.blobs = dict(C.blobs)
    for i, o in C.objs.items():
        o = {k: v for k, v in o.items() if k != "content_sha256"}
        if i == oid: o.update(fields)
        o["content_sha256"] = sha(canon(o)); N.objs[i] = o
    return N

def record_evidence(C, ev, i, result, detail=""):
    """Evidence for i is bound to the content hash of i and of everything it depends on, at verification time."""
    ev[i] = {"result": result, "detail": detail, "bound": {d: C.objs[d]["content_sha256"] for d in sorted(closure_of(C, [i]))}}

def stale(C, ev):
    out = []
    for i in C.order():
        e = ev.get(i)
        if e is None: continue
        if any(d not in C.objs or C.objs[d]["content_sha256"] != h for d, h in e["bound"].items()): out.append(i)
    return out

def reverify(C, ev, verifiers, only=None):
    """Re-run verifiers for stale objects (or 'only'), in dependency order; returns the list of re-run ids."""
    todo = set(only if only is not None else stale(C, ev)); ran = []
    for i in C.order():
        if i in todo and i in verifiers:
            ok, d = verifiers[i](C); record_evidence(C, ev, i, "PASS" if ok else "FAIL", d); ran.append(i)
    return ran
