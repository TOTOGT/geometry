import json,sys,pathlib
def require(b,msg):
 if not b:raise ValueError(msg)
def check(path,expected):
 graph={};roots={}
 for line in open(path):
  kind,(name,data)=json.loads(line)
  dest=roots if kind=='root' else graph
  require(name not in dest,'duplicate '+name)
  dest[name]=data if kind=='root' else (kind,*data)
 require(sorted(expected)==sorted(roots) and len(expected)>0,'root mismatch')
 used=set();rows={}
 for n,ax in roots.items():
  seen=set();stack=[n]
  require(graph[n][0]=='theorem','not a theorem '+n)
  while stack:
   k=stack.pop()
   if k in seen:continue
   seen.add(k)
   kind,t,v=graph[k]
   stack.extend(t);stack.extend(v)
  actual={k for k in seen if graph[k][0]=='axiom'}
  require(actual==set(ax),'collectAxioms mismatch '+n+str(actual^set(ax)))
  require(actual<={'propext','Classical.choice','Quot.sound'},'unexpected axiom '+str(actual))
  used.update(seen)
  rows[n]=dict(constants=len(seen),axioms=sorted(actual),other_roots=sorted((seen&roots.keys())-{n}),direct_type=sorted(graph[n][1]),direct_proof=sorted(graph[n][2]))
 require(used==graph.keys(),'orphan nodes')
 return rows
if __name__=='__main__':
 rows=check('graph.jsonl',pathlib.Path('roots.txt').read_text().splitlines())
 pathlib.Path('summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 for n,r in rows.items():print(n,r['constants'],','.join(r['other_roots']))
