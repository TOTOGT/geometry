#!/usr/bin/env python3
"""Presentation of a chapter inventory (Book VII and any book without a translation ledger yet) with the same shell, CSS, record brand,
brand row and evidence panels as Book VI. Reads book7/verify/data/inventory.json written by translation/book7/inventory.py.
usage: inventory_site.py --inventory DIR/data/inventory.json --config book7.site.json --out DIR"""
import argparse, html, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_site as G, present as PR
E = html.escape
CHIP = {"PASS": ("d-ok", "script passes"), "FAIL": ("d-fail", "script fails"), "TIMEOUT": ("d-part", "script timed out"), "NO_SCRIPT": ("d-miss", "no verify script"), "NOT_RUN": ("d-miss", "not run")}
LABEL = {"PASS": "Verify script passes", "FAIL": "Verify script fails", "TIMEOUT": "Verify script timed out", "NO_SCRIPT": "No verify script yet", "NOT_RUN": "Not run"}
ORDER = ["FAIL", "TIMEOUT", "PASS", "NO_SCRIPT", "NOT_RUN"]

def short(t, n=110): return t if len(t) <= n else t[:n - 1] + "…"

def card(c, r, depth):
    pre = "c/" if depth == 0 else "../c/"; cls, txt = CHIP[r["status"]]; stem = r["id"][3:]
    words = ("Verify script: %d checks passed, %d failed." % (r["pass_lines"], r["fail_lines"])) if r.get("script") and "pass_lines" in r else LABEL[r["status"]] + "."
    hay = (r["title"] + " " + r["id"] + " " + " ".join(r["lean_files_named"])).lower()
    return ('<article class="mcard" data-id="%s" data-subject="%s" data-tier="1" data-lean="%s" data-neg="%s" data-hay="%s">%s<h3><a href="%s%s.html">%s</a></h3><p class="words">%s</p><div class="foot"><span class="dot %s">%s</span>%s</div></article>') % (
        E(r["id"]), r["status"], "yes" if r["lean_files_named"] else "no", "yes" if r["status"] in ("FAIL", "TIMEOUT") else "no", E(hay), PR.record_brand(c), pre, E(stem), E(short(r["title"], 90)), E(words), cls, E(txt),
        ('<span class="dot d-part">names %d Lean file%s</span>' % (len(r["lean_files_named"]), "" if len(r["lean_files_named"]) == 1 else "s")) if r["lean_files_named"] else "")

