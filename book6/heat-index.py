from pathlib import Path as P
import hashlib,json,re
if not __debug__:raise RuntimeError
sha=lambda b:hashlib.sha256(b).hexdigest()
page='ch-geometry-of-information-loss.html'
nodes={};files={};records=[]
for name in [page,'HeatLoss.lean','heat-certificate.py','HeatLimit.lean']:
 data=P(name).read_bytes();ls=data.splitlines(True)
 order=[sha(x) for x in ls]
 nodes.update({sha(x):x.decode() for x in ls})
 files[name]=dict(order=order,sha256=sha(data))
 assert b''.join(nodes[k].encode() for k in order)==data
 if name==page:
  spans=['119–154','535–556','595–633','649–659','660–680','681–698','699–708 + extension','709–721','298–335, 336–385, 413–435','768–818','992–1008 + exercises','replay']
  deps=['','rod','rod angle','rod budget','rod cut','pair','dual cut','budget cut pair','rod','rod budget','angle pair dual','dual plateau']
  ix=[i for i,x in enumerate(ls) if x.startswith(b'<h2 id=')]
  assert len(ix)==12
  for j,a in enumerate(ix):
   end=(ix+[next(i for i,v in enumerate(ls) if b'class="prevnext"' in v)])[j+1]
   section=ls[a].decode()
   records.append(dict(id=section.split('"')[1],meaning=section.split('>')[1].split('<')[0],file=name,lines=[a+1,end],Heat_tex=spans[j],depends=deps[j].split(),status='exposition; see separate scoped checks'))
 elif name=='HeatLimit.lean':
  records.append(dict(id='infiniteRecovery',file=name,lines=[4,len(ls)-2],section='infinite-recovery',depends=['coordinate','summable_of_sum_range_le','Summable.tsum_le_of_sum_range_le'],meaning='Monotone bounded partial sums of squared errors converge within the dual budget',status='Lean proof, see heat-receipt.json',H55B=dict(relation='analogy',page=19,pdf_page=19,section='Lemma 5.4',version='Spring 2020',sha256='f399aee64f3b017bda41079f9b5c0b3642440a4d71bceeb8f0d1424367b1788a')))
 elif name.endswith('.lean'):
  for i,x in enumerate(ls):
   if x.startswith(b'theorem '):
    b=i+1
    while b<len(ls) and ls[b].startswith(b' '):b+=1
    n=x.decode().split()[1]
    desc={'completion':'Expand weighted residual as a square','coordinate':'Bound one reconstruction error','pair':'Add the two squared distances','obstruction':'At least one opposite source incurs its squared norm','aggregate':'Sum all finite coordinate inequalities under budgets'}
    records.append(dict(id=n,meaning=desc[n],lines=[i+1,b],file=name,depends={'aggregate':['coordinate'],'coordinate':['completion'],'obstruction':['pair']}.get(n,[]),section='pair' if n in ['pair','obstruction'] else 'dual',status='Lean proof; check heat-receipt.json'))
 else:
  records.append(dict(id='enclosure',meaning='Bound true primal and dual values with outward rational endpoints, K=8..12',lines=[1,len(ls)],file=name,depends=['pair','dual'],section='plateau',status='rational computation'))
r=dict(source='04a5759c5294351dd9b3892c25c4b3d89f66cb5c',files=files,records=records,nodes=nodes)
P('heat-supplement.json').write_text(json.dumps(r,ensure_ascii=False,indent=1))
r=json.loads(P('heat-supplement.json').read_bytes())
for name,f in r['files'].items():
 assert sha(''.join(r['nodes'][k] for k in f['order']).encode())==f['sha256']==sha(P(name).read_bytes())
print(len(records),'records and',sum(len(f['order']) for f in files.values()),'lines reconstructed')
