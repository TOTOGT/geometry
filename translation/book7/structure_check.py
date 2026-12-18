#!/usr/bin/env python3
"""Shared structural check for Book VII chapters that have no chapter-specific verify script.
It checks what can be checked mechanically without knowing the mathematics: well-formed markup, links and anchors, balanced math delimiters,
and that every Lean file the page names exists, is tracked, and contains no `sorry`.  It also lists sentences that use verification vocabulary
so that a person can compare them with the evidence.  PASS here means the page is intact.  It does not mean any mathematics on it was checked.
  python3 structure_check.py --repo CHECKOUT --out DIR [--only stem ...]"""
import argparse, hashlib, html, json, os, re, subprocess, sys
from html.parser import HTMLParser
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "path", "circle", "rect", "line", "polyline", "polygon", "stop", "use", "ellipse"}
LAXCLOSE = {"p", "li", "dt", "dd", "tr", "td", "th", "thead", "tbody", "option", "body", "html", "head"}
VOCAB = re.compile(r"\b(proved|proves|proof|verified|machine-checked|kernel[- ]checked|lean[- ]checked|certified|established|confirmed)\b", re.I)
HEDGE = re.compile(r"\b(not|no|never|neither|without|unverified|pending|open|wanted|cannot|does not|did not|is not|isn't)\b", re.I)

class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.stack = []; s.errors = []; s.ids = set(); s.links = []; s.h1 = 0; s.title = ""; s._t = False; s.text = []; s.skip = 0
    def handle_starttag(s, t, a):
        a = dict(a)
        if "id" in a: s.ids.add(a["id"])
        if t == "h1": s.h1 += 1
        if t == "title": s._t = True
        for k in ("href", "src"):
            if a.get(k): s.links.append(a[k])
        if t in ("script", "style"): s.skip += 1
        if t not in VOID: s.stack.append(t)
    def handle_startendtag(s, t, a): 
        a = dict(a)
        if "id" in a: s.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k): s.links.append(a[k])
    def handle_endtag(s, t):
        if t in ("script", "style"): s.skip = max(0, s.skip - 1)
        if t == "title": s._t = False
        if t in VOID: return
        if t in s.stack:
            while s.stack and s.stack[-1] != t:
                x = s.stack.pop()
                if x not in LAXCLOSE: s.errors.append("unclosed <%s> before </%s>" % (x, t))
            s.stack.pop()
        else: s.errors.append("stray </%s>" % t)
    def handle_data(s, d):
        if s._t: s.title += d
        if not s.skip: s.text.append(d)

def strip_comments(s): return re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", s, flags=re.S))

