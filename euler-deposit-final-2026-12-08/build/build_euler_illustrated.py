#!/usr/bin/env python3
"""Reproducible build of "Euler 1747, Illustrated" (First Edition, December 2026) from the HTML edition.

Pipeline: prepare each page (drop screen-only banners, nav, working footers and kickers; set the h1 to the
contents title) -> print with Chromium (print CSS, A4) -> generate front matter (cover, colophon, preface,
contents with computed page numbers, reading guide; Notation = appB) and the Verification Addendum ->
merge -> overlay running titles and page numbers (reportlab) -> rewrite cross-page links to internal jumps,
add bookmarks and PDF metadata (pypdf).

Dependencies: Python 3.10+, playwright (+ its Chromium), pypdf, reportlab, fonts Liberation Serif/DejaVu.
Usage: build_euler_illustrated.py --src HTMLDIR --toc toc.json --out OUTDIR [--isbn STRING | --isbn ""]
Everything the book prints comes from the HTML sources and the constants below; nothing is fetched.
"""
import argparse, json, re, html, pathlib, hashlib, sys, io
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject, NameObject, ArrayObject
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

ap = argparse.ArgumentParser()
ap.add_argument('--src', required=True); ap.add_argument('--toc', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--isbn', default='979-8-9954416-1-8')
ap.add_argument('--only', default='')  # debug: comma list of files
a = ap.parse_args()
SRC = pathlib.Path(a.src); OUT = pathlib.Path(a.out); OUT.mkdir(parents=True, exist_ok=True)
PREP = OUT / 'prep'; PREP.mkdir(exist_ok=True); PDFS = OUT / 'sec'; PDFS.mkdir(exist_ok=True)
TOC = json.load(open(a.toc, encoding='utf-8'))
TITLE = 'Euler 1747, Illustrated'
SUBT = 'Sums of two numbers whose prime factors are congruent to 1 modulo 4'
AUTHOR = 'Pablo Nogueira Grossi'
MARG = dict(top='15mm', bottom='18mm', left='15mm', right='15mm')
SCALE = 0.9  # matches original 411-page layout per-chapter (tested 2026-12-08)
CSS_FRONT = """<style>@page{size:A4}html,body{background:#fff;color:#111;font:11pt/1.5 'Liberation Serif','Times New Roman',serif;margin:0}
h1{font-weight:400;font-size:17pt;margin:0 0 10pt}h2{font-size:12.5pt;margin:14pt 0 4pt}p{margin:0 0 8pt;text-align:left}
table{border-collapse:collapse;width:100%}td{vertical-align:top;padding:2pt 6pt 2pt 0}.small{font-size:9pt;color:#333}
.lead td:last-child{text-align:right;white-space:nowrap}.part{font-variant:small-caps;letter-spacing:.04em;padding-top:8pt;font-weight:600}</style>"""

def esc(s): return html.escape(s, quote=False)

# ---------- page preparation ----------
def clean(t):
    t = re.sub(r'<div class="pend"[^>]*>.*?</div>', '', t, flags=re.S)
    t = re.sub(r'<footer class="g6foot">.*?</footer>', '', t, flags=re.S)
    t = re.sub(r'<nav class="top">.*?</nav>', '', t, flags=re.S)
    t = re.sub(r'<div class="kick">.*?</div>', '', t, flags=re.S)
    return t

def prepare(name, title=None):
    t = clean((SRC / name).read_text(encoding='utf-8'))
    if title:
        t = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + esc(title) + m.group(2), t, count=1, flags=re.S)
    p = PREP / name; p.write_text(t, encoding='utf-8'); return p

def render(pw_page, path, out, margins=MARG):
    pw_page.goto('file://' + str(path.resolve())); pw_page.emulate_media(media='print')
    pw_page.evaluate("window.dispatchEvent(new Event('beforeprint'))"); pw_page.wait_for_timeout(250)
    # widow guard: if the last page holds only a stray line or two, shrink scale slightly until it folds back
    for sc in (SCALE, 0.88, 0.86, 0.84):
        pw_page.pdf(path=str(out), format='A4', margin=margins, scale=sc, print_background=True)
        r = PdfReader(str(out))
        if len(r.pages) < 2 or len((r.pages[-1].extract_text() or '').strip()) > 160:
            break
    return len(r.pages)

