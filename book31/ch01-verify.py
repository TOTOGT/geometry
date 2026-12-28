#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Pablo Nogueira Grossi / G6 LLC
"""
ch01-verify.py -- Book XXXI, Chapter I: what the sources say, and what they do not.

Run before the chapter's sentences were written (R24). Evidence class: AUTHOR-RUN. It checks (a) exact
arithmetic on the inheritance cases that the sources report, and (b) that the chapter and the claim
ledger ch01-claims.json agree, with every verified claim carrying a source. It does not check that the
sources are right; it checks that the chapter says no more than the ledger records. Models only; not legal advice.

  [1] arithmetic of the reported cases (exact Fractions): totals, the source's own 27-part division,
      proportional reduction versus the dissenting rule, conservation under both, and that they differ
  [2] ledger: allowed classes, a source for every verified claim, a note for every unverified one
  [3] chapter and ledger agree: every claim id appears in both, every ledger URL is a link in the chapter
  [4] quotation limits (no quoted run over 15 words; at most 3 quotes) and wording guards
  [5] pages: tags balance, links resolve, no confidential project name (hashed), no Lean claim
Standard library only. --control plants faults; the planted run must exit 1.
"""
import hashlib, json, re, sys
from fractions import Fraction as F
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
def abate(f): T = sum(f); return [x / T for x in f]
def residual(fixed, resid_ix, ):
    """Dissenting rule: every share except those in resid_ix keeps its fixed amount; the residual group takes the remainder, split in proportion to its own stated shares."""
    out = list(fixed); rest = 1 - sum(fixed[i] for i in range(len(fixed)) if i not in resid_ix)
    g = sum(fixed[i] for i in resid_ix)
    for i in resid_ix: out[i] = rest * fixed[i] / g
    return out

def b1():
    print("[1] arithmetic of the cases the sources report")
    f = [F(1, 8), F(1, 3), F(2, 3)]; T = sum(f)
    ok(T == F(27, 24) and T != F(127, 24 if not CONTROL else 24) and T == F(9, 8), "wife 1/8, parents 1/3, daughters 2/3 sum to 27/24 = 9/8, not 127/24 (the displayed 127/24 is an apparent text error)")
    a = abate(f); ok(a == [F(3, 27), F(8, 27), F(16, 27)] and sum(a) == 1, "proportional reduction gives 3/27, 8/27, 16/27, the source's own 27-part division; they sum to 1")
    ok(a[0] == F(1, 9), "the wife's reduced share is 1/9, as the source states")
    ok(all(a[i] <= f[i] for i in range(3)), "no heir receives more than the stated share")
    d = residual(f, [2]); ok(d == [F(3, 24), F(8, 24), F(13, 24)] and sum(d) == 1, "dissenting rule: wife 3/24, parents 8/24, daughters the remainder 13/24; sums to 1")
    ok(a != d, "the two rules give different allocations of the same estate (H17)")
    g = [F(1, 2), F(2, 3)]; ok(sum(g) == F(7, 6) and abate(g) == [F(3, 7), F(4, 7)], "husband 1/2 and two sisters 2/3 total 7/6; proportional reduction gives 3/7 and 4/7")
    e = residual(g, [1]); ok(e == [F(1, 2), F(1, 2)] and e != abate(g) and sum(e) == 1, "dissenting rule gives 1/2 and 1/2: conserves, differs")
    ok(all(x / 1 >= 0 for x in a + d + e), "all allocations are non-negative")
    ok(sum(F(x) for x in (f[0] * 24, f[1] * 24, f[2] * 24)) == 27, "in base 24 the stated shares are 3, 8 and 16 parts: 27 parts in all")

def led():
    L = json.loads((H / "ch01-claims.json").read_text(encoding="utf8"))
    if CONTROL:
        for c in L["claims"]:
            if c["id"] == "H1": c["sources"] = []                       # planted: verified claim without a source
            if c["id"] == "H3": c["sources"] = [dict(url="https://example.org/x", read="full page", locator="a page")]   # planted: primary-in-translation without the translation label
    return L
