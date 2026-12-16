"""Presentation layer for the generated mathematics site: readable titles, typeset statements, subject structure, home, library,
subject pages, experiments, formal-proof and PHAT views.  Audit material (hashes, gates, receipts, JSON) lives in evidence panels.
Everything here is driven by the ledger and the small site config; nothing is typed per page."""
import html, json, re
E = html.escape

GREEK = {"α": "\\alpha", "β": "\\beta", "γ": "\\gamma", "δ": "\\delta", "ε": "\\varepsilon", "η": "\\eta", "θ": "\\theta", "κ": "\\kappa", "λ": "\\lambda", "μ": "\\mu", "ν": "\\nu", "π": "\\pi", "ρ": "\\rho", "σ": "\\sigma", "τ": "\\tau", "φ": "\\varphi", "ψ": "\\psi", "ω": "\\omega", "Ω": "\\Omega", "Δ": "\\Delta", "Σ": "\\Sigma", "Γ": "\\Gamma"}
SYM = {"≤": "\\le ", "≥": "\\ge ", "≠": "\\ne ", "→": "\\to ", "↦": "\\mapsto ", "↔": "\\iff ", "∀": "\\forall ", "∃": "\\exists ", "∧": "\\wedge ", "∨": "\\vee ", "¬": "\\neg ", "∈": "\\in ", "∉": "\\notin ", "ℝ": "\\mathbb{R}", "ℕ": "\\mathbb{N}", "ℤ": "\\mathbb{Z}", "ℚ": "\\mathbb{Q}", "ℂ": "\\mathbb{C}", "√": "\\sqrt", "∑": "\\sum ", "∫": "\\int ", "∂": "\\partial ", "×": "\\times ", "·": "\\cdot ", "∘": "\\circ ", "⁻¹": "^{-1}", "∞": "\\infty ", "⊆": "\\subseteq ", "∣": "\\mid ", "‖": "|"}
FUN = {"sin", "cos", "tan", "exp", "log", "max", "min", "arctan", "sup", "inf", "det"}
SUBS = {"₀": "_0", "₁": "_1", "₂": "_2", "₃": "_3"}

def strip_binders(stmt):
    s = (stmt or "").strip()
    m = re.match(r"^(theorem|lemma|def)\s+[\w.']+", s)
    if m:
        rest = s[m.end():]; d = 0; cut = None
        for i, c in enumerate(rest):
            if c in "([{⟨": d += 1
            elif c in ")]}⟩": d -= 1
            elif c == ":" and d == 0 and rest[i + 1:i + 2] != "=": cut = i; break
        s = rest[cut + 1:].strip() if cut is not None else rest.strip()
    return s

def lean_tex(stmt):
    """Best-effort Lean/ASCII statement to TeX, token for token.  Every word stays a word, every space between tokens becomes a thin space
    (so function application is not fused), and dotted names are kept whole.  fidelity() checks that nothing was dropped or reordered."""
    s = strip_binders(stmt)
    s = re.sub(r"#\{(.*?)\}", lambda m: "\\#\\{" + m.group(1) + "\\}", s)
    s = re.sub(r"([A-Za-z0-9])\*(?=[\s,)|]|$)", r"\1^{\\ast}", s); s = re.sub(r"\|\|\s*(.*?)\s*\|\|", lambda m: "‖" + m.group(1) + "‖", s)
    s = s.replace("‖", " ‖ ")
    parts = s.split("‖"); out = parts[0]
    for i, p in enumerate(parts[1:]): out += ("\\lVert " if i % 2 == 0 else "\\rVert ") + p
    for k, v in SUBS.items(): out = out.replace(k, v)
    for k, v in GREEK.items(): out = out.replace(k, v + " ")
    for k, v in SYM.items():
        if k != "‖": out = out.replace(k, v)
    out = re.sub(r"\^\s*(\d+|[A-Za-z])", r"^{\1}", out); out = out.replace("*", "\\cdot ")
    G = "mu|kappa|pi|eta|delta|theta|lambda|sigma|epsilon|omega|alpha|beta|gamma"
    out = re.sub(r"(?<![A-Za-z\\])(%s|[A-Za-z])_([A-Za-z0-9]+)" % G, r"\1_{\2}", out)
    out = re.sub(r"(?<![A-Za-z\\])(%s)(?![A-Za-z])" % G, lambda m: "\\" + m.group(1) + " ", out)
    out = out.replace("(x)", "\\otimes ").replace("->", "\\to ")
    out = re.sub(r"[ \t]+", "\\,", out)
    def ident(m):
        w = m.group(0)
        if w in ("in", "sum"): return "\\" + w + " "
        if w in ("over", "of"): return "\\text{ " + w + " }"
        if len(w) == 1 or w in FUN: return ("\\" + w + " ") if w in FUN else w
        return "\\mathrm{" + w.replace("_", "\\_") + "}"
    out = re.sub(r"(?<![\\A-Za-z])[A-Za-z][A-Za-z0-9']*(?:\.[A-Za-z0-9][A-Za-z0-9']*)*", ident, out)
    out = re.sub(r"(\\,)+", "\\,", out); out = re.sub(r"\\,(?=[\^_])", "", out); out = re.sub(r"\\ (?=[\^_])", "", out)
    return re.sub(r"^(\\,)+|(\\,)+$", "", out.strip()).strip()

