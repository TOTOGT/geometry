#!/usr/bin/env python3
"""Structural checks on the generated site: well-formed HTML, unique ids, every relative link and anchor resolves,
every external reference is on an allow-list, every published data file matches the manifest."""
import hashlib, json, os, re, sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
VOID = {"meta", "link", "br", "hr", "img", "input", "source", "wbr", "col", "area", "base"}
ALLOW = ()   # no external resources: everything is served from this site

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack = []; s.ids = []; s.refs = []; s.errors = []
    def handle_starttag(s, t, a):
        a = dict(a)
        if "id" in a: s.ids.append(a["id"])
        for k in ("href", "src"):
            if k in a and a[k]: s.refs.append(a[k])
        if t not in VOID: s.stack.append(t)
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.stack or s.stack[-1] != t: s.errors.append("unbalanced </%s> (open: %s)" % (t, s.stack[-3:])); 
        if t in s.stack:
            while s.stack and s.stack.pop() != t: pass

EXT = {}


def check(site):
    problems = []; pages = []
    for d, _, fs in os.walk(site):
        for f in fs:
            if f.endswith(".html"): pages.append(os.path.join(d, f))
    parsed = {}
    for p in pages:
        px = P(); px.feed(open(p, encoding="utf-8").read()); parsed[p] = px
        rel = os.path.relpath(p, site)
        if px.stack: problems.append("%s: unclosed %s" % (rel, px.stack))
        problems += ["%s: %s" % (rel, e) for e in px.errors]
        dup = {i for i in px.ids if px.ids.count(i) > 1}
        if dup: problems.append("%s: duplicate ids %s" % (rel, sorted(dup)))
    for p, px in parsed.items():
        rel = os.path.relpath(p, site)
        for r in px.refs:
            u = urlparse(r)
            if u.scheme in ("http", "https"):
                if not any(u.netloc.endswith(a) for a in ALLOW): problems.append("%s: external %s not on allow-list" % (rel, r))
                continue
            if u.scheme or r.startswith("mailto:"): continue
            target = p if not u.path else os.path.normpath(os.path.join(os.path.dirname(p), unquote(u.path)))
            if not os.path.exists(target):
                if not os.path.abspath(target).startswith(os.path.abspath(site) + os.sep) and LENIENT: continue
                problems.append("%s: broken link %s" % (rel, r))
            elif u.fragment and target.endswith(".html") and target not in parsed:
                ext = EXT.get(target)
                if ext is None:
                    root = os.path.realpath(os.path.join(site, "..", ".."))
                    if os.path.commonpath([root, os.path.realpath(target)]) != root:
                        problems.append("%s: outside site tree %s" % (rel, r)); continue
                    ext = P(); ext.feed(open(target, encoding="utf-8").read()); EXT[target] = ext
                if u.fragment not in ext.ids: problems.append("%s: missing anchor %s" % (rel, r))
            elif u.fragment and target.endswith(".html") and u.fragment not in parsed.get(target, P()).ids:
                problems.append("%s: missing anchor %s" % (rel, r))
    man = json.load(open(os.path.join(site, "data", "manifest.json")))
    for k, v in man["files"].items():
        fp = os.path.join(site, "data", k)
        if not os.path.exists(fp): problems.append("manifest lists missing file " + k)
        elif hashlib.sha256(open(fp, "rb").read()).hexdigest() != v["sha256"]: problems.append("manifest hash mismatch " + k)
    for k, v in man.get("assets", {}).items():
        fp = os.path.join(site, k)
        if not os.path.exists(fp) or hashlib.sha256(open(fp, "rb").read()).hexdigest() != v["sha256"]: problems.append("asset missing or changed: " + k)
    css = [os.path.join(d, f) for d, _, fs in os.walk(site) for f in fs if f.endswith(".css")]
    for cp in css:
        for u in re.findall(r"url\(['\"]?([^)'\"]+)", open(cp, encoding="utf-8").read()):
            if u.startswith(("http", "data:")): problems.append("%s: external css url %s" % (os.path.relpath(cp, site), u))
            elif not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(cp), u.split("#")[0]))): problems.append("%s: missing %s" % (os.path.relpath(cp, site), u))
    return len(pages), problems

LENIENT = False
if __name__ == "__main__":
    site = sys.argv[1]
    LENIENT = "--lenient" in sys.argv
    n, pr = check(site)
    print("%d pages checked, %d problems" % (n, len(pr)))
    for x in pr[:40]: print(" ", x)
    sys.exit(1 if pr else 0)