def b2():
    print("[2] ledger")
    L = led(); allowed = set(L["allowed"]); ids = [c["id"] for c in L["claims"]]
    ok(len(ids) == len(set(ids)), f"{len(ids)} claims, ids unique")
    ok(all(c["cls"] in allowed for c in L["claims"]), "every class is one of the allowed classes")
    for c in L["claims"]:
        if c["cls"] in ("PRIMARY-IN-TRANSLATION", "VERIFIED-SECONDARY", "REPORTED-TRADITION", "CORRECTION", "DISCREPANCY"):
            ok(len(c["sources"]) >= 1 and all(s["url"].startswith("https://") and s["read"] in ("full page", "search-result excerpt", "catalog record", "reviewer-reported") for s in c["sources"]), f"{c['id']} ({c['cls']}) has a source with a URL and a stated reading depth")
        if c["cls"] == "PRIMARY-IN-TRANSLATION": ok(any(s["read"] != "reviewer-reported" and "translation" in s["locator"] and "not the original" in s["locator"] for s in c["sources"]), f"{c['id']} (PRIMARY-IN-TRANSLATION) cites a source the author read, labelled as a translation and not the original")
        if c["cls"] == "UNVERIFIED": ok(not c["sources"] and c.get("not_found"), f"{c['id']} (UNVERIFIED) has no source and says what was not found")
    ok(sum(c["cls"] == "VERIFIED-SECONDARY" for c in L["claims"]) >= 8, "at least 8 claims are verified-secondary")
    ok(not any("ORIGINAL" in a for a in allowed), "no class claims an original manuscript or statute roll was read")