def _norm_tokens(s):
    s = s.replace("(x)", " ")
    for k, v in GREEK.items(): s = s.replace(k, " " + v.lstrip("\\").replace("varepsilon", "epsilon").replace("varphi", "phi") + " ")
    s = s.replace("_", " ")
    return re.findall(r"[A-Za-z]+|\d+(?:\.\d+)?", s)

def fidelity(stmt):
    """Words and numbers of the source statement that are missing from, or out of order in, its TeX.  Empty list = faithful at token level."""
    src = _norm_tokens(strip_binders(stmt)); tex = _norm_tokens(re.sub(r"\\(?=[A-Za-z])", " ", lean_tex(stmt)).replace("\\_", "_").replace("varepsilon", "epsilon").replace("varphi", "phi"))
    i = 0; miss = []
    for t in src:
        try: i = tex.index(t, i) + 1
        except ValueError: miss.append(t)
    return miss

def humanize(suffix):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", suffix.replace("_", " "))
    if s.endswith(" K") and len(s) > 3: s = s[:-2]
    s = s.strip(); return s[:1].upper() + s[1:]

def first_sentence(t, n=92):
    t = re.sub(r"\s+", " ", (t or "").strip()); m = re.match(r"(.+?[.!?])(\s|$)", t); s = m.group(1) if m else t
    if len(s) > n: s = s[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return s

def title_of(u, over=None):
    uid = u["id"]
    if over and uid in over: return over[uid]
    suf = uid.split(".", 2)[-1]
    if re.fullmatch(r"[A-Z]?\d+", suf): return first_sentence(u.get("slu"), 78).rstrip(".")
    h = humanize(suf); words = h.split()
    if len(words) > 1 and any(len(w) < 3 for w in words[1:]) and u.get("slu"): return first_sentence(u["slu"], 78).rstrip(".")
    return h

TIER = lambda u: 0 if u["role"] in ("paper-claim-translated", "book-step-formalised", "book-claim-unchecked") else 1 if u["role"] in ("supporting-lemma", "extension-lemma") else 2
TIER_NAME = {0: "Claims the book relies on", 1: "Supporting and extension lemmas", 2: "Computational records and controls"}

def tex_span(u, cls="tx"):
    t = lean_tex(u["lean"].get("statement") or u["math"] or "") if u["lean"]["status"] != "NONE" else lean_tex(u["math"] or "")
    src = u["math"] or ""
    return '<span class="%s" data-tex="%s">%s</span>' % (cls, E(t), E(src))

def lean_label(u):
    return "Lean-checked" if u["lean"]["status"] == "KERNEL_CHECKED" else ("Lean: " + u["lean"]["status"].lower().replace("_", " ") if u["lean"]["status"] != "NONE" else "No Lean statement")

def dots(site, u):
    """Three honest, readable evidence chips instead of nine codes."""
    st = site.st[u["id"]]; g = site.res[u["id"]]
    lean = ("ok", "Formalized in Lean") if u["lean"]["status"] == "KERNEL_CHECKED" else ("miss", "Not formalized")
    src = ("ok", "Source bound") if (u["source"].get("resolved") and u["source"].get("excerpt_sha256")) else ("miss", "Source not bound")
    rev = ("ok", "Independently reviewed") if g["gates"]["G5"]["status"] == "PASS" else ("miss", "Awaiting independent review")
    if any(x["status"] == "FAIL" for x in g["gates"].values()): rev = ("fail", "Failed gate")
    return '<span class="dots">%s</span>' % "".join('<span class="dot d-%s">%s</span>' % (c, E(t)) for c, t in (lean, src, rev))

def subject_of(cfg, u):
    k = u["id"].split(".")[1]
    return next((s for s in cfg["subjects"] if s["key"] == k), {"key": k, "title": k, "blurb": ""})

def record_brand(cfg):
    """Permanent record identity, configured per book (config key "record_brand": list of words)."""
    words = cfg.get("record_brand", [])
    return '<span class="record-brand" aria-label="PHAT Lean SLU">%s</span>' % E(" ".join(words)) if words else ""

# Editorial rule: every refutation is addressed in the book where the claim appears (config key "corrections":
# unit id -> '<chapter page>#<anchor>'), linked from every card, subject page and unit page; the correction links back.
def brand_row(cfg):
    """Canonical brand register (config key "brands"): name, class and what each is. Rendered in the footer of every page."""
    bs = cfg.get("brands", [])
    if not bs: return ""
    return '<div class="brands" aria-label="Brands">%s</div>' % "".join('<span class="bn bn-%s" title="%s">%s</span>' % (E(b["key"]), E(b["is"]), E(b["name"])) for b in bs)

def correction_link(cfg, uid, depth):
    url = cfg.get("corrections", {}).get(uid)
    if not url: return ""
    return '<a class="dot d-fail" href="%s%s">Read the correction in §4</a>' % ("../" * (2 + depth), E(url))

def card(site, u, depth=0):
    c = site.cfg; pre = "u/" if depth == 0 else "../u/"
    neg = site.negative(u)
    return ('<article class="mcard" data-id="%s" data-subject="%s" data-tier="%d" data-lean="%s" data-neg="%s" data-hay="%s">%s<h3><a href="%s%s.html">%s</a></h3><p class="words">%s</p><div class="formal">%s</div><div class="foot">%s%s</div></article>') % (
        E(u["id"]), u["id"].split(".")[1], TIER(u), "yes" if u["lean"]["status"] != "NONE" else "no", "yes" if neg else "no",
        E((title_of(u, c.get("titles")) + " " + (u["slu"] or "") + " " + (u["math"] or "") + " " + u["id"]).lower()), record_brand(c), pre, E(u["id"]), E(title_of(u, c.get("titles"))),
        E(u["slu"] or ""), tex_span(u), dots(site, u), ('<span class="dot d-fail">Refutes a claim in the book</span>' if neg else "") + correction_link(c, u["id"], depth))

def counts(site):
    U = site.units
    return {"n": len(U), "lean": sum(1 for u in U if u["lean"]["status"] != "NONE"), "acc": sum(1 for r in site.res.values() if r["accepted"]),
            "rev": sum(1 for r in site.res.values() if r["gates"]["G5"]["status"] == "PASS"), "open": sum(1 for u in U for o in u["obligations"] if o["open"]),
            "fail": sum(1 for r in site.res.values() for x in r["gates"].values() if x["status"] == "FAIL"), "neg": sum(1 for u in U if site.negative(u)),
            "nosrc": sum(1 for u in U if not (u["source"].get("resolved") and u["source"].get("excerpt_sha256")))}

EXP_UNITS = {"e-grid": ["b6.gil.01", "b6.gil.02"], "e-cond": ["b6.gil.04", "b6.gil.07", "b6.gil.12"], "e-delta": ["b6.pd.delta_flow", "b6.pd.decay_ode_false", "b6.pd.no_multiplier"], "e-lock": ["b6.pg.slopeZeroK", "b6.pg.slopePiK", "b6.pg.gainTendstoZero", "b6.pg.solvesK"], "e-anti": ["b6.il.antipodal_lower_bound", "b6.il.minimax_optimal"]}
EXP_NAME = {"e-grid": "the grid Laplacian", "e-cond": "the condition number", "e-delta": "the product field", "e-lock": "phase locking", "e-anti": "the antipodal bound"}

PATHS = [("Read the mathematics", "library.html", "Every result with its statement in plain words and typeset form."),
         ("Explore experiments", "experiments.html", "Interactive computations tied to specific results."),
         ("Inspect formal proofs", "formal.html", "The Lean declarations, their axioms and compilation receipts."),
         ("Examine PHAT representations", "phat.html", "Each result as a persistent, content-addressed record."),
         ("Review verification evidence", "evidence.html", "Statuses, gates, hashes and what is not yet established."),
         ("Reproduce results", "reproduce.html", "Commands to regenerate everything from the ledger.")]

def home(site):
    c = site.cfg; k = counts(site); depth = 0
    b = ['<div class="hero big"><span class="tag">%s · %s</span><h1>%s</h1><p class="sub">%s</p>' % (E(c["series"]), E(c["book_label"]), E(c["headline"]), E(c["tagline"]))]
    b.append('<p class="brand-line">' + E(c["brand"]) + ' · PHAT records · Lean proofs · SLU readings, one object seen three ways</p><div class="bigstats"><div><b>%d</b><span>Knowledge objects</span></div><div><b>%d</b><span>Formalized in Lean</span></div><div><b>%d</b><span>Independently accepted</span></div></div>' % (k["n"], k["lean"], k["acc"]))
    b.append('<p class="cta"><a class="btn" href="library.html">Explore the mathematics</a><a class="btn ghost" href="experiments.html">Try an experiment</a></p></div><main id="main" class="wide">')
    b.append('<h2 class="sec">Explore the mathematics</h2><div class="subjects">')
    for s in c["subjects"]:
        us = [u for u in site.units if u["id"].split(".")[1] == s["key"]]; nl = sum(1 for u in us if u["lean"]["status"] != "NONE")
        b.append('<a class="subj" href="s/%s.html"><span class="n">%d results</span><h3>%s</h3><p>%s</p><span class="m">%s</span></a>' % (E(s["key"]), len(us), E(s["title"]), E(s["blurb"]), E("%d formalized in Lean" % nl if nl else "computational checks, not formalized")))
    b.append('</div>')
    ex = [site.U[i] for i in c["exemplars"] if i in site.U]
    if ex:
        b.append('<h2 class="sec">A result and its correction</h2><div class="feature"><div><p>The book needs the quantity δ to decay exponentially along a product field. The Lean development proves something sharper: δ drifts linearly, and the claimed exponential law is false. Both statements are shown together, and the figure plots them.</p><ul class="plain">%s</ul></div>%s</div>' % (
            "".join('<li><a href="u/%s.html">%s</a>%s: %s</li>' % (E(u["id"]), E(title_of(u, c.get("titles"))), ' <span class="dot d-fail">NEGATIVE RESULT</span>' if site.negative(u) else "", E(u["slu"])) for u in ex), FIG_DELTA))
    b.append('<h2 class="sec">The book</h2><p><a href="%s">%s</a> · <a href="%s">%s</a> · <a href="%s">Book VI index</a></p>' % (E(c["pdf"]["href"]), E(c["pdf"]["label"]), E(c["chapter"]["href"]), E(c["chapter"]["label"]), E(c["book_index"])))
    b.append('<h2 class="sec">Six ways in</h2><div class="paths">%s</div>' % "".join('<a class="path" href="%s"><h3>%s</h3><p>%s</p></a>' % (h, E(n), E(d)) for n, h, d in PATHS))
    b.append('<div class="statusbar"><b>Evidence status.</b> %d of %d results are formalized in Lean under stored compilation receipts. No result has yet been independently reviewed, %d obligations remain open, and the book source is not bound for %d results. <a href="evidence.html">Review the evidence</a> · <a href="obligations.html">Open obligations</a></div></main>' % (k["lean"], k["n"], k["open"], k["nosrc"]))
    return "".join(b)

FIG_DELTA = ('<figure class="fig"><svg viewBox="0 0 320 210" role="img" aria-label="delta of t: the proved straight line against the claimed exponential decay"><rect width="320" height="210" fill="none"/>'
             '<g stroke="#3a3829" stroke-width="1"><line x1="34" y1="20" x2="34" y2="170"/><line x1="34" y1="100" x2="300" y2="100"/></g>'
             '<path d="M34 40 L300 180" stroke="#0ABAB5" stroke-width="2.4" fill="none"/>'
             '<path d="M34 40 C80 80 130 94 300 99" stroke="#c9a84c" stroke-width="2.4" fill="none" stroke-dasharray="6 4"/>'
             '<text x="205" y="150" fill="#0ABAB5" font-size="11" font-family="JetBrains Mono,monospace">δ(t) = δ₀ − 3t (proved)</text>'
             '<text x="150" y="78" fill="#c9a84c" font-size="11" font-family="JetBrains Mono,monospace">δ₀e^{−3t} (claimed, false)</text>'
             '<text x="288" y="116" fill="#a39e8d" font-size="10" font-family="JetBrains Mono,monospace">t</text></svg><figcaption>Proved flow against the claimed decay law (schematic, δ₀ = 1).</figcaption></figure>')

def library(site):
    c = site.cfg; b = ['<div class="hero"><span class="tag">%s</span><h1>The mathematical library</h1><p class="sub">%d results organised by subject. Each card gives the statement in words and in symbols; open one to see its source, SLU reading, Lean formalization and PHAT record together.</p></div><main id="main" class="wide">' % (E(c["book_label"]), len(site.units))]
    b.append('<div class="filters lib"><input id="f-q" type="search" placeholder="Search results, statements, symbols" aria-label="Search the library"><select id="f-sub" aria-label="Subject"><option value="">All subjects</option>%s</select><select id="f-kind" aria-label="Kind"><option value="">All kinds</option><option value="lean">Formalized in Lean</option><option value="nolean">Not formalized</option><option value="key">Claims the book relies on</option><option value="neg">Refutes a claim in the book</option></select><span id="f-count" class="mono"></span></div>' % "".join('<option value="%s">%s</option>' % (E(s["key"]), E(s["title"])) for s in c["subjects"]))
    for s in c["subjects"]:
        us = sorted([u for u in site.units if u["id"].split(".")[1] == s["key"]], key=lambda u: (TIER(u), u["id"]))
        b.append('<section class="subsec" data-subject="%s"><h2 class="sec"><a href="s/%s.html">%s</a> <small>%d</small></h2><p class="blurb">%s</p><div class="grid">%s</div></section>' % (E(s["key"]), E(s["key"]), E(s["title"]), len(us), E(s["blurb"]), "".join(card(site, u) for u in us)))
    b.append('<p class="legend">The three chips on every card: <b>formalized</b> means a Lean declaration was checked under a stored receipt; <b>source</b> means the passage in the book is bound by hash; <b>review</b> means someone other than the translator reproduced the checks. Full status codes are in the evidence panels. Symbols are typeset automatically from the ledger statements, token for token; the verbatim statement is in each result\'s Lean section.</p></main>')
    return "".join(b)

def subject_page(site, s):
    c = site.cfg; us = sorted([u for u in site.units if u["id"].split(".")[1] == s["key"]], key=lambda u: (TIER(u), u["id"]))
    b = ['<div class="hero"><span class="tag">%s · subject</span><h1>%s</h1><p class="sub">%s</p></div><main id="main" class="wide"><p class="crumbs"><a href="../library.html">library</a> / %s</p>' % (E(c["book_label"]), E(s["title"]), E(s["blurb"]), E(s["key"]))]
    if s.get("intro"): b.append('<p class="lede">%s</p>' % E(s["intro"]))
    tiers = {}
    for u in us: tiers.setdefault(TIER(u), []).append(u)
    for t in sorted(tiers): b.append('<h2 class="sec">%s <small>%d</small></h2><div class="grid">%s</div>' % (TIER_NAME[t], len(tiers[t]), "".join(card(site, u, 1) for u in tiers[t])))
    deps = {}
    for u in us:
        for d in u["depends"]: deps.setdefault(d, []).append(u["id"])
    b.append("</main>"); return "".join(b)

def formal(site):
    c = site.cfg; L = [u for u in site.units if u["lean"]["status"] != "NONE"]
    b = ['<div class="hero"><span class="tag">%s</span><h1>Formal proofs</h1><p class="sub">%d results carry a Lean declaration. A stored receipt records that the declaration compiled, with only the standard axioms, on the founder\'s machine. These pages did not run Lean.</p></div><main id="main" class="wide">' % (E(c["book_label"]), len(L))]
    b.append('<div class="note teal"><b>How to read this.</b> A compiled declaration shows that the Lean statement is a theorem. It does not show that the Lean statement says what the book says; that correspondence is the SLU review, and it has not been done by anyone independent.</div>')
    rows = []
    for u in sorted(L, key=lambda u: (u["id"].split(".")[1], u["id"])):
        g = site.res[u["id"]]["gates"]["G3"]["status"]
        rows.append('<tr id="%s"><td data-h="Result"><a href="u/%s.html">%s</a></td><td data-h="Declaration" class="mono">%s</td><td data-h="Statement">%s</td><td data-h="Receipt"><span class="dot d-%s">%s</span></td></tr>' % (E(u["id"]), E(u["id"]), E(title_of(u, c.get("titles"))), E(u["lean"].get("decl", "")), tex_span(u), "ok" if g.startswith("PASS") else "fail" if g == "FAIL" else "miss", E({"PASS_BY_RECEIPT": "Compiled (stored receipt)", "PASS": "Compiled", "FAIL": "Failed"}.get(g, g))))
    b.append('<table class="t resp lib-t"><thead><tr><th>Result</th><th>Declaration</th><th>Statement</th><th>Receipt</th></tr></thead><tbody>%s</tbody></table></main>' % "".join(rows))
    return "".join(b)

def phat_page(site):
    c = site.cfg
    b = ['<div class="hero"><span class="tag">%s</span><h1>PHAT representations</h1><p class="sub">Each result is also stored as a persistent record whose identifier is the hash of its content. A record that changes gets a different identifier, so a changed result can never pass for the old one.</p></div><main id="main" class="wide">' % E(c["book_label"])]
    b.append('<div class="note teal"><b>What is checked.</b> The page for each result recomputes the hash of its record in your browser. That confirms integrity, not mathematical correctness.</div>')
    rows = "".join('<tr id="%s"><td data-h="Result"><a href="u/%s.html#phat">%s</a></td><td data-h="Persistent id" class="mono">%s</td><td data-h="Record hash" class="mono">%s…</td><td data-h="Integrity"><span class="dot d-%s">%s</span></td></tr>' % (
        E(u["id"]), E(u["id"]), E(title_of(u, c.get("titles"))), E(u["phat"]["object_id"]), u["phat"]["record_sha256"][:14], "ok" if site.res[u["id"]]["gates"]["G2"]["status"] == "PASS" else "fail", site.res[u["id"]]["gates"]["G2"]["status"]) for u in sorted(site.units, key=lambda u: u["id"]))
    b.append('<table class="t resp lib-t"><thead><tr><th>Result</th><th>Persistent id</th><th>Record hash</th><th>Integrity</th></tr></thead><tbody>%s</tbody></table></main>' % rows)
    return "".join(b)

def evidence_head(site):
    k = counts(site); stat = lambda n, l, bad=False: '<div class="stat%s"><b>%s</b><span>%s</span></div>' % (" bad" if bad else "", n, E(l))
    return '<div class="stats">%s</div>' % "".join([stat(k["n"], "ledger units"), stat(k["lean"], "with a Lean declaration"), stat(k["n"] - k["lean"], "without Lean", True), stat(k["acc"], "accepted"), stat(k["rev"], "independently reviewed"), stat(k["fail"], "failed gates", k["fail"] > 0), stat(k["open"], "open obligations"), stat(k["nosrc"], "units without a bound source", True)])

def obligations(site):
    c = site.cfg; by = {}
    for u in site.units:
        for o in u["obligations"]:
            if o["open"]: by.setdefault(TIER(u), {}).setdefault(o["code"], []).append((u, o["text"]))
    b = ['<div class="hero"><span class="tag">%s</span><h1>Outstanding obligations</h1><p class="sub">What remains to be done, ordered by how much the mathematics depends on it. An obligation is recorded instead of asserting an equivalence nobody proved.</p></div><main id="main">' % E(c["book_label"])]
    for t in sorted(by):
        n = sum(len(v) for v in by[t].values()); b.append('<h2 class="sec">%s <small>%d open</small></h2>' % (TIER_NAME[t], n))
        for code, items in sorted(by[t].items(), key=lambda x: -len(x[1])):
            b.append('<details class="blk"><summary>%s<span class="sum">%d results</span></summary><div class="body"><p>%s</p><p class="dep">%s</p></div></details>' % (E(code), len(items), E(items[0][1]), "".join('<a href="u/%s.html">%s</a>' % (E(u["id"]), E(title_of(u, c.get("titles")))) for u, _ in items)))
    b.append("</main>"); return "".join(b)

def experiments(site):
    c = site.cfg; U = site.U; ln = lambda i: ('<a href="u/%s.html">%s</a>' % (i, E(title_of(U[i], c.get("titles"))))) if i in U else ""
    b = ['<div class="hero"><span class="tag">%s</span><h1>Interactive experiments</h1><p class="sub">Small computations you can change and watch, each tied to specific results. Every experiment is an illustration: it shows what a statement means, and it does not verify it.</p></div><main id="main" class="wide">' % E(c["book_label"])]
    b.append('<div class="note teal"><b>How to read the status line under each experiment.</b> <span class="dot d-ok">Lean-checked</span> marks a statement proved in Lean under a stored receipt. <span class="dot d-miss">Script-checked</span> marks a numerical check only. <span class="dot d-fail">Illustrative</span> marks anything that is a modelling choice made for the picture.</div>')
    def ex(idn, title, intro, controls, status):
        tied = " · ".join(ln(i) for i in EXP_UNITS[idn] if i in U)
        return '<section class="exp" id="%s"><h2 class="sec">%s <span class="dot d-fail">Illustration</span></h2><p>%s</p><div class="exp-grid"><div class="ctl">%s<div class="out" aria-live="polite"></div></div><div class="plot"></div></div><div class="status">%s</div><p class="tied">Related results: %s</p></section>' % (idn, E(title), intro, controls, status, tied)
    sl = lambda i, lab, mn, mx, v, st=1: '<label>%s <output></output><input type="range" id="%s" min="%s" max="%s" value="%s" step="%s"></label>' % (lab, i, mn, mx, v, st)
    lk = next((u for u in site.units if u["id"] == "b6.pg.slopeZeroK"), None); defs = ""
    if lk:
        key = site.lean_key(lk)
        if key: defs = "\n".join(l for l in site.srcbytes(key).decode().split("\n") if re.match(r"def (rhsK|gainK|pathK)\b", l))
    b.append(ex("e-grid", "The grid Laplacian and its sine vectors", "Sample sines on N interior points. They are eigenvectors of the tridiagonal second-difference matrix, and the residual below is computed here, in your browser, by multiplying the matrix.", sl("g-n", "N (grid points)", 3, 63, 7) + sl("g-k", "mode k", 1, 7, 1),
        '<span class="dot d-miss">Script-checked</span> The eigenvalue formula is checked by the chapter script (relative residual below 1e-11). It is not formalized in Lean.'))
    b.append(ex("e-cond", "Condition number of the grid Laplacian", "The ratio of largest to smallest eigenvalue equals cot²(π/(2(N+1))) and grows like 4(N+1)²/π². Drag N and compare the exact value, the closed form and the asymptotic.", sl("c-n", "N (points per axis)", 3, 1023, 63),
        '<span class="dot d-miss">Script-checked</span> The identity is checked numerically at N = 7, 63, 255 and 1023. Not formalized in Lean.'))
    b.append(ex("e-delta", "The product field: drift against the claimed decay", "δ changes at the constant rate −3, so δ(t) = δ₀ − 3t. The paper needs δ̇ = −3δ, which would give exponential decay. The two curves agree only at δ = 0, so the claim is false.", sl("d-d0", "δ₀", 1, 10, 4, 0.5),
        '<span class="dot d-ok">Lean-checked</span> The linear drift and the falsity of the decay law are Lean statements. <span class="dot d-fail">Illustrative</span> The exponential curve is the paper\'s claim, drawn only to show how it differs.'))
    b.append(ex("e-lock", "Phase locking: feedback gain", "Phase feedback of strength k pulls the phase toward 0 and away from π. The curve is the closed-form path whose tangent of half-angle shrinks like e<sup>−kt</sup>.", sl("l-k", "gain k", 0.1, 3, 1, 0.1) + sl("l-th", "initial phase θ₀ (degrees)", 5, 175, 120),
        '<span class="dot d-fail">Illustrative model</span> The plot is a rendering of the Lean definitions below, with b = tan(θ₀/2). That this path solves the field is the Lean statement <em>solvesK</em>; the sliders, the time window and the sentence about locking are illustration and are not themselves verified results.' + ('<pre class="wrap">%s</pre>' % E(defs) if defs else "")))
    b.append(ex("e-anti", "Antipodal lower bound", "For any centre d, at least one of the two distances from d to x and to −x is at least the norm of x. Move d and watch the larger distance never fall below ‖x‖.", sl("a-dx", "d, horizontal", -3, 3, 1.2, 0.1) + sl("a-dy", "d, vertical", -3, 3, -0.8, 0.1),
        '<span class="dot d-ok">Lean-checked</span> The inequality holds in any normed space. <span class="dot d-fail">Illustrative</span> The picture is the Euclidean plane with a fixed x = (1.5, 1).'))
    b.append('</main>'); return "".join(b)