DIAG = {}
def chapter_page(c, inv, r):
    stem = r["id"][3:]; cls, txt = CHIP[r["status"]]
    b = ['<div class="hero"><span class="tag">%s · chapter</span><h1>%s</h1><p class="idline">%s</p></div><main id="main" class="unit">%s<p class="crumbs"><a href="../library.html">library</a> / %s</p>' % (E(c["book_label"]), E(short(r["title"], 120)), E(r["id"]), PR.record_brand(c), E(stem))]
    b.append('<div class="statement"><span class="label">The chapter</span><p class="words big"><a href="../../%s">Read the chapter</a></p><span class="label">What its verify script reports</span><p class="words">%s</p><div class="views"><a href="#evidence">Verification evidence</a></div></div>' % (
        E(os.path.basename(r["page"])), E(("%d checks passed and %d failed when the script was run on %s (%s). " % (r["pass_lines"], r["fail_lines"], E(inv["repo_commit"][:8]), r["environment"])) if "pass_lines" in r else "This chapter has no verify script in the repository, so nothing about it is checked by this site.")))
    if r["status"] == "FAIL": b.append('<div class="note red"><b>The script fails.</b> Failures of this kind usually mean the page quotes a corpus count or claims that no other chapter says something, and the corpus has grown since. They are findings to correct in the chapter, not to hide here. The failing lines are below.</div>')
    if r["status"] == "TIMEOUT": b.append('<div class="note"><b>The script timed out</b> at the limit of this run. That says nothing about whether it would pass given more time.</div>')
    if r.get("structure"):
        st = r["structure"]; info = st["info"]
        b.append('<div class="note%s"><b>Structural check: %s.</b> This shared check looks at markup, links, math delimiters and the Lean files the page names. It does not check any mathematics.%s</div>' % (" red" if st["status"] == "FAIL" else "", E(st["status"]), (" Findings: " + E("; ".join(st["issues"])) + ".") if st["issues"] else ""))
        if info.get("verification_sentences_without_hedge"): b.append('<details class="blk"><summary>Sentences that use verification vocabulary without a limit<span class="sum">%d</span></summary><div class="body"><p class="muted">For a person to compare with the evidence. Not a finding.</p><ul class="plain">%s</ul></div></details>' % (info["verification_sentences_without_hedge"], "".join("<li>%s</li>" % E(x) for x in info["sample"])))
    if r["status"] == "NO_SCRIPT": b.append('<div class="note">Under the Harris directive each chapter teaches its mathematics and carries a script that can fail. This chapter has not been given one yet.</div>')
    if r.get("note"): b.append('<div class="note"><b>Run note.</b> %s</div>' % E(r["note"]))
    lr = r.get("lean_receipt")
    if lr:
        b.append('<div class="note"><b>Lean: compiled by an author-side replay, independent replay pending.</b> %s checked %s with %s. Both the compile and leanchecker exited %d and %d. This is not a receipt from the repository CI, not an independent replay and not a review. Independent review: 0.</div>' % (E(lr["produced_by"]), E(lr["source"]), E(lr["toolchain"][:60]), lr["build_exit"], lr["leanchecker_exit"]))
        b.append('<details class="blk"><summary>Lean receipt<span class="sum">%d theorems</span></summary><div class="body"><table class="t"><thead><tr><th>Theorem</th><th>Axioms reported</th></tr></thead><tbody>%s</tbody></table><dl class="kv"><dt>source sha256</dt><dd class="mono">%s</dd><dt>receipt</dt><dd class="mono">%s</dd><dt>SHA256SUMS sha256</dt><dd class="mono">%s</dd></dl><p class="muted">%s</p></div></details>' % (len(lr["theorems"]), "".join('<tr><td class="mono">%s</td><td>%s</td></tr>' % (E(t["name"]), E(", ".join(t["axioms"]))) for t in lr["theorems"]), E(lr["source_sha256"]), E(lr["receipt_dir"]), E(lr["SHA256SUMS_sha256"]), E(lr["not"])))
    if r["id"] in DIAG and DIAG[r["id"]]["outcome"].startswith("OPEN"): b.append('<div class="note red"><b>Diagnosis: %s.</b> %s <i>Action:</i> %s</div>' % (E(DIAG[r["id"]]["outcome"]), E(DIAG[r["id"]]["cause"]), E(DIAG[r["id"]]["action"])))
    b.append('<h2 class="sec" id="evidence">Verification evidence</h2><p class="muted">Audit material. Nothing here is needed to read the mathematics.</p>')
    kv = [("status", "%s (%s)" % (r["status"], txt)), ("page", r["page"]), ("page sha256", r["page_sha256"])]
    if r.get("script"): kv += [("script", r["script"]), ("script sha256", r["script_sha256"]), ("exit code", r.get("exit")), ("seconds", r.get("seconds")), ("output sha256", r.get("output_sha256")), ("environment", r.get("environment"))]
    b.append('<details class="blk" open><summary>Record<span class="sum">hashes and run</span></summary><div class="body"><dl class="kv">%s</dl></div></details>' % "".join('<dt>%s</dt><dd class="mono">%s</dd>' % (E(str(k)), E(str(v))) for k, v in kv))
    if r.get("first_failures"): b.append('<details class="blk"><summary>Failing lines<span class="sum">%d</span></summary><div class="body"><pre class="wrap">%s</pre></div></details>' % (r["fail_lines"], E("\n".join(r["first_failures"]))))
    if r.get("script") and "pass_lines" in r: b.append('<details class="blk"><summary>Full script output<span class="sum">as recorded</span></summary><div class="body"><p><a href="../data/runs/%s.out.txt">%s.out.txt</a></p></div></details>' % (E(stem), E(stem)))
    if r["lean_files_named"]: b.append('<details class="blk"><summary>Lean files the page names<span class="sum">%d</span></summary><div class="body"><ul class="plain">%s</ul><p class="muted">Naming a file is not checking it. No Lean receipt is recorded for this chapter here.</p></div></details>' % (len(r["lean_files_named"]), "".join("<li><code class=\"inl\">%s</code></li>" % E(x) for x in r["lean_files_named"])))
    b.append("</main>"); return G.shell(c, "%s · %s" % (short(r["title"], 70), c["title"]), "".join(b), 1, "lib")


