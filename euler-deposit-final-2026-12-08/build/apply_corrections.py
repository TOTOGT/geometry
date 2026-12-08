#!/usr/bin/env python3
"""Apply the approved pre-deposit corrections to a working copy of euler-illustrated/ HTML.
Each edit is (file, loose-text-pattern, replacement, min_count). Patterns are plain text; whitespace
and inline tags between words are tolerated. A miss is an error, so the script is its own audit.
Usage: apply_corrections.py <dir> [--log corrections.log]"""
import re, sys, json, pathlib
D = pathlib.Path(sys.argv[1]); LOG = []
R10 = ("R10, 7 Dec 2026: <code>F8Final.euler_1747_unconditional</code> is kernel-checked in CI "
       "(run 47867017691, commit 46c6cae37e560ddeb5f666eb1a7a27baafd91767) with only the standard axioms, by the F8 route; "
       "it imports a Ramanujan–Petersson development that has not been independently audited, and it does not certify this book "
       "(see the Verification Addendum)")
def loose(p):
    toks = re.split(r'\s+', p.strip()); parts=[]
    for t in toks: parts.append(re.escape(t))
    return r'(?:\s|<[^>]*>)*'.join(parts) if False else r'\s+'.join(parts)
def edit(f, pat, rep, n=1, raw=False):
    p = D/f; t = p.read_text(encoding='utf-8')
    rx = re.compile(pat if raw else loose(pat))
    new, c = rx.subn(lambda m: rep, t)
    if c < n: print('MISS', f, '|', pat[:70], 'found', c); LOG.append(('MISS',f,pat,c)); return
    p.write_text(new, encoding='utf-8'); LOG.append(('OK',f,pat,c))
# --- 1. status boilerplate (kind A) ---
BP = "Formal status: see the Formal Verification Status section and the Verification Addendum (R10, 7 Dec 2026). The classical and geometric arguments of this chapter stay conditional on their imports."
for f in ['ch3','ch4','ch5','ch8','ch9','errata_v13','final_verdicts','referee_package']:
    edit(f+'.html', "Formal status: see the Formal Verification Status section; unconditional certification is not claimed.", BP)
edit('ch10.html', "Formal status: see the Lean status box above; unconditional certification is not claimed.", BP.replace('Formal Verification Status section and the ','Formal Verification Status section and the '))
# --- 2. HHKK identifier ---
edit('ch0.html', r'(<span class="tag t-hh">HHKK</span>) arXiv:2611\.00370 \(unrefereed\)', lambda m: None, 1) if False else None
_p=D/'ch0.html'; _t=_p.read_text(encoding='utf-8'); _n=_t.count('</span> arXiv:2611.00370 (unrefereed)'); assert _n==1,_n; _p.write_text(_t.replace('</span> arXiv:2611.00370 (unrefereed)','</span> hexagon:2611.00370v1 (12 Nov 2026; unrefereed preprint)'),encoding='utf-8'); LOG.append(('OK','ch0.html','arXiv->hexagon',1))
# --- 3. statement precision ---
edit('ch0.html', "every n ≡ 2 mod 4 is a sum of two numbers all of whose prime factors are ≡ 1 mod 4", "every positive integer n ≡ 2 mod 4 is a sum of two positive integers all of whose prime factors are ≡ 1 mod 4; the integer 1 qualifies, so 2 = 1 + 1")
edit('conclusion.html', "every n≡2 (mod 4) is a sum of two integers all of whose prime factors are ≡1 (mod 4)", "every positive integer n≡2 (mod 4) is a sum of two positive integers all of whose prime factors are ≡1 (mod 4) (1 qualifies)")
edit('ch1.html', "Euler asserted in 1747 that every number of the form 4k+2 is a sum of two numbers whose prime factors are all of the form 4k+1.", "Euler asserted in 1747 that every number of the form 4k+2 is a sum of two positive integers whose prime factors are all of the form 4k+1 (1 qualifies, having no prime factors).")
# --- 4. Lemmermeyer coverage: narrower documented reading ---
edit('ch0.html', "read in full for this draft. Letter numbers", "introduction, letter tables and closing remark read; the middle sections were not read in full. Letter numbers")
edit('ch0.html', "We audited his identities and his induction (§4–5 below).", "We audited the identities and the induction as restated in §4–5 below.")
for f in sorted(p.name for p in D.glob('*.html')):
    t=(D/f).read_text(encoding='utf-8'); ch=False
    for m in re.finditer(r'<tr>(?:(?!</tr>).)*Lemmermeyer(?:(?!</tr>).)*</tr>', t, re.S):
        row=m.group(0)
        if re.search(r'>\s*in full\s*<', row):
            new=re.sub(r'>\s*in full\s*<','>introduction, letter tables, closing remark<',row); t=t.replace(row,new); ch=True; LOG.append(('OK',f,'lemmermeyer row in full',1))
    if ch: (D/f).write_text(t,encoding='utf-8')
