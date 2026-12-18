#!/usr/bin/env python3
"""Render book6/verify/heat-register.html from data/heat-cutoff.json (made by translation/book6/heat_cutoff.py).
  python3 heat_page.py --config book6.site.json --data book6/verify/data/heat-cutoff.json --out book6/verify"""
import argparse, html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_site as G
E = html.escape

def page(cfg, d):
    best = d["best_hard_cutoff"]; sat = d["minimax_saturated"]
    mm = {r["N"]: r for r in d["minimax_from_receipt"]}
    b = ['<div class="hero"><span class="tag">%s · Heat</span><h1>Hard cutoff and minimax recovery</h1><p class="sub">Two different quantities in the heat chapter, kept apart, and the six Lean declarations with what has and has not been replayed.</p><p class="brand-line">%s</p></div><main id="main" class="wide">' % (E(cfg["book_label"]), E(cfg["brand"]))]
    b.append('<div class="note"><b>Two quantities.</b> The <i>hard-cutoff bound</i> E<sub>m</sub> is the error bound for the decoder that keeps the first modes and discards the rest. The <i>minimax radius</i> is the smallest worst-case error over every decoder. Neither stands in for the other. A first reading of the receipt put eight modes about 3%% above the optimum; that compared the minimax radius at 8 modes (%s) with the saturated minimax radius (%s), a ratio of %s. It did not test the eight-mode hard cutoff, which is correct as stated below.</div>' % (E(d["minimax_at_8_modes"]), E(sat), E(d["ratio_8_mode_minimax_to_saturated_minimax"])))
    p = d["parameters"]
    b.append('<h2 class="sec">Hard-cutoff bound E<sub>m</sub></h2><p>E<sub>m</sub> = &radic;(&epsilon;&sup2; e<sup>2T&lambda;<sub>m</sub></sup> + 1/&lambda;<sub>m+1</sub>), with &lambda;<sub>j</sub> = (j&pi;)&sup2;, T = %s, &epsilon; = %s, m = 0 to %d. Computed here at 40 digits. The best cutoff is <b>m = %d</b>, E = %s; it is %s%% above the saturated minimax radius %s.</p>' % (E(p["T"]), E(p["eps"]), p["K"], best["m"], E(best["E_m"]), E(d["excess_percent"]), E(sat)))
    b.append('<table class="t"><thead><tr><th>m</th><th>E<sub>m</sub> (hard cutoff)</th></tr></thead><tbody>%s</tbody></table>' % "".join('<tr%s><td>%d</td><td class="mono">%s</td></tr>' % (' style="font-weight:700"' if r["m"] == best["m"] else "", r["m"], E(r["E_m"])) for r in d["hard_cutoff"]))
    b.append('<h2 class="sec">Minimax radius, from the stored certificate</h2><div class="note">These values are printed by <code class="inl">heat-certificate.py</code> in <code class="inl">book6/heat-receipt.json</code>. They were not recomputed here.</div><table class="t"><thead><tr><th>Modes N</th><th>Radius between</th></tr></thead><tbody>%s</tbody></table>' % "".join('<tr><td>%d</td><td class="mono">%s and %s</td></tr>' % (n, E(r["lo"]), E(r["hi"])) for n, r in sorted(mm.items())))
    L = d["lean"]
    b.append('<h2 class="sec">The six Lean declarations</h2><div class="note"><b>%s</b> Toolchain line in the receipt: <span class="mono">%s</span>. Both <code class="inl">leanchecker</code> runs exited %s. A stored receipt is not a live Lean run, and nobody other than the author has replayed it. Independent review: 0.</div><table class="t"><thead><tr><th>Declaration</th><th>Source</th><th>Axioms reported</th><th>Status</th></tr></thead><tbody>%s</tbody></table>' % (
        E(L["status"]), E(L["version_line"][:90]), E(", ".join(str(x) for x in L["leanchecker_exit_codes"])),
        "".join('<tr><td class="mono">%s</td><td class="mono">%s:%d</td><td>%s</td><td>Author-verified; independent replay pending</td></tr>' % (E(x["name"]), E(x["file"]), x["line"], E(", ".join(x["axioms"] or ["none reported"]))) for x in L["declarations"])))
    b.append('<p>Receipt sha256 <span class="mono">%s</span>; HeatLoss.lean <span class="mono">%s</span>; HeatLimit.lean <span class="mono">%s</span>. What each declaration reaches: <a href="dependencies.html">declaration dependencies</a>.</p></main>' % (E(L["receipt_sha256"][:16]), E(L["HeatLoss.lean_sha256"][:16]), E(L["HeatLimit.lean_sha256"][:16])))
    return G.shell(cfg, "Heat register · " + cfg["title"], "".join(b), 0, "")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("--data", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8")); d = json.load(open(a.data, encoding="utf-8"))
    open(os.path.join(a.out, "heat-register.html"), "w", encoding="utf-8").write(page(cfg, d)); print("heat-register.html")