CSTAT = {"REPRODUCED": ("Reproduced here", "ok"), "AUTHOR_REPORTED": ("Author-reported", "part"), "NOT_APPLICABLE": ("No script applies", "miss"), "NOT_RUN_HERE": ("Not run here", "miss")}
HSTAT = {"KERNEL_AUTHOR_REPORTED": "Kernel, author-reported", "NATIVE_AUTHOR_REPORTED": "native_decide, author-reported", "CONDITIONAL": "Conditional on a hypothesis", "NOT_FORMALIZED": "Not formalized in November", "PLANNED": "Planned in November"}
URENT = {"CI_CHECKED_UNCONDITIONAL": ("Checked by CI, unconditional", "part"), "MAPPED_BY_HEADER": ("Counterpart named in a module header", "part"), "DIFFERENT_ROUTE": ("Handled by a different route", "part"), "NOT_MAPPED": ("No counterpart identified yet", "miss")}
def euler_page(cfg, d):
    reg = d["register"]; rows = reg["rows"]; sm = d["summary"]; byid = {r["id"]: r for r in rows}; rc = d["receipts"]; dm = d["dm3"]; ch = dm["chain"]
    def chip(t, k): return '<span class="chip s-%s">%s</span>' % (k, E(t))
    stats = [(ch["count"], "Modules in the current chain"), (sm["computational_reproduced"], "November claims reproduced here by script"), (1, "Unconditional theorem, CI-checked"), (sm["independent_review"], "Independent review")]
    b = ['<div class="hero big"><span class="tag">%s · Euler 1747</span><h1>Euler 1747: what is proved, and by what</h1><p class="sub">The conjecture for n = 2 mod 4. Four layers are kept apart: the preliminary November development, the current formalization, the compiler evidence for it, and the review that has not happened.</p><p class="brand-line">%s</p><div class="bigstats">%s</div></div><main id="main" class="wide">' % (E(cfg["book_label"]), E(cfg["brand"]), "".join("<div><b>%d</b><span>%s</span></div>" % (n, E(t)) for n, t in stats))]
    b.append('<div class="note red"><b>Status.</b> The current formalization in TOTOGT/DM3-lab states the theorem without a hypothesis (<code class="inl">F8Final.euler_1747_unconditional</code>). The CI job that compiled it reports standard axioms only and a passing gate. That record comes from the same CI run: it is not an independent replay. The Ramanujan-Petersson input is imported from an external Lean development that has not been audited, the fidelity of the statement to the paper is checked by reading only, and the source preprint is unrefereed. Independent review is 0.</div>')
    b.append('<h2 class="sec">The four layers</h2><ul class="plain">%s</ul>' % "".join("<li><b>%s.</b> %s <i>%s</i> %s</li>" % (E(l["name"]), E(l.get("where", "")), E(l.get("limitations", l.get("claims", ""))), "") for l in reg["layers"]))
    b.append('<h2 class="sec">Compiler evidence, re-checked here</h2><div class="note">Checked on this machine from the original archives. A hash match shows the archives are the ones the manifest describes; it is not a replay of Lean.</div><ul class="plain">')
    b.append("<li>Run <span class=\"mono\">%s</span> on workflow commit <span class=\"mono\">%s</span>, %s.</li>" % (E(rc["pins"]["run_id"]), E(rc["pins"]["workflow_sha"][:12]), E(rc["pins"]["lean"].split(",")[0].strip("()") if False else rc["pins"]["lean_toolchain_file"])))
    for n, v in rc["archives"].items(): b.append('<li><span class="mono">%s</span>: sha256 <span class="mono">%s</span>, %s.</li>' % (E(n), E(v["sha256"][:16]), "matches the deposit manifest" if v["matches_manifest"] else "DOES NOT MATCH the manifest"))
    b.append("<li>Internal SHA256SUMS of the evidence archive: %d files, %d mismatches.</li>" % (rc["internal_sums"]["files"], len(rc["internal_sums"]["mismatches"])))
    for x in rc["axioms"]: b.append('<li>Reported by the compiler: <span class="mono">%s</span> depends on %s.</li>' % (E(x["decl"]), E(", ".join(x["axioms"]))))
    b.append("<li>Gate: %s. Chain: chain_ok = %s, Ramanujan-Petersson component = %s.</li>" % (E("; ".join(rc["gate"])), E(rc["classification"].get("chain_ok", "?")), E(rc["classification"].get("rp_status", "?"))))
    b.append("<li>The F8Final.lean and SinglePrime.lean in the receipt are byte-identical to those in DM3-lab at commit <span class=\"mono\">%s</span> (%s). Pins in the receipt match the workflow's: Mathlib %s, Ramanujan-Petersson %s.</li></ul>" % (E(dm["commit"][:8]), E(str(rc["sources_match_dm3_lab"])), "yes" if rc["pins_match_workflow"]["mathlib"] else "NO", "yes" if rc["pins_match_workflow"]["rp"] else "NO"))
    b.append('<h2 class="sec">The current chain, read statically</h2><p>From a checkout of DM3-lab at commit <span class="mono">%s</span>. This is a reading of the sources, not a Lean run. The chain was read at that commit, not at the workflow commit of the receipt; only the two files above are proved identical.</p><ul class="plain"><li>%d modules, the last being %s, as the workflow plan asserts.</li><li>Modules containing sorry (comments stripped): %s. Modules declaring an axiom: %s.</li><li>Modules containing native_decide: %s. It is the verbatim November text kept inside that module, and the compiler\'s axiom list for the final theorem does not include Lean.ofReduceBool.</li><li>%d modules still carry a header caveat such as UNREVIEWED, UNTESTED or cloud-compiled only. Headers are not evidence of the current state; they are kept visible because they record what the author said when the module was written.</li></ul>' % (E(dm["commit"][:8]), ch["count"], E(ch["last"]), E(", ".join(ch["with_sorry"]) or "none"), E(", ".join(ch["with_axiom_decls"]) or "none"), E(", ".join(ch["with_native_decide"]) or "none"), ch["with_caveat_in_header"]))
    b.append('<h2 class="sec">Statement register <small>%d</small></h2><div class="note">Rows are the statements of the paper as the November ledger numbered them. The November Lean status is kept as history. The current column says what the F8 chain has for the same statement; a row with no counterpart is not an open obligation, because the chain proves the whole theorem by another route.</div><div style="overflow-x:auto"><table class="t"><thead><tr><th>Statement</th><th>What it says</th><th>Depends on</th><th>Script (November claims)</th><th>November Lean (historical)</th><th>Current chain</th><th>Review</th></tr></thead><tbody>' % len(rows))
    for r in rows:
        c = r["computational"]; l = r["historical_lean"]; cl = CSTAT[c["status"]]; cu = r["current"]; ul = URENT[cu["status"]]
        dec = ", ".join("%s (%s:%d)" % (f["name"], l["file"], f["line"]) for f in l.get("found", []))
        deps = ", ".join('<a href="#%s">%s</a>' % (E(x), E(byid[x]["label"])) for x in r["depends_on"]) or "none"
        mods = ("<br><small>%s</small>" % E(", ".join(cu.get("decls", []) + cu.get("modules", [])))) if (cu.get("decls") or cu.get("modules")) else ""
        b.append('<tr id="%s"><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s<br><small>%s</small></td><td>%s<br><small>%s</small></td><td>%s%s<br><small>%s</small></td><td>%s</td></tr>' % (
            E(r["id"]), E(r["label"]), E(r["says"]), deps, chip(*cl), E(c.get("claim") or c.get("note", "")), E(HSTAT.get(l["status"], l["status"])), E(dec or l.get("note", "")), chip(*ul), mods, E(cu["note"]), chip("None", "miss")))
    b.append('</tbody></table></div>')
    b.append('<h2 class="sec">Imported results <small>%d</small></h2><div class="note">Harris directive: each import is classified against what it supplies and stays pending until the primary source is read and pinned.</div><ul class="plain">%s</ul>' % (len(reg["imports"]), "".join("<li><b>%s</b>, needed by %s. Relation: %s. Reference: %s. %s</li>" % (E(i["name"]), E(", ".join(byid[x]["label"] for x in i["needed_by"])), E(i["relation"]), E(i["status"]), E(i["note"])) for i in reg["imports"])))
    z = rc["zenodo"]
    b.append('<h2 class="sec">Deposit</h2><p>The deposit folder of 8 December 2026 names the reserved DOI <span class="mono">%s</span> and describes it as: %s. Whether the record has since been published was not verified here.</p>' % (E(z["doi"]), E(z["status_in_draft"])))
    b.append('<h2 class="sec">Reconciliation with the November files</h2><p>The November files stay as historical evidence and nothing proposes a second proof of a statement the chain already proves.</p><ul class="plain">%s</ul>' % "".join("<li><code class=\"inl\">%s</code>: %d lines, sha256 <span class=\"mono\">%s</span>, sorry: %d</li>" % (E(f["path"]), f["lines"], E(f["sha256"][:16]), f["sorry"]) for f in d["files"].values()))
    b.append('<h2 class="sec">Computational reproduction of the November claims</h2><p>These audit scripts were run on this machine at commit <span class="mono">%s</span>. Each exited 0 and the counts quoted in the register match the output.</p><ul class="plain">%s</ul><p>Paper: %s (reference status: %s). %s</p></main>' % (
        E(d["commit"][:12]), "".join('<li><span class="mono">%s</span> · output sha256 <span class="mono">%s</span> · <a href="data/euler1747/%s.out.txt">output</a></li>' % (E(k), E(v["output_sha256"][:16]), E(k[:-3])) for k, v in sorted(d["audits"].items())), E(reg["paper"]["cite"]), E(reg["paper"]["status"]), E(reg["paper"]["note"])))
    return G.shell(cfg, "Euler 1747 · " + cfg["title"], "".join(b), 0, "eu")

