from common import *
import re, json

DATA = json.load(open(os.path.join(HERE, 'demo-data.json'), encoding='utf8'))

REC_PY = '<span class="tag t-mut" title="Output of the PHAT Python interpreter, copied from a run; not computed on this page">RECORDED: interpreter</span>'
REC_LEAN = '<span class="tag t-mut" title="Output of Lean 4.32.0 copied from a run; not computed on this page">RECORDED: Lean 4.32.0</span>'
BROW = '<span class="tag t-ok" title="Computed by JavaScript on this page">RUN IN YOUR BROWSER</span>'
NOTLIVE = '<span class="tag t-warn">NOT RUN: live Lean</span>'

SQ_SRC = 'family square_value in arith : "sq({0}) = {1}" rows (1, 1) (2, 4) (3, 9) (4, 16) (5, 25) (6, 36) proof "by decide";'
SQ_EXP = []
for i, (a, b) in enumerate([(1, 1), (2, 4), (3, 9), (4, 16), (5, 25), (6, 36)]):
    SQ_EXP.append({'id': 'square_value_%d' % i, 'slu': 'the square of %d is equal to %d' % (a, b), 'math': 'sq(%d) = %d' % (a, b), 'lean': 'PhatDemo.sq %d = %d' % (a, b), 'proof': 'by decide'})
SQ_EXPANDED_BYTES, SQ_FAMILY_BYTES = 973, 193

def reps(o):
    return ('<div class="reps"><div class="rep"><div class="rt">SLU (spoken)</div><div class="rs">%s</div></div>'
            '<div class="rep"><div class="rt">Mathematical notation</div><div class="rs eq big">%s</div></div>'
            '<div class="rep"><div class="rt">Lean</div><div class="rs mono">%s</div></div></div>') % (E(o['slu']), E(o['math']), E(o['lean']))