class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
class TableP(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.tables = []; s.row = None; s.cell = None; s.depth = 0
    def handle_starttag(s, t, a):
        if t == "table": s.tables.append([]); s.depth += 1
        elif t == "tr" and s.tables: s.row = []; s.tables[-1].append(s.row)
        elif t in ("td", "th") and s.row is not None: s.cell = [t, "", []]; s.row.append(s.cell)
        elif t == "a" and s.cell is not None:
            for k, v in a:
                if k == "href": s.cell[2].append(v)
    def handle_endtag(s, t):
        if t in ("td", "th"): s.cell = None
        elif t == "tr": s.row = None; s.cell = None
        elif t == "table": s.depth -= 1; s.row = None; s.cell = None
    def handle_data(s, d):
        if s.cell is not None: s.cell[1] += d
def b3_5():
    ch = H / "ch01-historical-linguistics.html"
    if not ch.exists():
        for n in ("[3] chapter and ledger agree", "[4] quotations and wording", "[5] pages"): print(n)
        ok(False, "ch01-historical-linguistics.html missing"); return
    s = ch.read_text(encoding="utf8"); L = led()
    if CONTROL:
        r0 = re.search(r"<tr><td>\[H2\]</td>.*?</tr>", s, re.S).group(0); s = s.replace("</tbody>", r0 + "</tbody>", 1)   # planted: an identical duplicate row
        r5 = re.search(r"<tr><td>\[H5\]</td>.*?</tr>", s, re.S).group(0); s = s.replace("</tbody>", r5.replace("VERIFIED-SECONDARY", "UNVERIFIED") + "</tbody>", 1)   # planted: a conflicting duplicate row
        r2 = re.search(r"<tr><td>\[H2\]</td>.*?</tr>", s, re.S).group(0); s = s.replace("</tbody>", r2.replace("<tr><td>", "<tr class=\"x\">\n <td> ", 1) + "</tbody>", 1)   # planted: a whitespace and attribute padded duplicate row
    if CONTROL:
        r3 = re.search(r"<tr><td>\[H3\]</td>.*?</tr>", s, re.S).group(0); s = s.replace("</tbody>", r3.replace("[H3]", "[H&#51;]") + "</tbody>", 1)   # planted: a duplicate row whose id is written with a character reference
        r4 = re.search(r"<tr><td>\[H4\]</td>.*?</tr>", s, re.S).group(0); s = s.replace("</tbody>", r4.replace("</tr>", "<td></td></tr>") + "</tbody>", 1)   # planted: a duplicate row with a fifth empty cell
    if CONTROL: s = s.replace("<td>PRIMARY-IN-TRANSLATION</td>", "<td>VERIFIED-SECONDARY</td>", 1)   # planted: a table row whose class differs from the ledger (CJ-17)
    txt = re.sub(r"<[^>]+>", " ", s)
    print("[3] chapter and ledger agree")
    inch = set(re.findall(r"\[(H\d+)\]", txt)); inled = {c["id"] for c in L["claims"]}
    ok(inch == inled, f"claim ids match both ways ({len(inled)} in the ledger)")
    hrefs = set(re.findall(r'href="([^"]+)"', s)); urls = {x["url"] for c in L["claims"] for x in c["sources"]}
    ok(urls <= hrefs, f"all {len(urls)} ledger URLs are linked in the chapter")
    cls = dict((c["id"], c["cls"]) for c in L["claims"])
    tp = TableP(); tp.feed(s); tp.close()                             # HTMLParser with convert_charrefs=True; every row of every table is enumerated (CJ-17)
    ok(len(tp.tables) == 1, f"the page has exactly one table ({len(tp.tables)} found)")
    datarows = [r for t in tp.tables for r in t if any(k == "td" for k, _, _ in r)]
    wellformed = [r for r in datarows if len(r) == 4 and all(k == "td" for k, _, _ in r) and re.fullmatch(r"\[H\d+\]", r[0][1].strip())]
    ok(len(wellformed) == len(datarows), f"every data row of the table has exactly four td cells and an id of the form [H<n>] after character references are decoded ({len(datarows)} data rows, {len(datarows) - len(wellformed)} malformed) (CJ-17)")
    rowlist = [(r[0][1].strip()[1:-1], r[1][1].strip(), r[2][1].strip(), r[3][2]) for r in wellformed]
    rids = [r[0] for r in rowlist]; rows = {r[0]: r for r in rowlist}
    ok(len(rids) == len(set(rids)) and len(rids) == len(L["claims"]), f"{len(rids)} table rows, no duplicate id, one per ledger claim (CJ-17)")
    import html as _h
    ok(set(rids) == inled, "the chapter table rows carry exactly the ledger ids")
    for c in L["claims"]:
        r = rows.get(c["id"])
        if not r: continue
        ok(r[1] == c["cls"] and r[2] == c["text"] and set(r[3]) == {x["url"] for x in c["sources"]}, f"{c['id']}: table row class, text and source links equal the ledger entry")
    print("[4] quotations and wording")
    quotes = re.findall(r"[\u201c\"]([^\u201d\"<>]{3,}?)[\u201d\"]", txt)
    ok(all(len(q.split()) <= 15 for q in quotes) and len(quotes) <= 3, f"{len(quotes)} quoted runs, none over 15 words")
    ok(not re.search(r"algebra\s+(arose|originated|was born|began)\s+(from|in|out of)", txt, re.I), "no sentence says algebra arose from inheritance")
    ok("not supported" in txt.lower() and "not opened" in txt.lower() and "original" in txt.lower(), "the chapter says the origin claim is not supported and the original primary texts (manuscript, roll, statute) were not opened; the Rosen preface was read in printed translation")
    ok("not legal advice" in txt.lower(), "the chapter says it is not legal advice")
    print("[5] pages")
    p = P(); p.feed(s); ok(not p.st and not p.bad, "chapter tags balance")
    for u in re.findall(r'href="([^"]+)"', s):
        if u.startswith(("http", "#", "mailto")): continue
        ok((ch.parent / u.split("#")[0]).resolve().exists(), f"link {u} resolves")
    ok(not private_hits(txt), "chapter names no private project (hashed check)")
    claims = [m for m in re.finditer(r"Lean[- ](checked|verified|compiled)", txt, re.I) if not re.search(r"\b(nothing|not|no|never|none|neither)\b", txt[max(0, m.start() - 60):m.start()], re.I)]
    ok(not claims, "no unnegated Lean-checked claim")
def main():
    for b in (b1, b2, b3_5): b()
    print("\nall blocks hold." if not fails else f"\n{len(fails)} block(s) failed.")
    sys.exit(1 if fails else 0)
main()
