from pathlib import Path as P
import json,re,hashlib,html
esc=html.escape
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda f:json.loads(P(f).read_bytes())
def save(f,d):P(f).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
d=read('original/SLU.json')
log=read('run.json')
assert len(log)==5 and all(r['exit']==0 for r in log)
assert P('original/Transport.lean').read_text().replace('  decide','  grind')==P('Transport.lean').read_text()
for f,k in d['files'].items():
 if f!='Transport.lean':assert sha(P(f).read_bytes())==k
def span(f,a,b):return [f,a,b,sha(b''.join(P(f).read_bytes().splitlines(True)[a-1:b]))]
notes="""Subtract twice the second angle. The old mismatch drifts linearly.
Start on the proposed graph. At π/3 its cosine test fails, even modulo 2π.
At t = 1 zero initial mismatch gives −3, contradicting exponential decay on the lift.
Reverse the phase orientation. This mismatch is conserved.
For the separate local gradient vector, differentiating δ²/5 gives −20 times that quantity.
Combine the two feedback velocities to cancel the common drive.
The correction is orthogonal to the tangent (1,2).
Complete the square under the prescribed phase speed. The extra square vanishes only at a = 6s/5.
The derivative at synchrony is −3.
The antipodal equilibrium has positive slope +3.
A full turn leaves the phase law unchanged.
Differentiate the exponential response.
Express the sine of twice an arctangent as a rational function.
Differentiate the proposed path and match the nonlinear right side.
Evaluate the path at time zero in the half-angle coordinate.
Recover the exponentially decaying half-angle coordinate.
Divide the logarithm of the gain by nonzero elapsed time.
Invert the tangent on the principal interval only.
Differentiate the solution with respect to its initial angle at lock.
Compute the exact logarithmic rate of that derivative for each positive time.
Subtract angular derivatives for any differentiable pair satisfying the two velocity laws at t.
Differentiate r²ω using the product rule.
Differentiate the expanded body momentum using the radial and vertical rates.
Differentiate the variable angular speed where the radius is positive.
Invert the tangent and phase coordinates on the real lift.
Reconstruct both angular velocities given a tangent coordinate with derivative 5w.
A perturbation of the second starting angle has unit response under the original flow.""".splitlines()
nodes={};order={};rows=[];blocks=[]
for m,run in zip(['Transport','Phase'],[log[2],log[4]]):
 f=m+'.lean';raw=P(f).read_bytes();assert sha(raw)==run['sha256'] and run['command']==['leanchecker',m]
 d['files'][f]=sha(raw);ls=raw.splitlines(True);order[f]=[]
 names=run['checked']; assert len(names)==(16 if m=='Transport' else len(notes))
 starts=[i for i,l in enumerate(ls,1) if l.startswith(b'theorem ')]
 for j,name in enumerate(names):
  a=starts[j];assert ls[a-1].decode().startswith('theorem '+name+' ')
  b=a
  while b<len(ls) and ls[b].startswith(b' '):b+=1
  if m=='Transport':o=d['objects'][j]
  else:
   u,v=(361,370) if name=='oldGradient' else (95,97) if name in ['angular','productRule','torque'] else (375,378) if j in [3,26] else (434,440)
   o=dict(id=name,meaning=notes[j],role='audit' if j<5 or j>=26 or 21<=j<=23 else 'proposed extension',zenodo=span('dm3_toy_model_v3.tex',u,v),dependencies=[n for n in names[:j] if re.search(r'\b'+n+r'\b',b''.join(ls[a-1:b]).decode())])
   d['objects'].append(o)
  o.update(lean=span(f,a,b),status='kernel replay passed')
  assert o['id']==name
  blocks.append(f'<li><a href="#{m}{a}">{name}</a> · {esc(o["meaning"])} <small> {esc(o["role"])} · L{a}–{b}</small></li>')
 rows.append(f'<h3>{f}</h3>')
 for i,l in enumerate(ls,1):
  k=sha(l);nodes[k]=l.decode();order[f].append(k);s=l.decode().strip().lstrip('· ')
  obj=next((o for o in d['objects'] if o['lean'][0]==f and o['lean'][1]<=i<=o['lean'][2]),None)
  t=obj['meaning'] if obj else 'Module scope or notation.'
  for token,note in [('import','Load the named library.'),('def ','Define the displayed function.'),('#print','Inspect transitive axioms.'),('grind','Normalize exact rational arithmetic.'),('ring','Check equality of polynomial normal forms.'),('unfold','Expand the named definitions.'),('simp','Simplify by the displayed identities and library rules.'),('rw','Rewrite with these equalities.'),('constructor','Prove both components separately.'),('field_simp','Clear denominators using nonzero radius.'),('refine','Reduce the derivative claim to equality of the displayed rates.'),('intro','Assume final lock for contradiction.'),('norm_num','Discharge the numeric contradiction.')]:
   if s.startswith(token):t=note;break
  if not s:t='Section break.'
  rows.append(f'<div id="{m}{i}"><small>{i} · {k[:10]}</small><code>{esc(l.decode())}</code><span>{esc(t)}</span></div>')
save('SLU.json',d);save('PHAT.json',dict(nodes=nodes,order=order,index=d))
P('law3m-transport-resonance.html').write_text(P('page.in').read_text().replace('@blocks',''.join(blocks)).replace('@rows',''.join(rows)).replace('@lines',str(sum(map(len,order.values())))))