def lean_sentence(recs):
    """Describe, from the inventory itself, which chapters carry PHAT records and Lean-bound statements."""
    rec = [r for r in recs if r.get("phat_records")]; withl = [r for r in recs if r.get("lean_receipt")]
    nm = lambda rs: ", ".join(r["id"].split(".", 1)[-1] for r in rs)
    p = ("PHAT LƎ∀N SLU records exist for %d chapter (%s): %d records supplied by the author. No other chapter has them."
         % (len(rec), nm(rec), sum(r["phat_records"]["count"] for r in rec))) if len(rec) == 1 else (
         "PHAT LƎ∀N SLU records exist for %d chapters (%s): %d records supplied by the author." % (len(rec), nm(rec), sum(r["phat_records"]["count"] for r in rec))) if rec else "No chapter has PHAT records yet."
    n = sum(len(r["lean_receipt"].get("theorems", [])) for r in withl)
    l = ("Lean-bound statements exist for %d chapter (%s): %d theorems with a stored author-side Lean replay and standard axioms only." % (len(withl), nm(withl), n)) if len(withl) == 1 else (
        "Lean-bound statements exist for %d chapters (%s): %d theorems, each with a stored author-side Lean replay and standard axioms only." % (len(withl), nm(withl), n)) if withl else "No chapter has a Lean-bound statement yet."
    return p + " " + l + " Independent review is pending for all of it. Euler 1747 is tracked on its own page."