def write_html(name, body, head=''):
    p = PREP / name; p.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>%s</title>%s%s</head><body>%s</body></html>' % (esc(TITLE), CSS_FRONT, head, body), encoding='utf-8'); return p

# ---------- constants: front matter ----------
PREFACE = [
 "This book follows one statement of Euler: every positive integer n congruent to 2 modulo 4 is a sum of two positive integers all of whose prime factors are congruent to 1 modulo 4. The integer 1, having no prime factors, qualifies. Chapter 0 describes how the statement arose in the correspondence of Euler and Goldbach and where Euler's own argument stopped.",
 "The route taken here passes through four-square arithmetic, the Hurwitz quaternions, a graph built from supersingular elliptic curves in characteristic two and its spectrum, and a bound on the set of integers that escape a sieve. The spectral bound is where the argument leans on deep published theorems, among them results of Deligne, Codogni and Lido, and Page and Wesolowski. The book states each of these as imported, checks the hypotheses under which they are used, and does not reprove them.",
 "The argument exists in two layers. The classical layer is a written proof that invokes published theorems; it is conditional on those imports and has not been refereed. The formal layer is a Lean development. On 6 December 2026 it had kernel-checked an implication from a precisely stated spectral hypothesis to Euler's statement and, separately, a single-prime Ramanujan–Petersson bound for weight-2 forms on Γ<sub>0</sub>(N); the book keeps those results as dated records. On 7 December 2026 a later Lean build in continuous integration (R10) kernel-checked the theorem F8Final.euler_1747_unconditional by a different route, with only the standard axioms. That verifies one theorem. It does not certify the book, the classical proof or the geometric chapters; it imports a Ramanujan–Petersson development that has not been independently audited; and independent source-level replay, an external dependency audit and specialist review are outstanding. What has been checked, by whom, and what remains, is collected in the sections on Formal Verification Status and the Verification Addendum.",
 "The first eleven chapters give the argument. The later chapters study the same graphs and their geometry for their own sake: spectra, closed walks, zeta functions, modular forms, a hexagonal complex, equivariant Hodge theory, and an alternative route. Each result is labelled by how it is known: proved, computed, imported or open. The reading guide that follows the contents explains the labels.",
 "The figures are part of the mathematics only where their captions say so. Each one states what it shows and what it does not; schematics that draw an unproved or imported identification are marked as conditional. Interactive figures in the electronic edition appear here in their default view.",
 "Errors found in earlier editions are listed in the errata at the end of the book, together with the verification register and the bibliography, which records for each source whether it was obtained, read and audited."]
READING = [
 ("Status labels", None),
 ("Imported", "Established mathematics taken from the literature and used as stated; the book checks hypotheses but does not reprove it."),
 ("Invoked", "A statement used through another source, without the original having been read by the author."),
 ("Proved", "A result of this book, with the proof in the cited chapter or note. “Proved given imports” means the proof is complete once the imported theorems are granted."),
 ("Conditional", "A result that holds only if a stated hypothesis or an imported theorem does."),
 ("Computed", "A computation or observation reproducible from the listed script. It is not a proof."),
 ("Open", "An open question or an unverified step, with what would settle it."),
 ("History", "Historical statements from standard references, to be checked against primary sources."),
 ("Theorem, established physics, illustrative model, hypothesis", "Used in the later parts: a mathematical theorem; a physical mechanism accepted in the literature; a model with stated assumptions, not calibrated to a real system; an original conjecture, untested.")]
