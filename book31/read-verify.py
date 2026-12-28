#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Pablo Nogueira Grossi / G6 LLC
"""
read-verify.py -- Book XXXI reading edition (index plus four readable chapters).

Checks that the readable pages exist, are well formed, link only to files that exist, name no private project (hashed
screen, not a release control), contain no quotation over 15 words and no unnegated Lean-checked claim, carry
"not legal advice", and that every number the prose takes from the frozen technical editions also appears there.
It does not check the prose is correct beyond that. --control plants a wrong number and a long quote; must exit 1.
Standard library only.
"""
import hashlib, re, sys
from html.parser import HTMLParser
from pathlib import Path
H = Path(__file__).resolve().parent
CONTROL = "--control" in sys.argv
fails = []
def ok(c, msg):
    print(("  ok   " if c else "  FAIL ") + msg)
    if not c: fails.append(msg)
PRIVATE_HASHES = set(['1b522736a9294392b1a6fb9bb012914eac0cfadf54cc57bfd06f91dcae8c5de1', 'a6541c8ce931876c9b2f6198f954e6624f5f7a165919fe55bc3d62df80f8d3e9', 'dd64642e2be56e71d55ef11c666ec426b80f44b641d27cbabc31d251e00a270f', 'de71292b22fa263f39fcc8a5816f7cd641ffc00604a8ba0463e9335452f09300', 'deb90661707704cfaba5ffeb115009fcc1015b0fa32f1042bb620690830c64b3'])
def private_hits(txt):
    t = txt.lower(); words = re.findall(r"[a-z0-9]+", t); toks = re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", t)
    cands = set(toks) | {x.replace("-", "").replace("_", "") for x in toks} | {a + " " + b for a, b in zip(words, words[1:])}
    return sorted(c for c in cands if hashlib.sha256(c.encode()).hexdigest() in PRIVATE_HASHES)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
PAGES = ["index.html", "ch01-the-languages-of-law.html", "ch02-which-word-where-when.html", "ch03-rights-and-duties.html", "ch04-splitting-an-estate.html"]
TECH = {"ch01-the-languages-of-law.html": "ch01-historical-linguistics.html", "ch02-which-word-where-when.html": "ch02-mathematical-semantics.html",
        "ch03-rights-and-duties.html": "ch03-rights-duties-powers-immunities.html", "ch04-splitting-an-estate.html": "ch04-algebra-of-inheritance.html"}
# numbers used in the prose that must also appear in the frozen technical page (or its script/ledger file)
FACTS = {
 "ch01-the-languages-of-law.html": [("1362", "ch01-historical-linguistics.html"), ("813", "ch01-historical-linguistics.html"), ("833", "ch01-historical-linguistics.html"),
     ("1268", "ch01-historical-linguistics.html"), ("1831", "ch01-historical-linguistics.html"), ("27/24", "ch01-historical-linguistics.html"), ("127/24", "ch01-historical-linguistics.html")],
 "ch02-which-word-where-when.html": [("66,711", "ch02-mathematical-semantics.html"), ("5,629", "ch02-mathematical-semantics.html"), ("300 ", "ch02-mathematical-semantics.html"), ("1,744", "ch02-mathematical-semantics.html"), ("2,000", "ch02-mathematical-semantics.html")],
 "ch03-rights-and-duties.html": [("729", "ch03-rights-duties-powers-immunities.html"), ("4,096", "ch03-rights-duties-powers-immunities.html"), ("8,748", "ch03-rights-duties-powers-immunities.html"),
     ("2,916", "ch03-rights-duties-powers-immunities.html"), ("243", "ch03-rights-duties-powers-immunities.html"), ("1913", "ch03-rights-duties-powers-immunities.html")],
 "ch04-splitting-an-estate.html": [("19,682", "ch04-algebra-of-inheritance.html"), ("50,700", "ch04-algebra-of-inheritance.html"), ("3,528", "ch04-algebra-of-inheritance.html"),
     ("1,472", "ch04-algebra-of-inheritance.html"), ("7,472", "ch04-algebra-of-inheritance.html"), ("5,000", "ch04-algebra-of-inheritance.html")],
}
def text(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
def long_quotes(txt):
    return [q for q in re.findall(r"\u201c([^\u201d]{20,})\u201d", txt) if len(q.split()) > 15]
def main():
    for pg in PAGES:
        f = H / pg
        ok(f.exists(), pg + " exists")
        if not f.exists(): continue
        s = f.read_text(encoding="utf8")
        if CONTROL and pg == "ch04-splitting-an-estate.html":
            s = s.replace("7,472", "7,473") + " \u201c" + " ".join(["word"] * 20) + "\u201d"
        p = P(); p.feed(s)
        ok(not p.st and not p.bad, pg + " tags balance")
        for u in re.findall(r'href="([^"]+)"', s):
            if u.startswith(("http", "#", "mailto")): continue
            ok((f.parent / u.split("#")[0]).resolve().exists(), pg + " -> " + u)
        t = text(s)
        ok(not private_hits(t), pg + " names no private project (hashed screen)")
        ok(not long_quotes(t), pg + " has no quotation over 15 words")
        bad = [m for m in re.finditer(r"Lean[- ](checked|verified|compiled)", t, re.I)
               if not re.search(r"\b(nothing|not|no|never|none|neither)\b", t[max(0, m.start() - 60):m.start()], re.I)]
        ok(not bad, pg + " makes no unnegated Lean-checked claim")
        ok("not legal advice" in t.lower(), pg + " says not legal advice")
        ok("\u2014" not in s.split("<h1>")[-1] if pg != "index.html" else True, pg + " body has no em dash")
        if pg in TECH:
            ok(TECH[pg] in s, pg + " links its technical edition")
            ok("How this was checked" in s, pg + " has a How this was checked section")
        for num, tp in FACTS.get(pg, []):
            tt = text((H / tp).read_text(encoding="utf8"))
            ok(num in t and num in tt, pg + " number " + num + " in prose and in " + tp)
    ch1 = text((H / "ch01-the-languages-of-law.html").read_text(encoding="utf8"))
    ok("withdrawn" in ch1 and "813 to 833" in ch1, "ch01 states the 813 to 833 range and the withdrawn 820")
    # frozen technical pages and the Lean file are unchanged in kind: they must still exist
    for n in ("ch01-historical-linguistics.html", "ch02-mathematical-semantics.html", "ch03-rights-duties-powers-immunities.html", "ch04-algebra-of-inheritance.html", "lean/L7.lean"):
        ok((H / n).exists(), n + " present")
    print("FAIL: %d" % len(fails) if fails else "all blocks hold.")
    sys.exit(1 if fails else 0)
main()
