#!/usr/bin/env python3
"""
omega_inventory.py -- a reproducible inventory of Book Omega.

WHY THIS EXISTS
---------------
The Omega index panel quotes "48 chapters", "72,138 words of chapter prose",
"1,177 median chapter" and "1.09M words across the corpus". A figure on a page
is a claim about a moment. This script recomputes every one of them from the
files and says exactly what it counted, so the panel can be checked, and so a
number that cannot be reproduced can be removed instead of repeated.

DEFINITIONS (what is counted)
-----------------------------
  word        visible prose as defined in tools/wordcount_scan.py: <script>,
              <style>, <nav>, <footer>, comments stripped; <main> if present,
              else <body>. Redirect stubs (meta refresh) are not read.
  BOOK OMEGA  the directory omega/ .
    index       omega/omega-point-index.html
    chapter     omega/ch-*.html           <- the unit "chapter" everywhere below
    other page  every other omega/*.html (hubs, triptych, indexes, etc.)
  WHOLE OPUS  every counted .html in the repository (wordcount_scan.py's own
              SKIP list applies: _archive/, _to_delete/, .lake/, node_modules/).
              This is what the panel calls "the corpus". It is NOT Book Omega.
  Gallery entry   one <div class="gallery-card ..."> on the index page.
  listed chapter  a chapter file that some index page links to by href.
  unfinished      a chapter whose visible text contains an unfinished-work
              marker (see MARKERS). This is a HEURISTIC that produces a list
              for a human to read; it is not a verdict. A chapter that quotes
              the phrase "in progress" about some other work is listed too.
              Nothing is called "completed" by this script; it reports
              "no marker found", which is a weaker statement.

Usage
-----
    python3 tools/omega_inventory.py                  # current tree
    python3 tools/omega_inventory.py --snapshot 622d5484   # a past commit
    python3 tools/omega_inventory.py --json out.json
    python3 tools/omega_inventory.py --check-panel    # compare the index panel
    python3 tools/omega_inventory.py --self-test

--check-panel exits 1 when a figure printed on omega-point-index.html differs
from the recomputed one, and 2 when nothing could be read.
"""

import argparse, glob, html as _html, json, os, re, statistics, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wordcount_scan as wc  # noqa: E402

ROOT = os.path.dirname(HERE)
INDEX = "omega/omega-point-index.html"

MARKERS = [
    r"chapter in progress", r"\bin progress\b", r"\bforthcoming\b", r"coming soon",
    r"under construction", r"\bnot yet written\b", r"\bto be written\b",
    r"\bplaceholder\b", r"\bTODO\b", r"\bstub\b", r"work in progress",
]
MARK_RE = re.compile("|".join(MARKERS), re.I)


def visible_text(src):
    src = re.sub(r"<!--.*?-->", " ", src, flags=re.S)
    src = re.sub(r"<(script|style|nav|footer)\b.*?</\1>", " ", src, flags=re.S | re.I)
    m = re.search(r"<main\b[^>]*>(.*?)</main>", src, flags=re.S | re.I)
    if m:
        src = m.group(1)
    else:
        b = re.search(r"<body\b[^>]*>(.*?)</body>", src, flags=re.S | re.I)
        src = b.group(1) if b else src
    return _html.unescape(re.sub(r"<[^>]+>", " ", src))


def read(root, rel):
    return open(os.path.join(root, rel), encoding="utf-8", errors="replace").read()


def inventory(root):
    rows = wc.scan(root)
    if not rows:
        raise SystemExit("::error::read 0 documents; check --root / --snapshot")
    whole = {"words": sum(r["words"] for r in rows), "pages": len(rows)}
    om = [r for r in rows if r["file"].startswith("omega/")]
    idx = [r for r in om if r["file"] == INDEX]
    chap = [r for r in om if re.fullmatch(r"omega/ch-[^/]+\.html", r["file"])]
    other = [r for r in om if r not in chap and r not in idx]

    def stats(rs):
        w = sorted(r["words"] for r in rs)
        if not w:
            return {"count": 0}
        lo = min(rs, key=lambda r: r["words"])
        hi = max(rs, key=lambda r: r["words"])
        return {"count": len(rs), "words": sum(w), "median": statistics.median(w),
                "shortest": [lo["file"], lo["words"]], "longest": [hi["file"], hi["words"]]}

    out = {"whole_opus": whole, "omega_all_pages": stats(om), "omega_index": stats(idx),
           "omega_chapters": stats(chap), "omega_other_pages": stats(other)}

    # Gallery and links, from the index page
    gallery, linked = 0, set()
    if idx:
        s = read(root, INDEX)
        gallery = len(re.findall(r'<div class="gallery-card\b', s))
        for h in re.findall(r'href="([^"#]+\.html)(?:#[^"]*)?"', s):
            if "/" not in h and h.startswith("ch-"):
                linked.add("omega/" + h)
    chfiles = {r["file"] for r in chap}
    out["gallery_entries"] = gallery
    out["chapters_linked_from_index"] = len(chfiles & linked)
    out["chapters_not_linked_from_index"] = sorted(chfiles - linked)
    out["index_links_to_missing_chapters"] = sorted(
        l for l in linked if not os.path.exists(os.path.join(root, l)))

    marked = []
    for r in chap:
        txt = visible_text(read(root, r["file"]))
        hits = sorted({m.group(0).lower() for m in MARK_RE.finditer(txt)})
        if hits:
            marked.append({"file": r["file"], "words": r["words"], "markers": hits})
    out["chapters_with_unfinished_marker"] = marked
    out["chapters_without_marker"] = len(chap) - len(marked)
    return out