READING_TXT = [
 ("Formal and review status", "Three statuses are kept apart throughout: what is a mathematical hypothesis, what an imported theorem, and what has been checked by computation, by the Lean kernel or by an outside reader. “Unrefereed” names a review status; it is not a hypothesis of any argument. The sections on Formal Verification Status and the Verification Addendum record, with run and commit identifiers, what the Lean kernel has accepted and what it has not."),
 ("Figures and evidence", "Every figure carries a caption saying what is drawn and under which assumptions. Figures marked as conditional schematics are drawings of identifications that are imported or not proved here. Sections headed “Derivation and evidence” are collapsed in the electronic edition and printed in full here; they hold the sources, assumptions, verification and limits of the preceding result."),
 ("Notation", "The glossary that follows collects the symbols and conventions of Chapters 0–42. It is cited elsewhere in the book as Appendix B.")]

def colophon_html():
    isbn = ('<p>ISBN %s (Principia Orthogona, complete-series eBook; this volume has no separate ISBN)</p>' % esc(a.isbn)) if a.isbn else ''
    body = """<div style="margin-top:118mm;font-size:9.5pt;line-height:1.45">
<p><b>%s</b><br>%s<br>Principia Orthogona · Book VII · First Edition, December 2026 · Version 1.0</p>
<p>© 2026 %s · Published by G6 LLC<br>Author: %s · ORCID 0009-0000-6496-2186 · research identity: dm3-lab</p>
%s<p>DOI 10.5281/zenodo.24965244 (reserved; becomes citable on publication). Series: https://zenodo.org/communities/principia-orthogona</p>
<p>Licence: CC BY-NC-ND 4.0, https://creativecommons.org/licenses/by-nc-nd/4.0/</p>
<p>Status. Candidate work; not peer reviewed. The Lean verification of 7 December 2026 kernel-checks one theorem and does not certify the book; independent replay, an external audit of the Ramanujan–Petersson dependency and specialist review are outstanding (see the Verification Addendum).</p>
<p>Sources. The architecture of the argument is that of W. Howe, G. Huffman, J. Kohlmeyer and L. Kruer, hexagon:2611.00370v1 (12 November 2026), an unrefereed preprint whose authors state it was produced with OpenAI Codex.</p>
<p>AI assistance. This work was developed by Pablo Nogueira Grossi with substantial assistance from artificial intelligence systems, including Claude (Anthropic) and GPT (OpenAI), under the author's direction. AI assistance contributed to mathematical investigation, computational implementation, formalization, exposition, illustration and editorial review. The author assumes responsibility for the published work.</p>
<p>Typeset from the HTML edition by build_euler_illustrated.py (Chromium print, A4). The checksum of this file is recorded in the deposit's SHA256SUMS.</p></div>""" % (esc(TITLE), esc(SUBT), esc(AUTHOR), esc(AUTHOR), isbn)
    return write_html('colophon.html', body)

def cover_html():
    return write_html('cover.html', """<div style="margin-top:78mm;text-align:center"><div style="font-size:27pt">%s</div>
<div style="font-size:10.5pt;color:#444;margin-top:12pt">%s</div><div style="font-size:11pt;letter-spacing:.1em;margin-top:26pt">%s</div></div>""" % (esc(TITLE), esc(SUBT), esc(AUTHOR)))

def preface_html():
    return write_html('preface.html', '<h1>Preface</h1>' + ''.join('<p>%s</p>' % p for p in PREFACE) + '<p>P. N. G.</p>')

def reading_html():
    rows = ''.join('<tr><td style="width:34mm;font-variant:small-caps;letter-spacing:.03em"><b>%s</b></td><td>%s</td></tr>' % (esc(k), esc(v)) for k, v in READING if v)
    rest = ''.join('<h2>%s</h2><p>%s</p>' % (esc(k), esc(v)) for k, v in READING_TXT)
    return write_html('reading.html', '<h1>Reading Guide</h1><h2>Status labels</h2><table>%s</table>%s' % (rows, rest))

def contents_html(entries):
    rows = []
    for e in entries:
        if e['kind'] == 'part': rows.append('<tr><td class="part" colspan="2">%s</td></tr>' % esc(e['title']))
        else: rows.append('<tr><td>%s</td><td>%s</td></tr>' % (esc(e['title']), e['page']))
    return write_html('contents.html', '<h1>Contents</h1><table class="lead" style="font-size:9.6pt;line-height:1.35">%s</table>' % ''.join(rows))