def build(inv, cfg, out):
    recs = sorted(inv["records"], key=lambda r: (ORDER.index(r["status"]), r["id"])); cn = inv["counts"]
    os.makedirs(os.path.join(out, "c"), exist_ok=True)
    shutil.copytree(os.path.join(HERE, "assets"), os.path.join(out, "assets"), dirs_exist_ok=True)
    put = lambda rel, s: open(os.path.join(out, rel), "w", encoding="utf-8").write(s)
    stats = [(len(recs), "Chapters"), (cn.get("PASS", 0), "Scripts that pass"), (cn.get("FAIL", 0) + cn.get("TIMEOUT", 0), "Scripts that fail or time out"), (cn.get("NO_SCRIPT", 0), "No script yet")]
    home = ['<div class="hero big"><span class="tag">%s · %s</span><h1>%s</h1><p class="sub">%s</p><p class="brand-line">%s · every chapter inspected, with what its script reports and what it does not</p><div class="bigstats">%s</div><p class="cta"><a class="btn" href="library.html">Open the library</a><a class="btn ghost" href="evidence.html">See what fails</a></p></div><main id="main" class="wide">' % (
        E(cfg["series"]), E(cfg["book_label"]), E(cfg["headline"]), E(cfg["tagline"]), E(cfg["brand"]), "".join("<div><b>%d</b><span>%s</span></div>" % (n, E(t)) for n, t in stats))]
    home.append('<h2 class="sec">What this is, and is not</h2><div class="note">This is an inventory, not a translation ledger. This is not a Book VII translation ledger: it has no ledger of its own. %s Each chapter below is shown with the result of running its own verify script (%s). A passing script checks only what its HONESTY block says it checks. Nothing here is independently reviewed.</div></main>' % (E(lean_sentence(recs)), E(inv["repo_commit"][:8])))
    put("index.html", G.shell(cfg, cfg["title"], "".join(home), 0, ""))
    lib = ['<div class="hero"><span class="tag">%s</span><h1>The chapter library</h1><p class="sub">%d chapters. Search by title; filter by what their verify script reports.</p></div><main id="main" class="wide">' % (E(cfg["book_label"]), len(recs))]
    lib.append('<div class="filters lib"><input id="f-q" type="search" placeholder="Search chapters" aria-label="Search the library"><select id="f-sub" aria-label="Script result"><option value="">All results</option>%s</select><select id="f-kind" aria-label="Kind"><option value="">All kinds</option><option value="lean">Names a Lean file</option><option value="nolean">Names no Lean file</option><option value="neg">Script fails or times out</option></select><span id="f-count" class="mono"></span></div>' % "".join('<option value="%s">%s</option>' % (k, E(LABEL[k])) for k in ORDER if cn.get(k)))
    for k in ORDER:
        rs = [r for r in recs if r["status"] == k]
        if rs: lib.append('<section class="subsec" data-subject="%s"><h2 class="sec">%s <small>%d</small></h2><div class="grid">%s</div></section>' % (k, E(LABEL[k]), len(rs), "".join(card(cfg, r, 0) for r in rs)))
    lib.append("</main>"); put("library.html", G.shell(cfg, "Chapters · " + cfg["title"], "".join(lib), 0, "lib"))
    ev = ['<div class="hero"><span class="tag">%s</span><h1>Evidence</h1><p class="sub">What failed, what timed out, and what has no script.</p></div><main id="main" class="wide">%s' % (E(cfg["book_label"]), "")]
    for k in ("FAIL", "TIMEOUT"):
        rs = [r for r in recs if r["status"] == k]
        if rs: ev.append('<h2 class="sec">%s <small>%d</small></h2><ul class="plain">%s</ul>' % (E(LABEL[k]), len(rs), "".join('<li><a href="c/%s.html">%s</a>: <span class="mono">%s</span></li>' % (E(r["id"][3:]), E(short(r["title"], 70)), E(short((r["first_failures"] or ["timed out"])[0], 120))) for r in rs)))
    sr = [r for r in recs if r.get("structure")]
    if sr:
        bad = [r for r in sr if r["structure"]["status"] == "FAIL"]
        ev.append('<h2 class="sec">Structural check of the chapters without a script <small>%d</small></h2><div class="note">%d of %d pass the shared structural check, which looks at markup, links, math delimiters and named Lean files. It checks no mathematics. A pass means the page is intact.</div><ul class="plain">%s</ul>' % (len(sr), len(sr) - len(bad), len(sr), "".join('<li><a href="c/%s.html">%s</a>: %s</li>' % (E(r["id"][3:]), E(r["id"][3:]), E("; ".join(r["structure"]["issues"]))) for r in bad)))
    dg = os.path.join(out, "data", "diagnosis.json")
    if os.path.exists(dg):
        D = json.load(open(dg, encoding="utf-8"))
        ev.append('<h2 class="sec">Diagnosis of the first-run failures <small>%d</small></h2><div class="note">%s</div><ul class="plain">%s</ul>' % (len(D["items"]), E(D["note"]), "".join('<li><a href="c/%s.html">%s</a> · <b>%s</b>. %s <i>Action:</i> %s</li>' % (E(i["id"][3:]), E(i["id"][3:]), E(i["outcome"]), E(i["cause"]), E(i["action"])) for i in D["items"])))
        ev.append('<ul class="plain">%s</ul>' % "".join("<li><b>%s</b>: %s</li>" % (E(k), E(v)) for k, v in D["classes"].items()))
    ev.append('<h2 class="sec">No script yet <small>%d</small></h2><ul class="plain">%s</ul></main>' % (cn.get("NO_SCRIPT", 0), "".join('<li><a href="c/%s.html">%s</a></li>' % (E(r["id"][3:]), E(short(r["title"], 90))) for r in recs if r["status"] == "NO_SCRIPT")))
    put("evidence.html", G.shell(cfg, "Evidence · " + cfg["title"], "".join(ev), 0, "ev"))
    rp = ['<div class="hero"><span class="tag">%s</span><h1>Reproduce</h1><p class="sub">Run the same scripts yourself.</p></div><main id="main" class="wide"><div class="note">Clone the repository at commit <code class="inl">%s</code> (a real git checkout: several scripts count the corpus with <code class="inl">git grep</code> and fail in a source archive).</div><pre class="wrap">git checkout %s\npython3 -I book7/ch-cantor-verify.py</pre><p>Rebuild this inventory: <code class="inl">python3 translation/book7/inventory.py build --repo . --commit %s --runs RUNS --out book7/verify</code>, then <code class="inl">python3 translation/site/inventory_site.py --inventory book7/verify/data/inventory.json --config translation/site/book7.site.json --out book7/verify</code>.</p></main>' % (E(cfg["book_label"]), E(inv["repo_commit"]), E(inv["repo_commit"]), E(inv["repo_commit"]))]
    put("reproduce.html", G.shell(cfg, "Reproduce · " + cfg["title"], "".join(rp), 0, "rep"))
    extra = 0
    dgp = os.path.join(out, "data", "diagnosis.json")
    DIAG.clear()
    if os.path.exists(dgp): DIAG.update({i["id"]: i for i in json.load(open(dgp, encoding="utf-8"))["items"]})
    ep = os.path.join(out, "data", "euler1747.json")
    if os.path.exists(ep): put("euler.html", euler_page(cfg, json.load(open(ep, encoding="utf-8")))); extra = 1
    for r in recs: put("c/%s.html" % r["id"][3:], chapter_page(cfg, inv, r))
    import hashlib
    sh = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    dd = os.path.join(out, "data"); files = {}
    for d, _, fs in os.walk(dd):
        for fn in fs:
            if fn != "manifest.json": p = os.path.join(d, fn); files[os.path.relpath(p, dd)] = {"sha256": sh(p), "bytes": os.path.getsize(p)}
    assets = {}
    for n in ("pa-verify.css", "pa-verify.js", "pa-explore.js"): p = os.path.join(out, "assets", n); assets["assets/" + n] = {"sha256": sh(p), "bytes": os.path.getsize(p)}
    json.dump({"note": "Hashes of the published data and assets of this inventory.", "files": files, "assets": assets}, open(os.path.join(dd, "manifest.json"), "w"), indent=1)
    return len(recs) + 4 + extra

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--inventory", required=True); ap.add_argument("--config", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    inv = json.load(open(a.inventory, encoding="utf-8")); cfg = json.load(open(a.config, encoding="utf-8"))
    for k in ("katex",): cfg.setdefault(k, "0.16.11")
    print("wrote", build(inv, cfg, a.out), "pages")
