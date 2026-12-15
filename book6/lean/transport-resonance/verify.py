import os,subprocess as sp,re,json,hashlib
from pathlib import Path as P
os.environ['LEAN_PATH']='.:'+os.environ.get('LEAN_PATH','')
log=[]
def run(*cmd):
 p=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 log.append(dict(command=list(cmd),exit=p.returncode,output=p.stdout))
 P('run.json').write_text(json.dumps(log,indent=2))
 print(cmd,p.returncode,p.stdout[:160],flush=True)
 p.check_returncode()
 return p.stdout
assert '4.32.0' in run('lean','--version')
for m,ns,n in [('Transport','LAW3M',16),('Phase','Phase',27)]:
 src=P(m+'.lean').read_text()
 assert not re.search(r'\b(sorry|admit|axiom|native_decide|unsafe)\b',src)
 names=re.findall(r'^theorem (\w+)',src,re.M)
 assert len(set(names))==len(names)==n
 out=run('lean','-o',m+'.olean',m+'.lean')
 assert 'warning:' not in out
 for name in names:
  row=next(x for x in out.splitlines() if x.startswith("'"+ns+'.'+name+"' "))
  assert 'does not depend on any axioms' in row or set(row.split('[')[1].rstrip(']').split(', ')) <= {'propext','Classical.choice','Quot.sound'},row
 run('leanchecker',m)
 log[-1].update(checked=names,sha256=hashlib.sha256(src.encode()).hexdigest())
 P('run.json').write_text(json.dumps(log,indent=2))