def addendum_html():
    st = (SRC / 'status.html').read_text(encoding='utf-8'); head = st[:st.find('<main')]
    rows = [("Preflight guard", "pass (52 modules checked, 51 registered hashes)"), ("Chain", "89/89 pass, 0 fail, 0 blocked"),
            ("L9 checkpoint", "artifact 15916696948 (compat key a2d4cdfb9e6b) restored; rp_status PASS"), ("F8Final compile", "return code 0; statement printed verbatim"),
            ("Axioms, per declaration", "RPCert.singlePrimeRP_certified, F8Final.singlePrime_adapter, F8Final.euler_1747_unconditional: only propext, Classical.choice, Quot.sound"),
            ("Statement assertion", "F8Verify.statement_matches: standard axioms; eulerGood_is_A: propext only"),
            ("Control A (wrong residue, n % 4 = 0)", "rejected (type mismatch)"), ("Control B (wrong range, 100 &lt; n)", "rejected (type mismatch)"),
            ("Control C (unauthorised axiom)", "NegC.t depends on [propext, NegC.cheat]; rejected by the axiom allow-list"), ("Gate", "F8VERIFY GATE PASS (single process, 426 ms in-process elaboration)")]
    tab = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (k, v) for k, v in rows)
    body = """<main><h1>Verification Addendum, 7 December 2026 (R10)</h1>
<p><i>Evidence read from the GitHub Actions run page and from the four receipt archives, re-hashed locally. The Lean sources of the run were not independently replayed.</i></p>
<h2>1. The theorem certified</h2>
<p>Lean name: <code>F8Final.euler_1747_unconditional</code>. Statement as printed by the compiler:</p>
<p style="margin-left:8mm"><code>∀ (n : ℕ), n % 4 = 2 → ∃ a b, Euler1747.EulerGood a ∧ Euler1747.EulerGood b ∧ a + b = n</code></p>
<p>Definition: <code>EulerGood a := 0 &lt; a ∧ ∀ p : ℕ, p.Prime → p ∣ a → p % 4 = 1</code> (euler/lean/EulerLean/Euler1747.lean). Both summands are positive and 1 is admissible; this is the set A of Howe–Huffman–Kohlmeyer–Kruer Theorem 1.1. The equality of the two predicates is itself kernel-checked in the run (<code>F8Verify.eulerGood_is_A</code>). Fidelity of the whole statement to the preprint was checked by reading; the preprint is unrefereed.</p>
<h2>2. The run</h2>
<p>Repository TOTOGT/DM3-lab, branch f8-unconditional-euler-ci, commit <code>46c6cae37e560ddeb5f666eb1a7a27baafd91767</code>, workflow run 47867017691, success in 40 min 27 s. Toolchain pins: Lean v4.35.0 (commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc); Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679; RamanujanPetersson dd91d581966c5c49e9b1221afe2530e326718dba; Stacks c496df0d9beea9deaeabcea8492605f9a0a2313b.</p>
<h2>3. Acceptance results</h2><table class="stk" border="1" cellpadding="3">@@TAB@@</table>
<p>Evidence artifacts: f8u-final-evidence (sha256 1d6efeffea3b1d8e4b836e1e4224eb3c7fc562d6074d4bfcd0603033205c5996) and f8u-final-receipt (sha256 0a5f850bab47aa517ec4e2d4a44b085d11dad9fb8e7f629192e14b33405aa816), both original GitHub Actions artifacts of run 47867017691. The deposit's EVIDENCE-MANIFEST lists every file hash.</p>
<h2>4. What this is, and is not</h2>
<p>R10 kernel-verifies one theorem. It does not certify this book. The word “unconditional” here means: no hypothesis beyond the standard axioms and the imported Lean libraries (Mathlib, Stacks, and the Axiom Ramanujan–Petersson development).</p>
<p>The route is the F8 theta lift into that Ramanujan–Petersson development (<code>RPCert.singlePrimeRP_certified</code>), which has not been independently audited. It is not a Lean proof of <code>RPEigenAll</code>; the chain of Chapter 10 through <code>RPEigenAll</code> remains conditional on it. The two routes are distinct.</p>
<p>It does not check the classical proof of Chapters 1–9 or the geometric parts of Chapters 10–43. Those stay conditional on their imports (Codogni–Lido Theorem 2.3.8, the ℓ = 3 case E20, Route D unread by a specialist) and unrefereed. The strict inequality of Codogni–Lido’s Theorem 2.3.8 is imported and its strictness is not audited here; everything downstream uses only |μ| ≤ 2√ℓ, as in HHKK Lemma 3.2 and the Lean single-prime bound.</p>
<h2>5. History kept</h2>
<p>Run 8 failed on a signature check in the gate, a gate defect and not a proof failure. Run 9 failed on a harness timeout. A run on the main branch (run 11) was rejected at preflight, as the guard is designed to do. The 6 December 2026 state (a conditional implication from <code>FullLevelBound</code>; a single-prime bound; no link between them) is the state before <code>F8Final</code> and stays in the register with its date. An accidental overwrite of an earlier receipt file during retrieval is recorded in the evidence package’s audit history.</p>
<h2>6. Outstanding</h2>
<p>Independent source-level replay of the Lean development; an external audit of the Ramanujan–Petersson dependency; specialist mathematical review, including of Route D and of the classical derivation; a refereed account of HHKK Theorem 1.1; permanent archiving of the receipts. These are disclosed and do not prevent deposit.</p></main>""".replace("@@TAB@@", tab)
    p = PREP / 'verification_addendum.html'; p.write_text(clean(head + body + '</body></html>'), encoding='utf-8')
    # head already ends before <main; it contains <body>... keep as is
    return p

