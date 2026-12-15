# replay-repo.py: replay.py as received, except that files the repository copy does not carry
# (the PDF, the generated pages) are reported as skipped instead of failing. Everything else is checked as before.
from pathlib import Path as P
import json,hashlib
assert __debug__
h=lambda b:hashlib.sha256(b).hexdigest()
p=json.loads(P('PHAT.json').read_bytes());d=p['index']
assert d==json.loads(P('SLU.json').read_bytes())
skipped=[]
for f,k in d['files'].items():
 if not P(f).exists():skipped.append(f);continue
 assert h(P(f).read_bytes())==k
def check(v):
 f,a,b,k=v
 assert h(b''.join(P(f).read_bytes().splitlines(True)[a-1:b]))==k,(f,a,b)
if d['law3m'][0] not in skipped:check(d['law3m'])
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
print('skipped, not in this folder:',skipped)
