"""Adapters turn a research programme's native records into corpus objects.  One adapter per source format, not per book."""
import hashlib, json, os, random, re

from core import sha

def book6_ledger(ledger_path, receipts_ok=True):
    """Book VI translation ledger (public).  Gate states here are derived from the ledger's evidence fields (resolved source excerpt hash, PHAT record hash,
    stored kernel-check receipt).  They are a coarse summary; the full recomputed gates G1-G5 live on the Book VI pages (gen_site.py).
    A stored receipt is not a live run, SLU stays 'part' (candidate correspondence), and review stays 'miss' until a review is recorded."""
    L = json.load(open(ledger_path, encoding="utf-8")); out = []
    for u in L["units"]:
        lean = u.get("lean", {}); has_rec = bool((lean.get("receipt") or {}).get("file"))
        src = u.get("source") or {}
        g = {"source": "ok" if src.get("resolved") and src.get("excerpt_sha256") else "miss",
             "phat": "ok" if (u.get("phat") or {}).get("record_sha256") else "miss",
             "slu": "part" if u.get("slu") else "miss",
             "lean": ("ok" if has_rec and lean.get("status") == "KERNEL_CHECKED" else "part") if lean.get("file") else "miss",
             "review": "miss"}
        out.append(dict(id="book6:" + u["id"].split("b6.", 1)[-1], program="book6", kind="theorem" if lean.get("decl") else "definition", cls="public", title=u["id"],
                        statement=str(u.get("math", ""))[:400], slu=str(u.get("slu", ""))[:400], gates=g, depends=["book6:" + d.split("b6.", 1)[-1] for d in u.get("depends", [])],
                        translator="Sonnet 5.5", correspondence="candidate", negative=bool(re.match(r"theorem \w+ : ¬", str(lean.get("statement", ""))))))
    ids = {o["id"] for o in out}
    for o in out: o["depends"] = [d for d in o["depends"] if d in ids]
    return out

def ek_package(F):
    """E-K package (restricted): gated Lean modules and MZV computational objects/events.  F maps package paths to bytes."""
    out = []; pay = {}
    gmap = [l.split("|") for l in F["tools/gate_map.txt"].decode().splitlines() if l.strip()]
    for stem, src, tr in gmap:
        src = src[2:] if src.startswith("./") else src; tr = tr[2:] if tr.startswith("./") else tr; t = F["transcripts/" + tr].decode()
        summ = re.search(r"AXAUDIT summary module=\S+ declarations=(\d+) bad=(\d+)", t)
        oid = "ek:lean:" + stem.replace("/", "_")
        out.append(dict(id=oid, program="ek", kind="receipt", cls="restricted", title=stem, statement="Lean module %s (%s declarations, %s bad), author-run gate transcript" % (stem, summ.group(1), summ.group(2)),
                        gates={"source": "ok", "phat": "miss", "slu": "miss", "lean": "ok" if "GATE PASS" in t and summ.group(2) == "0" else "fail", "review": "miss"}, translator="author", correspondence="none"))
        pay[oid] = [F["lean/" + src]]
    return out, pay

def synthetic(n, programs=4, seed=7, fanin=3, shared_defs=20, public_fraction=0.7):
    """SYNTHETIC objects for scale benchmarks.  Every object carries synthetic=True and the program name starts with 'synthetic'.
    Statements are pseudo-Lean text; 'shared_defs' definitions are reused by many theorems, to exercise payload sharing."""
    rnd = random.Random(seed); objs = []; pay = {}; defs = []
    for k in range(shared_defs):
        body = "def D%d (x : Nat) : Nat := " % k + " + ".join("x * %d" % (j + k) for j in range(40)) + "\n"
        defs.append(body)
    for i in range(n):
        prog = "synthetic-%d" % (i % programs); oid = "%s:o%05d" % (prog, i); pub = rnd.random() < public_fraction
        deps = sorted({"%s:o%05d" % ("synthetic-%d" % (j % programs), j) for j in rnd.sample(range(max(0, i - 200), i), min(i, rnd.randint(0, fanin)))}) if i else []
        g = {"source": rnd.choice(["ok", "ok", "part", "miss"]), "phat": rnd.choice(["ok", "ok", "miss"]), "slu": rnd.choice(["part", "part", "miss"]), "lean": rnd.choice(["ok", "ok", "part", "miss"]), "review": "miss"}
        objs.append(dict(id=oid, program=prog, kind=rnd.choice(["theorem", "lemma", "definition", "computation"]), cls="public" if pub else "restricted", title="synthetic object %d" % i,
                         statement="theorem T%d : forall x, D%d x >= %d" % (i, i % shared_defs, i), slu="For every x the synthetic quantity %d exceeds %d (synthetic)." % (i % shared_defs, i),
                         gates=g, depends=deps, synthetic=True, translator="synthetic", correspondence="candidate"))
        pay[oid] = [defs[i % shared_defs], "theorem T%d : forall x, D%d x >= %d := by decide\n" % (i, i % shared_defs, i)]
    return objs, pay