# --- 5. Lean status, kind A/B (see register 1 and 11) ---
edit('ch1.html', "Lean: a conditional implication and a single-prime bound are kernel-checked; the link between them is not written, so no unconditional certification is claimed.",
     "Lean: on 6 Dec 2026 a conditional implication and a single-prime bound were kernel-checked and the link between them was not written (dated record, kept). " + R10 + ".")
edit('ch1.html', "Its unconditional proof in Lean is <b>pending</b> (two routes in progress", "Its unconditional proof in Lean is <b>pending</b> (R10 did not take this route; two routes in progress")
edit('ch2.html', "a stated hypothesis whose unconditional proof is pending.", "a stated hypothesis whose unconditional proof is pending. The statement of Euler 1747 is reached without it by a separate route (" + R10 + ").")
edit('ch2.html', "(stated, unconditional proof pending); end-to-end certification not claimed;", "(stated, unconditional proof pending); end-to-end Lean theorem by the separate F8 route: " + R10 + ";")
edit('ch6.html', "its unconditional proof is pending (L9 is compiling and is not certification).", "its unconditional proof is pending (L9 passed its computational gate on 5 Dec 2026, run 47476476241, and its checkpoint was reused by R10; independent review pending).")
edit('ch26.html', "is open and awaits an approved specification.", "was open as of 2 Dec 2026 (dated snapshot); the assembly of the unconditional theorem was later done by the F8 route (" + R10 + "), while the discharge of RPEigenAll remains open.")
edit('ch9.html', "End-to-end Lean certification remains <b>pending</b> (Chapter 10).", "End-to-end Lean certification of this classical derivation remains <b>pending</b>; the separate Lean theorem of R10 is described in Chapter 10 and the Verification Addendum.")
edit('ch17.html', "classical proof reported complete subject to external review; formal certification pending.", "classical proof reported complete subject to external review; formal certification of that derivation pending (the R10 Lean theorem is separate; see the Verification Addendum).")
edit('appD.html', "formal certification is pending.", "formal certification of the classical derivation is pending; the R10 Lean theorem (7 Dec 2026) is a separate result, see the Verification Addendum.")
edit('appD.html', "<b>Pending.</b> <code>RPEigenAll</code> is not formalised.", "<b>Pending for the RPEigenAll route; the F8 route is kernel-checked in CI (R10, 7 Dec 2026).</b> <code>RPEigenAll</code> is not formalised.")
edit('appD.html', "(L9 and L10a receipts; the link between them is not formalized)", "(L9 and L10a receipts; the link between them was not formalized on 6 Dec 2026; see also the R10 receipt)")
edit('final_verdicts.html', "<b>Pending.</b></td><td>RPEigenAll is not formalized.", "<b>Pending for the RPEigenAll route; F8 route certified in CI (R10).</b></td><td>RPEigenAll is not formalized. <b>Update, 7 Dec 2026 (R10):</b> the theorem <code>F8Final.euler_1747_unconditional</code> is kernel-checked in CI by a different route; see the Verification Addendum for scope and limits.")
edit('note_n_spectral.html', "Formal certification of the Euler theorem: the conditional implication is kernel-checked and the unconditional theorem is not certified (see Status).", "Formal certification of the Euler theorem: the 6 Dec 2026 state (conditional implication kernel-checked; unconditional theorem not certified) is kept as a dated record; R10 of 7 Dec 2026 later kernel-checked the Lean theorem by a different route (see the Verification Addendum).")
edit('note_o_ramified.html', "<b>conditional; unconditional formal certification not claimed</b> (Lean chain on <code>EDd6.RPEigenAll</code>)", "<b>conditional on these inputs</b> (Lean chain on <code>EDd6.RPEigenAll</code>; the separate F8 route is kernel-checked, R10, 7 Dec 2026)")
edit('note_o_ramified.html', "Euler's unconditional formal certification is not claimed.", "the R10 Lean theorem of 7 Dec 2026 is a separate result (see the Verification Addendum).")
edit('index.html', "unconditional formal certification not claimed.", "Lean status: see the Verification Addendum (R10, 7 Dec 2026).")
edit('index.html', "is the open link between L9 and L10a and is not achieved.", "was the open link between L9 and L10a on 6 Dec 2026; the Lean theorem of R10 (7 Dec 2026) reaches Euler's statement by the F8 route.")
edit('ch7.html', "the link between them is not formalized, so nothing on this page is Lean-certified.", "the link between them was not formalized on 6 Dec 2026 (R10 of 7 Dec 2026 later reached Euler's statement by a separate route); nothing on this page is Lean-certified.")
# --- 6. status.html (Formal Verification Status) ---
edit('status.html', "<b>Bottom line.</b> Unconditional Euler 1747 is <b>not established</b>. Lean kernel-verifies a conditional implication (FullLevelBound &#8658; Euler 1747, on two toolchains) and, separately, a single-prime weight-2 Ramanujan&ndash;Petersson bound for &Gamma;<sub>0</sub>(N); the formal link between them is not yet written, so FullLevelBound remains an explicit hypothesis. The classical argument for that bound is written out but has had no specialist review.",
     "<b>Bottom line (updated 7 Dec 2026).</b> " + R10 + ". Independent source-level replay, an external audit of the Ramanujan&ndash;Petersson dependency and specialist mathematical review are outstanding. <b>State on 6 Dec 2026 (kept as a dated record):</b> Lean kernel-verified a conditional implication (FullLevelBound &#8658; Euler 1747, on two toolchains) and, separately, a single-prime weight-2 Ramanujan&ndash;Petersson bound for &Gamma;<sub>0</sub>(N); the formal link between them was not yet written. The classical argument is not refereed and has had no specialist review.", raw=False)