def check(repo, rel, tracked, ids_cache):
    path = os.path.join(repo, rel); raw = open(path, "rb").read(); txt = raw.decode("utf-8", "replace"); d = os.path.dirname(path)
    p = P(); p.feed(txt); p.close(); issues = []; info = {}; root = os.path.abspath(repo)
    for e in p.errors[:6]: issues.append("markup: " + e)
    if not p.title.strip(): issues.append("no <title>")
    info["h1"] = p.h1
    bad = []
    for l in p.links:
        if re.match(r"^(https?:|mailto:|tel:|javascript:|data:|//)", l): continue
        f, _, frag = l.partition("#"); f = f.split("?")[0]
        if f.startswith("/geometry/"): tgt = os.path.join(root, f[len("/geometry/"):])
        elif f.startswith("/"): bad.append(l); continue
        else: tgt = os.path.normpath(os.path.join(d, f)) if f else path
        if f and not os.path.abspath(tgt).startswith(root + os.sep): info.setdefault("links_outside_repo", []).append(l); continue
        if f and not os.path.exists(tgt): bad.append(l); continue
        if frag and tgt.endswith(".html"):
            if tgt not in ids_cache:
                q = P(); q.feed(open(tgt, encoding="utf-8", errors="replace").read()); ids_cache[tgt] = q.ids
            if frag not in ids_cache[tgt] and frag != "top": bad.append(l)
    if bad: issues.append("%d broken link(s): %s" % (len(bad), ", ".join(sorted(set(bad))[:4])))
    body = re.sub(r"(?s)<(script|style).*?</\1>", "", txt); body = re.sub(r"<[^>]+>", " ", body)
    if body.count("$$") % 2: issues.append("odd number of $$ delimiters")
    if body.count("\\(") != body.count("\\)"): issues.append("unbalanced \\( \\)")
    if body.count("\\[") != body.count("\\]"): issues.append("unbalanced \\[ \\]")
    plain0 = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", txt)))).replace("\\_", "_")
    lean = sorted({m.group(1).lstrip("/") for m in re.finditer(r"(?<![\w/.:-]{3})((?:[\w\-]+/)*[\w\-]+\.lean)\b", plain0) if "github.com" not in plain0[max(0, m.start() - 60):m.start()] and not m.group(1).startswith("FILE")}); res = []
    NEG = re.compile(r"(n[aã]o existe|does not exist|not held|not in (this|the) repo|n[aã]o est[aá]|retirad|withdrawn|no longer|not supplied|wanted|not included|missing|absent|n[aã]o foi|n[aã]o h[aá])", re.I)
    for l in lean:
        cands = [t for t in tracked if t == l or t.endswith("/" + l)]
        if not cands:
            win = " ".join(plain0[max(0, m.start() - 260):m.end() + 260] for m in re.finditer(re.escape(l), plain0))
            res.append({"file": l, "found": False, "declared_absent": bool(NEG.search(win))}); continue
        t = cands[0]; src = open(os.path.join(repo, t), encoding="utf-8", errors="replace").read(); sorry = len(re.findall(r"\bsorry\b", strip_comments(src)))
        res.append({"file": l, "found": True, "path": t, "sha256": hashlib.sha256(src.encode()).hexdigest(), "sorry": sorry, "print_axioms": "#print axioms" in src})
        if sorry: issues.append("%s contains sorry" % t)
    for x in res:
        if not x["found"] and not x["declared_absent"]: issues.append("names a Lean file that is not in the repository and does not say so: %s" % x["file"])
    plain = html.unescape(re.sub(r"\s+", " ", body)); sents = [s for s in re.split(r"(?<=[.!?])\s+", plain) if 4 < len(s.split()) < 80]
    review = [s[:240] for s in sents if VOCAB.search(s) and not HEDGE.search(s)]
    info.update(links=len(p.links), lean=res, verification_sentences_without_hedge=len(review), sample=review[:3], words=len(plain.split()))
    return {"status": "FAIL" if issues else "PASS", "issues": issues, "info": info, "page_sha256": hashlib.sha256(raw).hexdigest()}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True); ap.add_argument("--only", nargs="*"); a = ap.parse_args()
    tracked = subprocess.run(["git", "-C", a.repo, "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n"); b7 = os.path.join(a.repo, "book7")
    stems = a.only or sorted(f[:-5] for f in os.listdir(b7) if f.endswith(".html") and not os.path.exists(os.path.join(b7, f[:-5] + "-verify.py")))
    os.makedirs(os.path.join(a.out, "data", "structure"), exist_ok=True); cache = {}; out = {}
    for s in stems: out[s] = check(a.repo, "book7/%s.html" % s, set(tracked), cache)
    json.dump({"note": "Structural check only. PASS means the page is intact, its links and named Lean files resolve and contain no sorry. It does not check any mathematics.", "results": out}, open(os.path.join(a.out, "data", "structure.json"), "w"), indent=1, ensure_ascii=False)
    c = {}; [c.__setitem__(v["status"], c.get(v["status"], 0) + 1) for v in out.values()]; print(len(out), c)
    for s, v in out.items():
        if v["issues"]: print(s, v["issues"][:3])
main()
