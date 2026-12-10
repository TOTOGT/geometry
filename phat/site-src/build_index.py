from common import *

def arch_svg():
    def box(x, y, w, h, lines, cls='box', bold=False):
        s = '<rect class="%s" x="%d" y="%d" width="%d" height="%d" rx="3"/>' % (cls, x, y, w, h)
        for i, t in enumerate(lines):
            fw = ' font-weight="600"' if (i == 0 and bold) else ''
            cl = '' if i == 0 else ' class="mut"'
            s += '<text x="%d" y="%d" text-anchor="middle" font-size="12"%s%s>%s</text>' % (x + w / 2, y + 19 + i * 15, fw, cl, E(t))
        return s
    def arrow(x1, y1, x2, y2, lab=None, dash=False, lx=None, ly=None):
        s = '<line class="ln" x1="%d" y1="%d" x2="%d" y2="%d" marker-end="url(#ah)"%s/>' % (x1, y1, x2, y2, ' stroke-dasharray="4 3"' if dash else '')
        if lab: s += '<text x="%d" y="%d" font-size="11" class="mut" text-anchor="middle">%s</text>' % (lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 - 5, E(lab))
        return s
    o = ['<svg viewBox="0 0 760 430" role="img" aria-labelledby="archT archD"><title id="archT">PHAT architecture</title>',
         '<desc id="archD">One object has three representations, SLU, mathematical notation and Lean. A decoder resolves each to one canonical statement using a context-aware symbol registry. Agreement is checked in Python. An encoder and reconstruction loop preserves identity. Elaboration emits Lean, and the Lean kernel verifies the statements and proofs.</desc>',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--mut)"/></marker></defs>']
    # column titles
    o.append('<text x="4" y="56" font-size="13" font-weight="700">1</text>')
    o.append(box(30, 28, 200, 50, ['SLU', 'controlled spoken language'], bold=True))
    o.append(box(290, 28, 200, 50, ['Mathematical notation', 'ordinary symbols'], bold=True))
    o.append(box(540, 28, 200, 50, ['Lean', 'statement and proof text'], bold=True))
    o.append('<text x="4" y="158" font-size="13" font-weight="700">2</text>')
    o.append(box(110, 122, 540, 62, ['Decoder to one canonical statement', 'symbols resolved by context; ambiguity and collisions are errors'], bold=True))
    for cx in (120, 380, 640): o.append(arrow(cx, 78, 380 if cx == 380 else (260 if cx == 120 else 500), 122))
    o.append('<text x="4" y="262" font-size="13" font-weight="700">3</text>')
    o.append(box(20, 226, 270, 62, ['Identity registry', 'stable ids, contexts, dependencies'], bold=True))
    o.append(box(470, 226, 270, 62, ['Encoder (families) and decoder', 'D(E(X)) equals X, including ids'], bold=True))
    o.append(arrow(380, 184, 155, 226)); o.append(arrow(380, 184, 605, 226))
    o.append(arrow(470, 262, 290, 262, 'reconstruction', False, 380, 256))
    o.append(arrow(290, 276, 470, 276, None, True))
    o.append('<text x="4" y="362" font-size="13" font-weight="700">4</text>')
    o.append(box(110, 330, 250, 56, ['Elaboration', 'emitted Lean, Iff.rfl identity checks'], bold=True))
    o.append(box(420, 330, 230, 56, ['Lean kernel', 'checks statements and proofs; axiom report'], bold=True))
    o.append(arrow(605, 288, 235, 330)); o.append(arrow(360, 358, 420, 358))
    o.append('<text x="380" y="414" font-size="11" class="mut" text-anchor="middle">Not covered by any step: whether the SLU or notation text means to a human what the Lean statement says.</text>')
    o.append('</svg>')
    return ''.join(o)

def status_cell(t, k):
    return '<span class="tag t-%s">%s</span>' % (k, t)