# ---------- overlay ----------
def roman(n):
    out = ''
    for v, s in [(10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]:
        while n >= v: out += s; n -= v
    return out

def overlay(reader_pages, labels, headers):
    pdf_pages = []
    for i, pg in enumerate(reader_pages):
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(float(pg.mediabox.width), float(pg.mediabox.height)))
        w = float(pg.mediabox.width)
        if labels[i]: c.setFont('Helvetica', 8); c.setFillGray(.25); c.drawCentredString(w / 2, 28, labels[i])
        if headers[i]: c.setFont('Helvetica', 7.5); c.setFillGray(.4); c.drawCentredString(w / 2, float(pg.mediabox.height) - 30, headers[i][:120])
        c.showPage(); c.save(); buf.seek(0); pg.merge_page(PdfReader(buf).pages[0]); pdf_pages.append(pg)
    return pdf_pages

def main():
    only = set(filter(None, a.only.split(',')))
    secs = []  # body sections
    for k, t, n, f in TOC:
        if k == 'part': continue
        if f == 'INDEX_BIB': secs.append(dict(title=t, file='index.html', bib=True)); continue
        secs.append(dict(title=t, file=f))
        if f == 'status.html': secs.append(dict(title='Verification Addendum, 7 December 2026 (R10)', file='verification_addendum.html', add=True))
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page()
        for s in secs:
            if only and s['file'] not in only: s['pages'] = 0; continue
            if s.get('add'): addendum_html(); src = PREP / 'verification_addendum.html'; prepare_src = src
            elif s.get('bib'):
                t = (SRC / 'index.html').read_text(encoding='utf-8'); i = t.find('<h2>Bibliography with status</h2>')
                head = t[:t.find('<main')]; (PREP / 'bib.html').write_text(clean(head + '<main><h1>Bibliography and Source Status</h1>' + t[i:]), encoding='utf-8')
                SRC_BAK = SRC; src = prepare_from('bib.html')
            else: src = prepare(s['file'], s['title'])
            if s.get('add') or s.get('bib'): s['pages'] = render(pg, PREP / ('verification_addendum.html' if s.get('add') else 'bib.html'), PDFS / (s['file'] + '.pdf'))
            else: s['pages'] = render(pg, src, PDFS / (s['file'] + '.pdf'))
            print(s['file'], s['pages'], flush=True)
        # start pages
        cur = 1
        for s in secs: s['start'] = cur; cur += s['pages']
        entries = []
        for k, t, n, f in TOC:
            if k == 'part': entries.append(dict(kind='part', title=t)); continue
            s = next(x for x in secs if x['title'] == t); entries.append(dict(kind='item', title=t, page=s['start']))
            if f == 'status.html':
                ad = next(x for x in secs if x.get('add')); entries.append(dict(kind='item', title=ad['title'], page=ad['start']))
        fm = [('cover', cover_html()), ('colophon', colophon_html()), ('preface', preface_html()), ('contents', contents_html(entries)), ('reading', reading_html())]
        fpages = []
        for name, p in fm:
            o = PDFS / (name + '.pdf'); n = render(pg, p, o); fpages.append((name, o, n))
        prepare('appB.html', 'Notation (Appendix B)'); on = PDFS / 'notation.pdf'; nn = render(pg, PREP / 'appB.html', on)
        br.close()
    w = PdfWriter(); labels = []; headers = []; marks = []
    idx = 0
    for name, o, n in fpages:
        for pgx in PdfReader(str(o)).pages:
            w.add_page(pgx); idx += 1; labels.append('' if name in ('cover', 'colophon') else roman(idx)); headers.append('')
    for pgx in PdfReader(str(on)).pages:
        w.add_page(pgx); idx += 1; labels.append(roman(idx)); headers.append('Reading Guide · Notation')
    front = idx; start_index = {}
    for s in secs:
        if not s['pages']: continue
        start_index[s['file']] = idx
        for j, pgx in enumerate(PdfReader(str(PDFS / (s['file'] + '.pdf'))).pages):
            w.add_page(pgx); labels.append(str(s['start'] + j)); headers.append('' if j == 0 else s['title']); idx += 1
        marks.append((s['title'], start_index[s['file']]))
    pages = overlay(list(w.pages), labels, headers)
    # links
    fixed = unresolved = 0; basemap = {k.replace('.html', ''): v for k, v in start_index.items()}
    for pg_ in w.pages:
        for an in (pg_.get('/Annots') or []):
            ob = an.get_object(); act = ob.get('/A')
            if not act: continue
            uri = act.get_object().get('/URI')
            if uri and ('file://' in uri or not re.match(r'https?:|mailto:', uri)):
                m = re.search(r'([A-Za-z0-9_]+)\.html', uri)
                tgt = basemap.get(m.group(1)) if m else None
                if tgt is not None:
                    ob[NameObject('/A')] = DictionaryObject({NameObject('/S'): NameObject('/GoTo'), NameObject('/D'): ArrayObject([w.pages[tgt].indirect_reference, NameObject('/Fit')])}); fixed += 1
                else: unresolved += 1
    for t_, i_ in marks: w.add_outline_item(t_, i_)
    w.add_metadata({'/Title': TITLE + ': ' + SUBT, '/Author': AUTHOR, '/Subject': 'Euler 1747: an illustrated mathematical and computational investigation with a verification register. First Edition, December 2026, version 1.0.',
                    '/Keywords': "Euler's conjecture; additive number theory; restricted prime factors; Hurwitz quaternions; Hecke operators; supersingular isogeny graphs; Ramanujan-Petersson; Lean 4; formal verification",
                    '/Creator': 'build_euler_illustrated.py (Chromium print; reportlab; pypdf)', '/Producer': 'pypdf'})
    outp = OUT / 'Euler_Illustrated.pdf'; w.write(str(outp))
    b = outp.read_bytes()
    print(json.dumps(dict(pages=len(w.pages), front_pages=front, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), md5=hashlib.md5(b).hexdigest(), links_rewritten=fixed, links_unresolved=unresolved,
                          sections=[(s['file'], s['start'], s['pages']) for s in secs]), indent=1))

def prepare_from(name):
    return PREP / name

if __name__ == '__main__': main()
