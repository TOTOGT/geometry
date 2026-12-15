from pathlib import Path as P
import re,subprocess as sp,os,json,hashlib
os.environ['LEAN_PATH']='.:'+os.environ.get('LEAN_PATH','')
src=P('PhaseGeneral.lean').read_bytes()
names=re.findall(r'^theorem (\w+)',src.decode(),re.M)
if len(set(names))!=20 or re.search(rb'\b(sorry|admit|axiom|native_decide|unsafe)\b',src):raise ValueError('source')
log={'sha256':hashlib.sha256(src).hexdigest(),'commands':[]}
def run(*cmd):
 r=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 log['commands'].append([cmd,r.returncode,r.stdout])
 P('results.json').write_text(json.dumps(log,indent=2))
 print(cmd,r.returncode,r.stdout[:250],flush=True)
 r.check_returncode()
 return r.stdout
if '4.32.0' not in run('lean','--version'):raise ValueError('pin')
out=run('lean','-o','PhaseGeneral.olean','PhaseGeneral.lean')
if 'warning:' in out or len(out.splitlines())!=len(names):raise ValueError(out)
for n in names:
 line=next(x for x in out.splitlines() if x.startswith("'PhaseGeneral."+n+"' depends on axioms: ["))
 if not set(line.split('[')[1].rstrip(']').split(', '))<={'propext','Classical.choice','Quot.sound'}:raise ValueError(line)
run('leanchecker','PhaseGeneral')
print('PASS',len(names))