def build():
    A10 = total('synthetic squares N=10000', 'A_explicit_lean'); B10 = total('synthetic squares N=10000', 'B_optimized_lean'); D10 = total('synthetic squares N=10000', 'D_auto_phat')
    A100 = total('synthetic squares N=100000 (sizes only, Lean not run)', 'A_explicit_lean'); B100 = total('synthetic squares N=100000 (sizes only, Lean not run)', 'B_optimized_lean'); D100 = total('synthetic squares N=100000 (sizes only, Lean not run)', 'D_auto_phat')
    demoA = total('demo (A+B)', 'A_explicit_lean'); demoD = total('demo (A+B)', 'D_auto_phat')
    g1, g2, t, m = chart_lean()
    p = head('PHAT: an experimental formal language for cumulative mathematical knowledge',
             'Research question, implementation, measured results and unfavorable results for PHAT, an experimental formal language built on Lean. Independent research prototype, v0.2.', 'index.html')
    p += """
<h1>PHAT: an experimental formal language for cumulative mathematical knowledge</h1>
<p class="byline">Pablo Nogueira Grossi, founder and independent researcher, dm3-lab. Research prototype v0.2, 9 December 2026. Scale-experiment section added 10 December 2026.</p>
<p class="status"><strong>Review status.</strong> Preliminary audit completed; remediation verification pending. No independent reproduction of the Lean results and no human expert review has taken place yet. See <a href="#review">the evidence by review level</a>.</p>

<div class="q">
<p><strong>Question.</strong> Once mathematical knowledge has been formally verified, can it become part of a cumulative language that makes subsequent mathematical discovery more efficient?</p>
<p>The ultimate ambition is not the compression of mathematical files. It is the compression of the known, so that intelligence can concentrate on the unknown.</p>
</div>

<p>PHAT is a testbed for that question, built on Lean. Lean is the verification foundation: every PHAT statement that is checked is checked by the Lean kernel, and nothing here competes with Lean or Mathlib. What PHAT adds, as an experiment, is a layer above verified statements: every object carries three native and mutually checked representations, a stable identity with explicit levels of sameness, and a compact encoding. The project asks whether such a layer pays for itself, and the measurements below say it does not yet on size.</p>
<p class="toc"><a href="#motivation">Motivation</a><a href="#today">Implemented today</a><a href="#arch">Architecture</a><a href="#example">Worked example</a><a href="#results">Results</a><a href="#against">Against PHAT</a><a href="#scale">Scale to 100M</a><a href="#props">Six properties</a><a href="#open">Open questions</a><a href="#access">Access</a><a href="#review">Review status</a></p>

<h2 id="motivation">Motivation</h2>
<p>Formalized mathematics accumulates in libraries that are large and correct, and that are hard to read, query and reconcile across authors. A statement may exist in several libraries under different names; the same symbol may mean different things in different areas (the letter <span class="eq">π</span> is a constant in geometry and the prime-counting function in number theory); and the connection between a formal statement and the sentence a mathematician would say is held in no checked artifact. If cumulative formalization is to reach the scale of mathematics as a whole, these become engineering costs that can be measured. PHAT is a small, inspectable system for measuring them. The long-term objective is the scale. What exists today is the testbed.</p>

<h2 id="today">What PHAT implements today</h2>
<p>Names are fixed. PHAT is the formal language; <code>.ckfu</code> is its source file extension; SLU is its controlled spoken language; PHAT Lean is the Lean implementation and verification layer.</p>
<ul>
<li><strong>Language and interpreter.</strong> A grammar, parser and deterministic decoder in the Python standard library. Three dimensions of an object (SLU, mathematical notation, Lean) decode to one canonical statement. Eleven error codes, eleven negative controls, 51 tests.</li>
<li><strong>Identity.</strong> A registry of symbols resolved by context, with a directed context graph and no shadowing, and relation levels (syntactic, definitional, proved equivalence, analogy) that must carry matching evidence.</li>
<li><strong>Identity-preserving codec (v0.2).</strong> An encoder that compresses repeated shapes into families and a decoder that reconstructs the original objects with their ids, so that decoding an encoding returns the source.</li>
<li><strong>Verification gate.</strong> A fail-closed script that elaborates the emitted Lean with Lean 4.32.0, compares the declaration inventory, restricts axioms to <code>propext</code>, <code>Classical.choice</code> and <code>Quot.sound</code>, and confirms that each negative control fails for its stated reason.</li>
<li><strong>Four-architecture benchmark.</strong> Explicit Lean, optimized Lean, manual PHAT and automatic PHAT, checked equivalent in Python and in Lean.</li>
<li><strong>Lean-native prototype and Mathlib pilot.</strong> An 84-line Lean implementation of the three-dimension check, and 28 objects bound to Mathlib constants at tag v4.32.0 with two bridge theorems.</li>
</ul>

<h2 id="arch">Architecture</h2>
<figure>""" + arch_svg() + """
<figcaption>Figure 1. Rows: (1) one object in three native representations; (2) decoding; (3) identity registry and the encode and reconstruct loop; (4) elaboration and the kernel. Rows 2 and 3 run in the Python reference interpreter; row 4 is Lean 4.32.0. Only the kernel in row 4 verifies mathematical content. Nothing checks SLU against human understanding.</figcaption>
</figure>

<h2 id="example">A worked example</h2>
<p>One object, from a six-row family in context <code>arith</code>, decoded by the v0.2 interpreter (recorded output, run on the author's machine):</p>
<div class="tw"><table>
<tr><th>Identity</th><td><code>square_value_2</code> in context <code>arith</code>; depends on symbol <code>arith.sq</code></td></tr>
<tr><th>SLU</th><td>the square of 3 is equal to 9</td></tr>
<tr><th>Mathematical notation</th><td class="eq">sq(3) = 9</td></tr>
<tr><th>Lean</th><td><code>PhatDemo.sq 3 = 9</code>, proof <code>by decide</code></td></tr>
</table></div>
<p>The source file states the family once: <code>family square_value in arith : "sq({0}) = {1}" rows (1, 1) (2, 4) (3, 9) (4, 16) (5, 25) (6, 36) proof "by decide";</code>. Expanded to six explicit objects the text is 973 bytes; the family form is 193 bytes. Re-encoding the expansion and comparing with the original gives no differences in ids, contexts, statements or proofs (<code>equiv.diff</code> is empty). The <a href="demo.html">demonstration</a> shows this object, and the cases the interpreter rejects, with the origin of each result labeled.</p>

<h2 id="results">Results that hold</h2>
<div class="tw"><table>
<tr><th>Result</th><th>Where</th><th>Status</th></tr>
<tr><td>29 theorems of the v0.1 corpus elaborate in Lean 4.32.0 with allowed axioms; four deliberate breakages fail for the intended reasons.</td><td><a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/LEAN-VERIFICATION-SCOPE-v0.1.md">scope note</a></td><td>""" + status_cell('tested, author and CI', 'ok') + """</td></tr>
<tr><td>85 theorems across the v0.2 corpora elaborate with allowed axioms.</td><td><a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/CLAIMS-REGISTER.md">claim 9</a></td><td>""" + status_cell('tested, author and CI', 'ok') + """</td></tr>
<tr><td>The four architectures have identical declaration inventories, statement types and axiom sets in Lean on every corpus tested (27 to 10,000 objects).</td><td><a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/results/benchmark-v02.json">benchmark-v02.json</a></td><td>""" + status_cell('tested, author', 'ok') + """</td></tr>
<tr><td>Decoding then encoding then decoding returns the source, ids included, on every corpus.</td><td><a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/CLAIMS-REGISTER.md">claim 7</a></td><td>""" + status_cell('tested, author', 'ok') + """</td></tr>
<tr><td>Ambiguous symbols, identity collisions, unresolved symbols and altered statements are rejected by the interpreter; Lean rejects the four breakages tested.</td><td><a href="demo.html">demonstration</a></td><td>""" + status_cell('tested, author and CI', 'ok') + """</td></tr>
<tr><td>28 Mathlib-bound objects elaborate against Mathlib v4.32.0; two bridge theorems equate this project's definitions with Mathlib's.</td><td><a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/MATHLIB-PILOT.md">pilot note</a></td><td>""" + status_cell('tested, author and CI', 'ok') + """</td></tr>
</table></div>
<p class="small">Statuses use the project's claims register: tested means run and passed, with the place and the party stated there. The corpora were written by the project author.</p>

<h2 id="bench">Size, fairly measured</h2>
<p><strong>Optimized Lean is smaller than PHAT at every size measured, with the decoder counted.</strong> At 10,000 repetitive objects automatic PHAT is %s bytes against %s for optimized Lean (%.2f times) and %s for explicit Lean (%.2f times). At 100,000 objects the ratios are %.2f and %.2f. On the project's own 27-object demo corpus PHAT is %s bytes and explicit Lean is %s. PHAT is smaller than naive, explicit Lean from about 1,000 repetitive objects upward in this synthetic corpus (84,063 against 46,789 bytes at 1,000), and the comparison that matters is optimized Lean, which a Lean user can write with one metaprogram per repeated shape. PHAT does not outperform it on bytes, and this page does not claim that it does.</p>
""" % (fmt(D10), fmt(B10), D10 / B10, fmt(A10), D10 / A10, D100 / B100, D100 / A100, fmt(demoD), fmt(demoA))
    p += '<figure>' + chart_bytes() + """<figcaption>Figure 2. Total bytes against corpus size (synthetic repetitive corpus; PHAT totals include the 32,371-byte decoder source and the 837-byte prelude; neither the Python interpreter nor the Lean toolchain is counted for any variant; Lean not run at 100,000). Source: <code>benchmark-v02.json</code>. Manual PHAT (C) coincides with D within 0.1 percent and is omitted from the plot, not from the <a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/results/BENCHMARK-v02.md">table</a>.</figcaption></figure>"""
    p += '<figure>' + chart_ratio() + """<figcaption>Figure 3. The same data as ratios (PHAT over B optimized Lean, PHAT over A explicit Lean). The PHAT line against optimized Lean stays above 1 at every size; against explicit Lean it crosses below 1 near a thousand objects.</figcaption></figure>"""
    p += """<figure><div style="display:flex;flex-wrap:wrap;gap:12px"><div style="flex:1 1 300px;min-width:0">""" + g1 + '</div><div style="flex:1 1 300px;min-width:0">' + g2 + """</div></div>
<figcaption>Figure 4. Lean cost at 10,000 objects (A explicit Lean, B optimized Lean, PHAT-emitted Lean), one machine, median of three runs. PHAT-emitted Lean takes %.1f s against %.1f s for explicit Lean, because each object carries an <code>Iff.rfl</code> identity check. Optimized Lean needs %.0f MB at peak against %.0f MB. Decoding 100,000 objects takes 2.8 s and 946 MB; Lean was not run at 100,000.</figcaption></figure>
<details><summary>Data table behind Figures 2 to 4</summary><div class="tw"><table>
<tr><th>corpus</th><th class="n">objects</th><th class="n">A explicit Lean</th><th class="n">B optimized Lean</th><th class="n">C manual PHAT</th><th class="n">D automatic PHAT</th></tr>""" % (t[2], t[0], m[1], m[0])
    for r in B['rows']:
        s = r['sizes']
        p += '<tr><td>%s</td><td class="n">%s</td>' % (E(r['corpus']), fmt(r['objects'])) + ''.join('<td class="n">%s</td>' % fmt(s[k]['total_bytes']) for k in ('A_explicit_lean', 'B_optimized_lean', 'C_manual_phat', 'D_auto_phat')) + '</tr>'
    p += """</table></div><p class="small">Total bytes with infrastructure counted, from <code>benchmark-v02.json</code> (generator: <code>make_benchmark_md.py</code>). Compressed (zlib, xz) and artifact-only tables are in <a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/results/BENCHMARK-v02.md">BENCHMARK-v02.md</a>.</p></details>

<h2 id="against">Results unfavorable to PHAT</h2>
<ul>
<li><strong>Optimized Lean is smaller at every size tested</strong> (1.46 times at 10,000 objects and 1.20 times at 100,000, whole infrastructure). Claim 12 in the register is marked negative for PHAT; claim 13, that PHAT outperforms optimized Lean, is marked not shown.</li>
<li><strong>The decoder is a fixed cost of 32,371 bytes</strong>, and it is most of the total on every corpus below 10,000 objects. On the demo corpus PHAT is about nine times larger than explicit Lean.</li>
<li><strong>PHAT-emitted Lean doubles Lean time</strong> at 10,000 objects (56.4 s against 26.9 s).</li>
<li><strong>Lean accepts a misleading SLU sentence.</strong> A theorem whose SLU comment says "pi is at most 2" while the Lean statement says <code>PhatDemo.piApprox ≥ 3</code> elaborates without complaint. The Python interpreter catches this class of error only for SLU inside its controlled fragment, and no step tests whether a human reads the SLU as intended.</li>
<li><strong>Earlier claims were narrower than they looked.</strong> The v0.1 advantage of 3.1 times at 100,000 objects was against a naive Lean baseline. Both series are kept on the <a href="research-record.html">research record</a>.</li>
<li><strong>Not tested:</strong> readability by human readers; independent corpora; Lean timings beyond 10,000 objects.</li>
</ul>

<h2 id="scale">Scale experiment: 100 million generated objects</h2>
<p>A preregistered experiment stored, verified and queried generated corpora of 1,000,000, 10,000,000 and 100,000,000 objects on one shared two-CPU machine. The corpora are synthetic and deterministic, not real mathematics. Two workloads are reported: <em>new10</em> (one new symbol per ten objects) and <em>reuse</em> (256 symbols however large the corpus). Everything below is from the <a href="https://github.com/TOTOGT/geometry/blob/9d7ae37/phat/scale-100m/REPORT.md">frozen report</a> (commit <code>9d7ae37</code>, <a href="https://github.com/TOTOGT/geometry/pull/14">draft PR 14</a>, evidence only). The experiment tests whether PHAT can retrieve a theorem's prerequisites and reconstruct exact input at scale. It does not test whether PHAT helps discovery (hypothesis H5, untested).</p>
<h3>What both 100M stores passed</h3>
<ul>
<li><strong>Integrity:</strong> the SQLite integrity check passed on all 100 partitions of both stores (100,000,000 objects each; 166,425,373 edges in new10 and 176,193,425 in reuse).</li>
<li><strong>Graph checks:</strong> no cycle violations and no dangling dependencies in either store.</li>
<li><strong>Fidelity:</strong> every one of the 100,000,000 objects in each store matched the generator's oracle, with no mismatches.</li>
<li><strong>Reconstruction:</strong> byte-identical. For new10 the whole 6,275,446,039-byte corpus was compared as one stream. For reuse (6,089,450,121 bytes) the comparison was made partition by partition (100 of 100 identical) after repeated sandbox restarts, so its digest is per partition and cannot be compared with the new10 whole-stream digest.</li>
</ul>
<p class="small">These are results on the tested workloads at the tested scales. Lean was elaborated only on the new10 shards that were actually built; no kernel verification is claimed for the other objects.</p>
<h3>Three outcomes that did not favor PHAT or remain open</h3>
<div class="tw"><table>
<tr><th>Outcome</th><th>Measurement</th><th>Status</th></tr>
<tr><td><strong>Cold retrieval versus the preregistered 3x criterion.</strong> The criterion: the median cold latency of fetching a dependency closure at 100M must be within 3 times the 1M figure for the same closure-size bin.</td><td>Failed in both 100M runs. First run (contended): 8.1, 4.0, 4.9 and 4.9 times the 1M figure across the four closure sizes. Clean rerun on a quiet machine: 17.3, 7.8, 7.3 and 6.4 times. The 10M run passed (1.3 to 1.9 times). The clean rerun was slower, so contention does not explain the miss.</td><td>""" + status_cell('criterion failed', 'bad') + """</td></tr>
<tr><td><strong>Storage, new10 workload at 100M.</strong></td><td>PHAT store 11.02 GB against 7.85 GB for the Lean-side shards plus index, 40.4 percent more. This is one workload at one scale and one Lean-side variant; the optimized-Lean variant was not built at 100M. It is not a statement about other workloads or about PHAT as an architecture.</td><td>""" + status_cell('larger than Lean side', 'bad') + """</td></tr>
<tr><td><strong>Retrieval compared with Lean at 100M.</strong></td><td>The quiet-machine rerun covered the PHAT side only, so there is no like-for-like Lean comparison at 100M. At 1M and 10M the two were close.</td><td>""" + status_cell('inconclusive', 'warn') + """</td></tr>
</table></div>
<figure><a href="scale-results/PHAT-scale-performance.png"><img src="scale-results/PHAT-scale-performance.png" alt="Three panels. A, storage: at 100 million objects the PHAT store is 11.02 GB for new10 and 10.80 GB for reuse, against 7.85 GB for the new10 Lean-side shards and index. B, cold retrieval latency as a multiple of the 1 million object run for four closure sizes: the 10 million run is 1.3 to 1.9 times, the two 100 million runs are 4.0 to 8.1 and 6.4 to 17.3 times, above the preregistered 3 times line. C, reuse workload cold latency at 10 and 100 million objects, with build throughput." style="width:100%;height:auto;display:block" width="3200" height="1800"></a>
<figcaption>Figure 5 (select the image for full size). Measured results of the scale series, from the frozen report. The dashed line in panel B is the preregistered criterion, not a measurement. Values not recorded (Lean-side storage at 1M and 10M, a 1M reuse retrieval run) are absent, not interpolated. Data: <a href="scale-results/scale-data.csv">scale-data.csv</a>; generator: <a href="scale-results/make_scale_chart.py">make_scale_chart.py</a>, which reads byte-identical copies of the pinned result files in <code>scale-results/source</code>.</figcaption></figure>
<h3>Interruptions and limits</h3>
<p>The sandbox restarted five times during the series and killed background jobs each time. The recorded build time for the 100M new10 corpus covers only the resumed run, so no whole-build rate is reported for it and it cannot be compared with the reuse build. The reuse retrieval benchmark ran before that store's verification had finished; the verification later passed. Results are single runs except the two 100M new10 retrieval runs, whose cold figures differ by 1.3 to 2.2 times. Details and the timeline are in the <a href="https://github.com/TOTOGT/geometry/blob/9d7ae37/phat/scale-100m/REPORT.md">report</a>.</p>
<h3>Incremental re-verification is not solved</h3>
<p>After a definition changes, which declarations must be checked again? On a 6,000-object sample with five mutated definitions, the reverse closure of the dependency edges declared in the store contained every object Lean actually flagged (no misses in five of five), but it also flagged unaffected objects in three of five (9, 2 and 15 extra, against 44, 11 and 33 predicted). Edges extracted from Lean's own proof terms were not sufficient: that closure missed objects in two of five cases (2 and 1 objects), and proof-term edges alone missed objects in all five. The extracted edges fail because Lean erases the references that programme nodes make. Those declared programme dependencies cannot be enforced or checked by Lean, and five mutations in one generated corpus do not establish soundness. A sound, minimal and checkable rule for incremental re-verification remains open.</p>
<p class="small">Prospective use: dependency retrieval corresponds to tracing a requirement's prerequisites, byte-identical reconstruction to reproducing the exact Lean input under review, and incremental re-verification to identifying what must be rechecked after a change. That mapping has not been evaluated on any real project; each result above applies only to the generated workloads and scales stated.</p>

<h2 id="props">Six properties, one of them size</h2>
<p>Byte compression is one of six properties a cumulative language has to deliver. The others matter at least as much, and several are untested.</p>
<div class="tw"><table>
<tr><th>Property</th><th>State</th><th>Basis</th></tr>
<tr><td>Validity</td><td>""" + status_cell('demonstrated, scoped', 'ok') + """</td><td>Lean kernel check of emitted statements; gate over 85 theorems; scoped to the corpora and to the textual inventory (limitation L25)</td></tr>
<tr><td>Fidelity (the three forms say the same thing)</td><td>""" + status_cell('internal only', 'warn') + """</td><td>Decoders agree inside the controlled fragment; no oracle for human meaning</td></tr>
<tr><td>Readability</td><td>""" + status_cell('not tested', 'mut') + """</td><td>No human study</td></tr>
<tr><td>Identity</td><td>""" + status_cell('demonstrated at registry level', 'ok') + """</td><td>Stable ids preserved through encoding; collisions rejected</td></tr>
<tr><td>Composability</td><td>""" + status_cell('demonstrated at registry level', 'ok') + """</td><td>Context graph; Mathlib pilot binds 28 objects</td></tr>
<tr><td>Compressibility</td><td>""" + status_cell('fails against optimized Lean', 'bad') + """</td><td>Figures 2 and 3</td></tr>
</table></div>
<p>Demonstrated properties above are results. Statements such as "cumulative formalization at the scale of mathematics" are proposed objectives and are marked that way in the <a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/CLAIMS-REGISTER.md">claims register</a>.</p>

<h2 id="open">Open research questions</h2>
<ol>
<li><strong>Does the proposed architecture justify a separate formal language, or should its capabilities be developed entirely within Lean?</strong> The 84-line native prototype reaches parity on a small fragment. Multi-word SLU, SLU rendering and relation levels are the likely hard parts. The design study is in <a href="https://github.com/TOTOGT/geometry/blob/main/phat/spec-v0.2/review/DSL-STUDY.md">DSL-STUDY.md</a>.</li>
<li>How should identity across libraries be stored, and which levels of sameness belong in the kernel's neighborhood rather than above it?</li>
<li>Which optimized-Lean baselines would specialists regard as fair? One metaprogram per repeated shape is the baseline used here.</li>
<li>Can the readability of SLU and notation be measured, and does it matter for discovery?</li>
<li>Does a cumulative layer reduce the cost of finding or reusing known results, which is the efficiency the central question asks about? Nothing here measures that yet.</li>
<li><strong>What must be checked again when a definition changes?</strong> A sound, minimal and checkable rule for incremental re-verification is not established: on the 6,000-object sample, declared edges missed nothing but over-invalidated, and edges extracted from Lean were insufficient (see <a href="#scale">the scale section</a>).</li>
</ol>

<h2 id="access">Specifications, source and reproducibility</h2>
<p>For a five-minute reading path with the two-page brief, concise specification, codec, benchmark, Lean-native prototype, Mathlib pilot and limits, go to the <a href="technical-review.html"><strong>technical review</strong></a>. Direct links:</p>
<ul>
<li>""" + L('spec-v0.2/review/BRIEF-2pp.md','Two-page brief') + ", " + L('spec-v0.2/review/SPEC-CONCISE.md','concise language specification') + ", " + L('spec-v0.2/review/CLAIMS-REGISTER.md','claims register') + ", " + L('spec-v0.2/LIMITATIONS.md','limitations (25 items)') + """</li>
<li>Source and tests: """ + L('spec-v0.2/','spec-v0.2') + ", frozen baseline " + L('spec-v0.1/','spec-v0.1') + """; checksums in <a href="https://github.com/TOTOGT/geometry/blob/main/SHA256SUMS">SHA256SUMS</a></li>
<li>Reproduce: <code>phat/spec-v0.2/scripts/reproduce.sh</code> (tests, gate, native pilot; <code>--bench</code> about 25 minutes; <code>--mathlib</code> about 8 GB). Pinned: Lean 4.32.0, Mathlib v4.32.0, Python standard library. Entry point: """ + L('REVIEW.md','REVIEW.md') + """</li>
<li>History: <a href="research-record.html">research record</a> (earlier programme experiments, v0.1 and v0.2 results including negative ones) and the <a href="programme-overview.html">earlier programme overview</a>; the frozen <a href="manifesto.html">manifesto</a> is unchanged.</li>
</ul>

<h2 id="review">Review status, by level</h2>
<p>These levels are different kinds of evidence and are not interchangeable. The audit by a second AI reviewer is not a certification.</p>
<div class="tw"><table>
<tr><th>Level</th><th>State</th></tr>
<tr><td>Author testing</td><td>51 tests pass locally (normal and <code>-O</code>); Lean gate and benchmarks run on the author's machine and in a cloud workspace.</td></tr>
<tr><td>GitHub Actions</td><td>v0.1 CI """ + R('48284428218') + """ success; v0.2 CI runs """ + R('48300820796','48300820796') + ", " + R('48361453096','48361453096') + """ and, at the remediation commit <code>c8f11877</code>, """ + R('48365920797','48365920797') + """ success; Mathlib pilot """ + R('48300820673','48300820673') + """ success; repository-wide "Verify Lean proofs" #1100 (""" + R('48365921005') + """) success. At the current main commit <a href="https://github.com/TOTOGT/geometry/commit/68ec8ec">68ec8ec</a> (merge of PR 15) the repository-wide workflow "Verify Lean proofs" run #1110 passed in 5 min 12 s, and the Pages build that followed succeeded. The artifact files were not downloaded or opened by the author; digests recorded for the first runs are in the """ + L('spec-v0.2/review/AUDIT-EVIDENCE-2026-12-09.md','audit evidence record') + """.</td></tr>
<tr><td>Independent AI review</td><td>A second AI reviewer completed a preliminary audit of commit <code>c9438caf</code>: findings D-001 to D-005. All five were confirmed and fixed at <code>c8f11877</code> with regression tests. The reviewer could not run Lean, so the Lean, benchmark and adversarial steps were not performed. <strong>Preliminary audit completed, remediation verification pending.</strong></td></tr>
<tr><td>Independent kernel reproduction</td><td>None yet.</td></tr>
<tr><td>Human expert review</td><td>None yet. Nobody outside the project has been asked to endorse any result.</td></tr>
</table></div>
<p class="small">Remaining limit of the verification gate: the declaration inventory is textual (limitation L25), so a hostile corpus designed to evade it is outside what the gate promises. The checksum manifest covers the files listed in <code>check_sums_scope.py</code>; generated and third-party files are outside it.</p>
"""
    p += FOOT
    return p

