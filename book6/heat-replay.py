import sys,os,subprocess as sp,json,hashlib,re
from pathlib import Path as P
if not __debug__:raise RuntimeError('Run without -O')
os.environ['LEAN_PATH']='.'+os.pathsep+os.getenv('LEAN_PATH','')
receipt=[]
def run(*cmd):
 r=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 receipt.append(dict(command=cmd,exit=r.returncode,output=r.stdout))
 P('heat-receipt.json').write_text(json.dumps(receipt,indent=1))
 print(*cmd,'exit',r.returncode,flush=True)
 r.check_returncode()
 return r.stdout
assert '4.32.0' in run('lean','--version')
src=P('HeatLoss.lean').read_text()
assert not re.search(r'\b(sorry|admit|axiom|native_decide|unsafe)\b',src)
out=run('lean','-o','HeatLoss.olean','HeatLoss.lean')
names=re.findall('^theorem (\\w+)',src,re.M)
assert len(set(names))==len(names)==len(out.splitlines())==5
for name in names:
 row=next(s for s in out.splitlines() if s.startswith("'HeatLoss."+name+"' depends on axioms: ["))
 assert set(row.split('[')[1].rstrip(']').split(', '))<={'Classical.choice','propext','Quot.sound'}
run('leanchecker','HeatLoss')
extra=run('lean','-o','HeatLimit.olean','HeatLimit.lean')
assert extra.strip()=="'HeatLoss.infiniteRecovery' depends on axioms: [propext, Classical.choice, Quot.sound]"
run('leanchecker','HeatLimit')
log=run(sys.executable,'heat-certificate.py')
assert 'Two infeasible mutations rejected' in log
P('heat-certificate.log').write_text(log)
base='ch-geometry-of-information-loss'
log=run(sys.executable,base+'-verify.py')
assert len(re.findall('^PASS',log,re.M))==45
P(base+'-verify.out.txt').write_text(log)
run(sys.executable,base+'-phat.py')
run(sys.executable,'heat-index.py')