edit('status.html', "Until it is written and checked, the unconditional theorem is not certified.", "Until it is written and checked, the classical route to the unconditional theorem is not certified (6 Dec 2026 state; the F8 route was kernel-checked in R10, 7 Dec 2026).")
# --- 7. spectral inequality: only <= is used downstream ---
_p=D/'note_n_spectral.html'; _t=_p.read_text(encoding='utf-8'); assert _t.count('weight 2: |μ_ℓ|<2√ℓ on W')==1; _p.write_text(_t.replace('weight 2: |μ_ℓ|<2√ℓ on W','weight 2: |μ_ℓ|≤2√ℓ on W'),encoding='utf-8'); LOG.append(('OK','note_n_spectral.html','strict->nonstrict',1))
edit('appB.html', "Theorem A: |μ| &lt; 2√ℓ on W.", "Theorem A: |μ| &lt; 2√ℓ on W (strict form is Codogni–Lido&rsquo;s, imported; strictness not audited here; everything downstream uses only |μ| ≤ 2√ℓ, as in HHKK Lemma 3.2 and the Lean bound).")
edit('appB.html', "HHKK Prop 3.1.", "HHKK Prop 3.1 (eq. 3.1), for n = 2m, m odd, every prime divisor of m ≡ 3 (mod 4), R(n) = 24σ(m).")
bad=[l for l in LOG if l[0]=='MISS']
pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'corrections.log').write_text(json.dumps(LOG,ensure_ascii=False,indent=1))
print(len(LOG)-len(bad),'ok;',len(bad),'missed'); sys.exit(1 if bad else 0)
