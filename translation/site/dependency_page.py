#!/usr/bin/env python3
"""Render book6/verify/dependencies.html from data/dependency-trace.json (made by translation/book6/dependency_trace.py).
  python3 dependency_page.py --config book6.site.json --data book6/verify/data/dependency-trace.json --out book6/verify"""
import argparse, html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_site as G
E = html.escape
def page(cfg, d):
    rows = d["declarations"]
    b = ['<div class="hero"><span class="tag">%s · Dependencies</span><h1>Declaration dependencies</h1><p class="sub">What each registered Lean declaration reaches in the checked environment, read from the compiled constants, and which declarations reach which.</p><p class="brand-line">%s</p></div><main id="main" class="wide">' % (E(cfg["book_label"]), E(cfg["brand"]))]
    b.append('<div class="note"><b>%s</b> %d declarations, %s distinct constants, toolchain %s, traced against commit <span class="mono">%s</span>. leanchecker passes reported: %d. Independent review: %d. A stored run is not a live Lean run, and nobody other than the author side has replayed it.</div>' % (E(d["status"].split(":")[0]), d["roots"], format(d["distinct_constants"], ","), E(d["toolchain"]), E(d["repo_commit_traced"][:8]), d["reported"]["leanchecker_passes"], d["independent_review"]))
    b.append('<div class="note"><b>How to read the counts.</b> %s</div>' % E(d["scope"]))
    b.append('<h2 class="sec">The 22 registered declarations</h2><table class="t"><thead><tr><th>Declaration</th><th>Source</th><th>Reachable constants</th><th>Axioms</th><th>Reaches other registered declarations</th><th>Reached by</th></tr></thead><tbody>%s</tbody></table>' % "".join(
        '<tr id="d-%s"><td class="mono">%s</td><td class="mono">%s</td><td>%s</td><td>%s</td><td class="mono">%s</td><td class="mono">%s</td></tr>' % (
            E(r["name"]), E(r["name"]), E(r["file"]), format(r["constants"], ","), E(", ".join(r["axioms"]) or "none"), E(", ".join(r["reaches_roots"]) or "none"), E(", ".join(r["reached_by_roots"]) or "none")) for r in rows))
    b.append('<h2 class="sec">If a declaration changes</h2><p>These are the registered declarations whose reachable set includes it, so a change to it, to its statement or to a definition it uses, means they need rechecking. Changes to library code or to the toolchain can reach all %d; that is why the run is repeated after a toolchain change.</p><table class="t"><thead><tr><th>Changed</th><th>Recheck</th></tr></thead><tbody>%s</tbody></table>' % (d["roots"], "".join(
        '<tr><td class="mono">%s</td><td class="mono">%s</td></tr>' % (E(r["name"]), E(", ".join(r["reached_by_roots"]))) for r in rows if r["reached_by_roots"])))
    b.append('<h2 class="sec">Direct references</h2><p>The constants each statement and each proof mention directly, before the transitive closure.</p>')
    for r in rows:
        b.append('<details id="refs-%s"><summary class="mono">%s</summary><p><b>Statement</b> (%d): <span class="mono">%s</span></p><p><b>Proof</b> (%d): <span class="mono">%s</span></p></details>' % (E(r["name"]), E(r["name"]), len(r["direct_type"]), E(", ".join(r["direct_type"])), len(r["direct_proof"]), E(", ".join(r["direct_proof"]))))
    b.append('<p>Graph sha256 <span class="mono">%s</span>; summary sha256 <span class="mono">%s</span>. Data: <a href="data/dependency-trace.json">dependency-trace.json</a>. This run classifies nothing in the 107-claim register and checks no meaning.</p></main>' % (E(d["graph_sha256"][:16]), E(d["summary_sha256"][:16])))
    return G.shell(cfg, "Declaration dependencies · " + cfg["title"], "".join(b), 0, "")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("--data", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8")); d = json.load(open(a.data, encoding="utf-8"))
    open(os.path.join(a.out, "dependencies.html"), "w", encoding="utf-8").write(page(cfg, d)); print("dependencies.html")