def panel_figures(root):
    """Figures printed in the 'Scale of the volume' panel, or {} if absent."""
    if not os.path.exists(os.path.join(root, INDEX)):
        return {}
    s = read(root, INDEX)
    m = re.search(r"Scale of the volume.*?(?=</div>\s*</div>\s*<p|\Z)", s, flags=re.S)
    blk = m.group(0) if m else s
    got = {}
    for num, label in re.findall(r">([0-9][0-9,.]*[MK]?)</div><div[^>]*>([^<]+)</div>", blk):
        got[label.strip().lower()] = num
    sh = re.search(r"Shortest chapter ([\d,]+) words \(([^)]+)\), longest ([\d,]+) \(([^)]+)\)", s)
    if sh:
        got["shortest"] = sh.group(1)
        got["longest"] = sh.group(3)
    g = re.search(r"<h3[^>]*>(\d+) Entries</h3>", s)
    if g:
        got["gallery entries"] = g.group(1)
    return got


def check_panel(root, inv):
    p = panel_figures(root)
    want = {
        "words of chapter prose": inv["omega_chapters"].get("words"),
        "chapters": inv["omega_chapters"].get("count"),
        "median chapter": inv["omega_chapters"].get("median"),
        "shortest": inv["omega_chapters"].get("shortest", [0, None])[1],
        "longest": inv["omega_chapters"].get("longest", [0, None])[1],
        "gallery entries": inv["gallery_entries"],
    }
    bad = 0
    print("index panel vs recomputed (scope: omega/ch-*.html, i.e. chapters)")
    for k, v in want.items():
        shown = p.get(k)
        if shown is None:
            print("  %-26s not printed" % k)
            continue
        norm = int(float(str(shown).replace(",", "")))
        ok = norm == int(v)
        bad += not ok
        print("  %-26s panel %-8s recomputed %-8s %s" % (k, shown, format(int(v), ","), "ok" if ok else "** DIFFERS **"))
    if "words across the corpus" in p:
        sh = p["words across the corpus"]
        val = float(sh.rstrip("MK")) * (1e6 if sh.endswith("M") else 1e3 if sh.endswith("K") else 1)
        cur = inv["whole_opus"]["words"]
        ok = abs(val - cur) / cur < 0.005
        bad += not ok
        print("  %-26s panel %-8s recomputed %-8s %s  (scope: whole Opus, not Book Omega)"
              % ("words across the corpus", sh, format(cur, ","), "ok" if ok else "** DIFFERS **"))
    return 1 if bad else 0


def report(inv):
    c, a, o, w = inv["omega_chapters"], inv["omega_all_pages"], inv["omega_other_pages"], inv["whole_opus"]
    print("BOOK OMEGA (directory omega/)")
    print("  all pages              %4d pages  %9s words" % (a["count"], format(a["words"], ",")))
    print("    index                %4d" % inv["omega_index"]["count"])
    print("    chapters ch-*.html   %4d pages  %9s words  median %s" % (c["count"], format(c["words"], ","), format(int(c["median"]), ",")))
    print("      shortest           %s (%s words)" % tuple(c["shortest"]))
    print("      longest            %s (%s words)" % tuple(c["longest"]))
    print("    other pages          %4d pages  %9s words" % (o["count"], format(o["words"], ",")))
    print("  Gallery entries on the index page : %d" % inv["gallery_entries"])
    print("  chapters linked from the index    : %d of %d" % (inv["chapters_linked_from_index"], c["count"]))
    for f in inv["chapters_not_linked_from_index"]:
        print("    not linked from the index: " + f)
    for f in inv["index_links_to_missing_chapters"]:
        print("    index links to a file that does not exist: " + f)
    m = inv["chapters_with_unfinished_marker"]
    print("  chapters carrying an unfinished-work marker (heuristic, read each): %d" % len(m))
    for r in m:
        print("    %-52s %6s words  %s" % (r["file"], format(r["words"], ","), ", ".join(r["markers"])))
    print("  chapters with no marker found     : %d  (not the same as 'completed')" % inv["chapters_without_marker"])
    print("WHOLE OPUS (every counted .html in the repository; not Book Omega)")
    print("  %s words across %d pages" % (format(w["words"], ","), w["pages"]))


def self_test():
    cases = [
        ("marker found", "<main><p>Chapter in progress.</p></main>", True),
        ("marker inside comment ignored", "<main><!-- TODO --><p>finished prose</p></main>", False),
        ("marker inside script ignored", "<main><script>var stub=1</script><p>text</p></main>", False),
        ("no marker", "<main><p>A complete chapter.</p></main>", False),
    ]
    bad = 0
    for name, doc, want in cases:
        got = bool(MARK_RE.search(visible_text(doc)))
        bad += got != want
        print("  %-32s %s" % (name, "ok" if got == want else "** WRONG **"))
    return bad


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--snapshot", metavar="REV", help="inventory a past commit via git archive")
    ap.add_argument("--json", metavar="PATH")
    ap.add_argument("--check-panel", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv[1:])

    print("omega_inventory.py -- known-answer cases")
    if wc.self_test() or self_test():
        print("::error::a counter is wrong. Nothing below can be trusted.")
        return 2
    if a.self_test:
        return 0
    print()

    root = a.root
    tmp = None
    if a.snapshot:
        tmp = tempfile.mkdtemp(prefix="omega-snap-")
        p = subprocess.run("git -C %s archive %s | tar -x -C %s" % (a.root, a.snapshot, tmp), shell=True)
        if p.returncode:
            print("::error::git archive failed for " + a.snapshot)
            return 2
        root = tmp
        print("snapshot %s\n" % a.snapshot)
    inv = inventory(root)
    report(inv)
    if a.json:
        json.dump(inv, open(a.json, "w", encoding="utf-8"), indent=2)
    rc = 0
    if a.check_panel:
        print()
        rc = check_panel(root, inv)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
