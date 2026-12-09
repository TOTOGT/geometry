from common import *
from build_index import status_cell

def build():
    g1, g2, t, m = chart_lean()
    p = head('PHAT technical review: five-minute reading path',
             'A reading path through the PHAT v0.2 evidence: brief, specification, codec, demonstration, four-architecture benchmark, Lean-native prototype, Mathlib pilot, scope, reproduction and claims register.', 'technical-review.html')
    p += """
<h1>Technical review: reading path</h1>
<p class="byline">For readers who know Lean. Everything here is drawn from existing project documents; no result on this page is new. Roughly five minutes, with links for depth.</p>
<p class="status"><strong>Status.</strong> Preliminary audit completed; remediation verification pending. No independent Lean reproduction and no human expert review yet. See the <a href="index.html#review">review levels</a>.</p>

<div class="q"><p><strong>The open question.</strong> Does the proposed architecture justify a separate formal language, or should its capabilities be developed entirely within Lean?</p>
<p class="small" style="margin:0">We do not know. The evidence below is what we have for each side.</p></div>
<p class="toc"><a href="#s1">Brief</a><a href="#s2">Language</a><a href="#s3">Codec</a><a href="#s4">Demo</a><a href="#s5">Benchmark</a><a href="#s6">Lean-native</a><a href="#s7">Mathlib</a><a href="#s8">Scope</a><a href="#s9">Reproduce</a><a href="#s10">Claims</a></p>

<h2 id="s1">1. Two-page brief</h2>
<p>""" + L('spec-v0.2/review/BRIEF-2pp.md', 'BRIEF-2pp.md') + """ states the question (can a corpus carry, for every object, three native and mutually checked representations, a stable identity and a compact encoding, so that cumulative formalization becomes something measurable), what exists, the evidence with its limits, what is not shown, and the decision we want help with. It is the shortest accurate summary and the document the claims below are consistent with.</p>

<h2 id="s2">2. Language specification, concise</h2>
<p>PHAT is the formal language, <code>.ckfu</code> its source extension, SLU its spoken language, PHAT Lean the Lean implementation and verification layer. A source file declares contexts (a directed graph, no shadowing), symbols with a kind, a context, a Lean name and an SLU word, and objects with three dimensions and a proof. Ambiguous or colliding symbols and mismatching dimensions are errors, eleven in all. Relations between objects carry a level (syntactic, definitional, proved equivalence, analogy) and must bring evidence of that level. Full text: """ + L('spec-v0.2/review/SPEC-CONCISE.md', 'SPEC-CONCISE.md') + """; grammar: """ + L('spec-v0.1/grammar/phat.ebnf', 'phat.ebnf') + """.</p>
<pre><code>symbol π : const in geometry lean "PhatDemo.piApprox" slu "pi";
symbol π : fun1  in counting lean "PhatDemo.primeCount" slu "prime count";
object pi_ge_three in geometry {
  slu: "pi is at least 3"; math: "π ≥ 3";
  lean: "PhatDemo.piApprox ≥ 3"; proof: "by decide"; }</code></pre>

<h2 id="s3">3. Identity-preserving codec</h2>
<p>The v0.2 encoder folds objects that share a template into a <code>family</code>; the decoder reconstructs them. The property tested is D(E(X)) equal to X in ids, contexts, statements, dependencies, proofs, renderings and relations, checked by an equivalence function that reports differences, and idempotence of the encoder. It is exercised by 11 codec tests and on every corpus. A worked case (six objects, 973 bytes expanded, 193 bytes as one family, no differences after the round trip) is in the <a href="demo.html#codec">demonstration</a>. The v0.1 lexer was quadratic in line count; it is now linear and a test guards it.</p>

<h2 id="s4">4. Interactive demonstration</h2>
<p>The <a href="demo.html">demonstration</a> shows one object in SLU, mathematical notation and Lean with its identity and dependencies, the errors the interpreter returns for ambiguous, colliding, unresolved and altered declarations, and a misleading SLU sentence that Lean alone accepts. Every result is labeled by origin: recorded interpreter output, recorded Lean output, or a check executed in your browser. The page never runs Lean and does not pretend to.</p>

<h2 id="s5">5. Four-architecture benchmark</h2>
<p>A is explicit Lean, B is optimized Lean (one <code>elab</code> metaprogram per repeated shape), C is manual PHAT, D is automatic PHAT. Equal content is enforced in Python and in Lean (declaration inventory, statement types and axiom sets compared name by name). The bytes below count the 32,371-byte decoder and 837-byte prelude for PHAT; the interpreter and the Lean toolchain are not counted for any variant.</p>
<p><strong>Optimized Lean remains smaller than PHAT in every measured comparison.</strong></p>
<div class="tw"><table>
<tr><th>corpus</th><th class="n">objects</th><th class="n">A</th><th class="n">B</th><th class="n">D</th><th class="n">D / B</th><th class="n">D / A</th></tr>
"""
    for r in B['rows']:
        s = r['sizes']; a, b, d = (s[k]['total_bytes'] for k in ('A_explicit_lean', 'B_optimized_lean', 'D_auto_phat'))
        p += '<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%.2f</td><td class="n">%.2f</td></tr>' % (E(r['corpus']), fmt(r['objects']), fmt(a), fmt(b), fmt(d), d / b, d / a)
    p += """</table></div>
<p class="small">Source: <code>benchmark-v02.json</code>, total bytes with infrastructure counted. Charts (size, ratio, Lean time and memory) are on the <a href="index.html#bench">overview</a>. At 10,000 objects Lean takes %.1f s (explicit), %.1f s (optimized) and %.1f s (PHAT-emitted); peak memory is %.0f, %.0f and %.0f MB. Decoding 100,000 objects takes 2.8 s and 946 MB; Lean was not run there. Compressed sizes (zlib, xz) and artifact-only sizes are in %s.</p>
<p>Byte compression is one of six properties (validity, fidelity, readability, identity, composability, compressibility). On the sixth the result is negative against optimized Lean; validity, identity and composability are demonstrated at the scope stated; fidelity is checked internally only; readability is untested.</p>
""" % (t[0], t[1], t[2], m[0], m[1], m[2], L('spec-v0.2/results/BENCHMARK-v02.md', 'BENCHMARK-v02.md'))
    p += """
<h2 id="s6">6. Lean-native prototype</h2>
<p>An 84-line Lean file defines a scoped syntax category in which an object's three dimensions are checked inside Lean, so that ambiguity, identity collision and unresolved symbols are errors raised by Lean itself. Native positive and negative controls are checked by <code>run_native_checks.py</code>. A first, unscoped version reserved English words globally (measured); scoping the syntax removes that effect. This is the evidence for the "develop it within Lean" side of the open question; the design study in """ + L('spec-v0.2/review/DSL-STUDY.md', 'DSL-STUDY.md') + """ lists what the prototype does not cover (multi-word SLU, SLU rendering, relation levels).</p>

<h2 id="s7">7. Mathlib pilot</h2>
<p>28 objects bound to <code>Nat.fib</code>, <code>Nat.factorial</code> and <code>Nat.primeCounting</code> elaborate against Mathlib at tag v4.32.0 (axioms: only <code>propext</code>, <code>Classical.choice</code>, <code>Quot.sound</code>, per theorem). Two hand-proved bridge theorems equate this project's own <code>fib</code> and factorial with Mathlib's. It is a first step toward corpora not authored by the project, not that independence itself. Note: """ + L('spec-v0.2/review/MATHLIB-PILOT.md', 'MATHLIB-PILOT.md') + """; data: """ + L('spec-v0.2/results/mathlib-pilot.json', 'mathlib-pilot.json') + """.</p>

<h2 id="s8">8. Verification scope and limitations</h2>
<p>The Lean kernel verifies the formal statement and proof. It does not verify SLU or notation, and a consistent but misleading SLU sentence is accepted by Lean (a documented control that must pass). The gate is fail-closed and checks, in Lean 4.32.0 output, the declaration inventory, a per-theorem axiom allowlist and that each negative control fails for its intended reason. The inventory is textual (limitation L25): it is not a proof that no hostile corpus could evade it. The preliminary audit by a second AI reviewer reported five findings (D-001 to D-005: checksum coverage, Lean version pin, failure-reason matching, inventory coverage and an outdated register status), all fixed at <code>c8f11877</code> with four regression tests; closing them independently requires someone to run Lean. Full scope: """ + L('spec-v0.2/review/LEAN-VERIFICATION-SCOPE-v0.1.md', 'LEAN-VERIFICATION-SCOPE-v0.1.md') + """; all 25 limitations: """ + L('spec-v0.2/LIMITATIONS.md', 'LIMITATIONS.md') + """.</p>

<h2 id="s9">9. Reproduction</h2>
<pre><code>git clone https://github.com/TOTOGT/geometry && cd geometry
git checkout c8f11877a217f0aaf05cda1e4d0e51c550b37f00
cd phat/spec-v0.2
./scripts/reproduce.sh            # tests (51), Lean gate, native pilot
./scripts/reproduce.sh --bench    # four-way benchmark, about 25 minutes
./scripts/reproduce.sh --mathlib  # Mathlib pilot, about 8 GB</code></pre>
<p>Requirements: Lean 4.32.0 (the gate pins it), Mathlib v4.32.0 for the pilot (<code>lake-manifest.json</code>), Python 3 standard library. The checkout above is the audited remediation commit; the website files are added later and do not affect results. Entry document: """ + L('REVIEW.md', 'REVIEW.md') + """. These pages are generated from <code>benchmark-v02.json</code> by """ + L('site-src/build_all.py', 'site-src/build_all.py') + """ (<code>--check</code> verifies the committed pages are a rebuild). Checksums: <a href="https://github.com/TOTOGT/geometry/blob/main/SHA256SUMS">SHA256SUMS</a> (scope documented; generated and third-party files are outside it).</p>

<h2 id="s10">10. Claims register and audit evidence</h2>
<p>The full register has 29 claims, each with evidence and one of five statuses: tested, completed, proposed, negative, not shown. Selected rows:</p>
<div class="tw"><table>
<tr><th>#</th><th>Claim</th><th>Status</th></tr>
<tr><td>9</td><td>85 theorems (corpora A, B, S) elaborate with allowed axioms</td><td>""" + status_cell('tested', 'ok') + """</td></tr>
<tr><td>10</td><td>Four architectures have identical inventories, types and axioms in Lean</td><td>""" + status_cell('tested', 'ok') + """</td></tr>
<tr><td>11</td><td>PHAT smaller than explicit Lean on repetitive objects (register wording: a few thousand; the data show it from 1,000 in the synthetic corpus)</td><td>""" + status_cell('tested, one synthetic structure', 'ok') + """</td></tr>
<tr><td>12</td><td>PHAT larger than optimized Lean at every size tested</td><td>""" + status_cell('negative for PHAT', 'bad') + """</td></tr>
<tr><td>13</td><td>PHAT outperforms optimized Lean</td><td>""" + status_cell('not shown', 'bad') + """</td></tr>
<tr><td>22</td><td>PHAT should be implemented as a Lean library</td><td>""" + status_cell('proposed', 'warn') + """</td></tr>
<tr><td>23, 24</td><td>SLU or notation conveys the intended meaning; readability for humans</td><td>""" + status_cell('not shown', 'bad') + """</td></tr>
<tr><td>26</td><td>Corpora are independently developed</td><td>""" + status_cell('not shown', 'bad') + """</td></tr>
</table></div>
<p>Register: """ + L('spec-v0.2/review/CLAIMS-REGISTER.md', 'CLAIMS-REGISTER.md') + """. Commits, run ids and digests: """ + L('spec-v0.2/review/AUDIT-EVIDENCE-2026-12-09.md', 'AUDIT-EVIDENCE-2026-12-09.md') + """. GitHub Actions runs at the remediation commit: """ + R('48365920797', 'PHAT v0.2 CI #3') + """ and """ + R('48365921005', 'Verify Lean proofs #1100') + """, both reported successful by GitHub; their artifacts were not opened by the author.</p>

<h3>What would help</h3>
<p>A view on keyword scoping for a spoken-language syntax category in Lean; on how identity across libraries should be stored; and on which optimized-Lean baselines to regard as fair. Contact: <a href="mailto:g6llc@proton.me?subject=PHAT%20research">g6llc@proton.me</a>.</p>
""" + FOOT
    return p