def build():
    extra = """
.reps{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:10px 0}
@media(max-width:700px){.reps{grid-template-columns:1fr}}
.rep{border:1px solid var(--line);padding:9px 12px;min-width:0;background:var(--soft)}
.rt{font:600 .72rem system-ui,sans-serif;letter-spacing:.05em;text-transform:uppercase;color:var(--mut)}
.rs{margin-top:4px;overflow-wrap:anywhere}.big{font-size:1.12rem}
.seg{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
button{font:500 .9rem system-ui,sans-serif;padding:8px 12px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:4px;cursor:pointer;min-height:40px}
button[aria-pressed=true],button[aria-selected=true]{border-color:var(--acc);box-shadow:inset 0 0 0 1px var(--acc);color:var(--acc)}
.res{border:1px solid var(--line);padding:9px 12px;margin:8px 0;font:.88rem/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
.res.rej{border-left:4px solid var(--bad)}.res.acc{border-left:4px solid var(--ok)}
.sc{margin:0 0 8px}
textarea,input[type=text]{font:.9rem ui-monospace,Menlo,monospace;width:100%;background:var(--bg);color:var(--fg);border:1px solid var(--line);padding:8px;border-radius:3px}
.legend td:first-child{white-space:nowrap}
.js-only{display:none}.js .js-only{display:block}
.js .noscript-all .sc{display:none}.js .noscript-all .sc.on{display:block}
"""
    p = head('PHAT demonstration: one object, three representations',
             'One object in SLU, mathematical notation and Lean, with identity and dependencies, the decoder errors for broken variants, encoding and reconstruction, and a misleading SLU that Lean accepts. Every result is labeled by origin.', 'demo.html', extra)
    p += """<script>document.documentElement.className+=' js';</script>
<h1>Demonstration: one object, three representations</h1>
<p class="byline">What this page runs, and what it only shows.</p>
<div class="status"><strong>Read this first.</strong> This page does not run Lean and does not run the PHAT interpreter. It shows results that were produced elsewhere and labels each one. Small checks that this page does compute, in your browser, are labeled as such and are not Lean and not the interpreter.</div>
<div class="tw"><table class="legend">
<tr><th>Label</th><th>Meaning</th></tr>
<tr><td>""" + REC_PY + """</td><td>Output of the PHAT v0.2 Python interpreter from a real run (command <code>python3 -m phat</code>), copied here.</td></tr>
<tr><td>""" + REC_LEAN + """</td><td>Output of Lean 4.32.0 from a real run, copied here from the project's logs. The kernel did not run in your browser.</td></tr>
<tr><td>""" + BROW + """</td><td>Computed by JavaScript on this page. It re-implements a small piece of the logic for illustration. The authoritative decoder is the Python interpreter.</td></tr>
<tr><td>""" + NOTLIVE + """</td><td>Live Lean execution. Nothing on this page performs a kernel check. To run one, use <code>phat/spec-v0.2/scripts/reproduce.sh</code>.</td></tr>
</table></div>
<p class="toc"><a href="#object">1 Object and identity</a><a href="#rejected">2 Rejected variants</a><a href="#codec">3 Encode and reconstruct</a><a href="#misleading">4 A misleading SLU</a></p>

<h2 id="object">1. One object, with identity and dependencies</h2>
<p>""" + REC_PY + """ """ + REC_LEAN + """</p>
<div class="seg" role="group" aria-label="Choose an object" id="pick"></div>
"""
    p += '<div class="noscript-all" id="objs">'
    for i, o in enumerate(DATA['objects']):
        ax = ', '.join(o['axioms']) if o['axioms'] else 'none'
        p += '<section class="sc%s" data-obj="%d" aria-label="%s"><h3><code>%s</code></h3>' % (' on' if i == 0 else '', i, E(o['id']), E(o['id']))
        p += reps(o)
        p += '<div class="tw"><table><tr><th>Canonical statement (all three decode to this)</th><td><code>%s</code></td></tr>' % E(o['canonical'])
        p += '<tr><th>Identity</th><td><code>%s</code> in context %s</td></tr>' % (E(o['id']), ', '.join('<code>%s</code>' % E(c) for c in o['contexts']))
        p += '<tr><th>Lean proof text</th><td><code>%s</code></td></tr>' % E(o['proof'])
        p += '<tr><th>Lean axiom report</th><td>%s (recorded, Lean 4.32.0, corpus run: %s)</td></tr></table></div>' % (E(ax), E(DATA['gate']))
        p += '<p class="small">Symbols visible to this corpus (name, kind, context, Lean name, SLU word):</p><div class="tw"><table><tr><th>name</th><th>kind</th><th>context</th><th>Lean</th><th>SLU</th></tr>'
        for s in o['symbols']:
            p += '<tr>' + ''.join('<td>%s</td>' % E(c) for c in s) + '</tr>'
        p += '</table></div></section>'
    p += '</div>'
    p += """
<h2 id="rejected">2. Variants the interpreter rejects</h2>
<p>""" + REC_PY + """ Each variant changes the object in one place. The messages are verbatim from the interpreter. No Lean run is involved: these errors are raised before any Lean is emitted.</p>"""
    for o in DATA['objects']:
        p += '<h3><code>%s</code></h3>' % E(o['id'])
        for t in DATA['tamper'][o['id']]:
            p += '<div class="res %s"><strong>%s: %s%s.</strong> %s\n%s</div>' % ('rej' if t['result'] == 'REJECTED' else 'acc', E(t['label']), t['result'], (' ' + t['code']) if t['code'] else '', E(t['what']), E(t['message']))
    p += """
<p class="small">What these show: context-dependent resolution (<span class="eq">π</span> is a constant in <code>geometry</code> and a function in <code>counting</code>; with both open it is ambiguous and rejected; with one open it resolves); altered statements in the SLU or Lean dimension (rejected); unresolved symbols (rejected). Identity collision, where one context redeclares a symbol with a different definition, is rejected too:</p>
<div class="res rej">E_IDENTITY_COLLISION: geometry.π redeclared with different definition (lean 'PhatDemo.piApprox' vs 'PhatDemo.dbl', kind const/const, slu 'pi'/'pi') (line 5)</div>
<p class="small">""" + REC_PY + """ Source: <code>examples/negative/n03_identity_collision.ckfu</code>, run with <code>python3 -m phat check</code>. All eleven negative controls and their codes are listed in """ + L('spec-v0.2/results/RESULTS-v0.1.md', 'RESULTS-v0.1.md') + """.</p>

<h2 id="codec">3. Encoding and reconstruction</h2>
<p>""" + REC_PY + """ A family states a template once and lists rows. This is the source, and the six objects the decoder reconstructs from it.</p>
<pre><code>""" + E(SQ_SRC) + """</code></pre>
<div class="tw"><table><tr><th>id</th><th>SLU</th><th>math</th><th>Lean</th></tr>"""
    for x in SQ_EXP:
        p += '<tr><td><code>%s</code></td><td>%s</td><td class="eq">%s</td><td><code>%s</code></td></tr>' % (x['id'], E(x['slu']), E(x['math']), E(x['lean']))
    p += """</table></div>
<p>Recorded sizes: <strong>%d bytes</strong> as six explicit objects, <strong>%d bytes</strong> as the family. Recorded round trip: the interpreter encoded the expanded text back to the family and <code>equiv.diff</code> between the original and the reconstruction was empty, so ids, contexts, statements and proofs agree. Canonical statement of <code>square_value_2</code>: <code>(= (arith.sq 3) 9)</code>, depending on symbol <code>arith.sq</code> (<code>PhatDemo.sq</code>). Idempotence of the encoder is covered by the project's tests, not demonstrated on this page.</p>
<p class="small">Sizes cover the whole corpus text including its symbol declaration and context line; the family-versus-expanded saving shrinks relative to the decoder, which is why the benchmark counts the decoder (see the <a href="index.html#bench">overview</a>).</p>
""" % (SQ_EXPANDED_BYTES, SQ_FAMILY_BYTES)
    p += """
<div class="js-only" id="live">
<h3>Try it: expansion in your browser """ + BROW + """</h3>
<p class="small">Edit the rows (pairs of numbers) or the template. This page expands the template with plain string substitution and tests each Lean-dimension equation by arithmetic. It does not parse PHAT, does not resolve symbols and does not call Lean.</p>
<label for="tpl" class="small">Template (<code>{0}</code> and <code>{1}</code> are the row entries)</label>
<input type="text" id="tpl" value="sq({0}) = {1}">
<label for="rows" class="small">Rows</label>
<textarea id="rows" rows="3">(1, 1) (2, 4) (3, 9) (4, 16) (5, 25) (6, 36)</textarea>
<div id="liveout" aria-live="polite"></div>
</div>

<h2 id="misleading">4. A misleading SLU that Lean alone cannot detect</h2>
<p>Lean checks the statement and proof, not the English. The project's control file pairs this SLU comment with this Lean theorem:</p>
<pre><code>-- slu (misleading): "pi is at most 2"
theorem phat_misleading : PhatDemo.piApprox ≥ 3 := by decide
#print axioms phat_misleading</code></pre>
<p>""" + REC_LEAN + """ Lean 4.32.0 elaborates the file and reports, verbatim from the run log:</p>
<div class="res acc">'phat_misleading' does not depend on any axioms</div>
<p>Lean accepted a theorem whose comment says the opposite of what it proves. This is the expected result for this control: the gate requires it to pass, to document the limit. Lean cannot see SLU.</p>
<p>The PHAT interpreter does catch a mismatch of this kind when the SLU sits inside an object and parses in the controlled fragment. The control <code>n04_misleading_slu.ckfu</code> declares SLU "pi is at most 3" against the notation <span class="eq">π ≥ 3</span>:</p>
<div class="res rej">E_SLU_MISMATCH: [object lie] slu dimension of 'lie' decodes to a different statement than the canonical one:
    slu: PhatDemo.piApprox ≤ 3
    canonical: PhatDemo.piApprox ≥ 3 (line 5)</div>
<p class="small">""" + REC_PY + """ The two examples use different sentences ("at most 2" in a comment for the Lean experiment, "at most 3" in the interpreter control), so they are not the same input given to two tools. What they show together: the Lean gate alone accepts a false comment; the interpreter rejects a false sentence only when it is inside the fragment it can parse. A human-meaning check is not done by either.</p>
<p>""" + NOTLIVE + """ To reproduce the Lean result, run <code>phat/spec-v0.2/scripts/reproduce.sh</code> with Lean 4.32.0 installed.</p>
<script>
(function(){
var cur=0,sc=document.querySelectorAll('#objs .sc'),pick=document.getElementById('pick');
if(!sc.length)return;
sc.forEach(function(s,i){var b=document.createElement('button');b.type='button';b.textContent=s.getAttribute('aria-label');b.setAttribute('aria-pressed',i===0?'true':'false');
 b.onclick=function(){sc.forEach(function(x,j){x.className='sc'+(j===i?' on':'');});[].forEach.call(pick.children,function(c,j){c.setAttribute('aria-pressed',j===i?'true':'false')})};pick.appendChild(b)});
var tpl=document.getElementById('tpl'),rows=document.getElementById('rows'),out=document.getElementById('liveout');
function go(){
 var rs=[],re=/\\(\\s*(-?\\d+)\\s*,\\s*(-?\\d+)\\s*\\)/g,m;while((m=re.exec(rows.value)))rs.push([+m[1],+m[2]]);
 var t=tpl.value;var h='<div class="tw"><table><tr><th>id</th><th>math</th><th>SLU-style (fixed phrasing)</th><th>Lean-style</th><th>arithmetic</th></tr>';
 var src='family f in arith : "'+t+'" rows '+rs.map(function(r){return '('+r[0]+', '+r[1]+')'}).join(' ')+' proof "by decide";';
 var exp=0;
 rs.forEach(function(r,i){var s=t.replace('{0}',r[0]).replace('{1}',r[1]);var lean='PhatDemo.'+s.replace(/\\(([^()]*)\\)/,' $1');var ok=(r[0]*r[0]===r[1]);
  var tx=document.createTextNode('');var id='square_value_'+i;
  function e(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
  h+='<tr><td><code>'+id+'</code></td><td class="eq">'+e(s)+'</td><td>the square of '+r[0]+' is equal to '+r[1]+'</td><td><code>'+e(lean)+'</code></td><td>'+(ok?'holds':'<strong>fails</strong>')+'</td></tr>';
  exp+=('object '+id+' in arith {\\n  slu: "x";\\n  math: "'+s+'";\\n  lean: "'+lean+'";\\n  proof: "by decide";\\n}\\n').length});
 h+='</table></div><p class="small">'+rs.length+' rows. The family line is '+src.length+' characters. Arithmetic column: JavaScript tests whether n*n equals the second entry. A row that fails here would also fail <code>by decide</code> in Lean, but this page has not run Lean.</p>';
 out.innerHTML=h;}
tpl.addEventListener('input',go);rows.addEventListener('input',go);go();
})();
</script>
""" + FOOT
    return p


