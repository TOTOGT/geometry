from pathlib import Path as P
import json,hashlib
assert __debug__
h=lambda b:hashlib.sha256(b).hexdigest()
p=json.loads(P('PHAT.json').read_bytes());d=p['index']
assert d==json.loads(P('SLU.json').read_bytes())
for f,k in d['files'].items():assert h(P(f).read_bytes())==k
def check(v):
 f,a,b,k=v
 assert h(b''.join(P(f).read_bytes().splitlines(True)[a-1:b]))==k,(f,a,b)
check(d['law3m'])
for x in d['objects']:
 for key in ('paper','zenodo','lean'):
  if x.get(key):check(x[key])
assert len(d['objects'])==43
def reconstruct(f):
 out=[]
 for k in p['order'][f]:
  l=p['nodes'][k].encode();assert h(l)==k
  out.append(l)
 assert b''.join(out)==P(f).read_bytes()
 print(f,len(out),'lines matched')
for f in p['order']:reconstruct(f)
p['nodes'][p['order']['Phase.lean'][0]]+=' '
try:reconstruct('Phase.lean')
except AssertionError:print('Mutation rejected')
else:raise ValueError
