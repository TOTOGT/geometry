import hashlib,re,json
from pathlib import Path as P
h=lambda b:hashlib.sha256(b).hexdigest()
raw=P('PhaseGeneral.lean').read_bytes()
assert h(raw)==json.loads(P('results.json').read_text())['sha256']
ls=raw.splitlines(True)
nodes={h(l):l.decode() for l in ls}
order=[h(l) for l in ls]
assert b''.join(nodes[k].encode() for k in order)==raw
notes="""Cancel the common angular drive to obtain k = b + 2a.
Differentiate the exponential multiplier.
Express the sine of twice an arctangent in rational form.
Verify the nonlinear phase ODE for the displayed trajectory.
Evaluate the logarithmic rate of the positive gain.
Linearize at phase zero.
Linearize at the antipodal equilibrium.
Evaluate the vector field at zero.
Evaluate the field at pi.
Positive k forces the exponential gain to zero.
Continuity transfers decay to the explicit lifted path.
Bound its magnitude using tangent comparison and oddness.
Differentiate the Lyapunov function for a phase trajectory.
Obtain the phase derivative from the two oscillator velocities.
Derive the Lyapunov derivative directly from those velocities.
Recover the initial angle on the open principal interval.
Compute sensitivity to initial phase at lock.
Evaluate the logarithmic sensitivity rate for positive time.
Differentiate the sine feedback along the phase law.
Differentiate first-body momentum with variable radius and baseline speed.""".splitlines()
records=[]
for i,l in enumerate(ls):
 if not l.startswith(b'theorem '):continue
 name=l.decode().split()[1];j=i+1
 while j<len(ls) and ls[j].startswith(b' '):j+=1
 block=b''.join(ls[i:j]).decode()
 records.append(dict(name=name,lines=[i+1,j],sha256=h(block.encode()),meaning=notes[len(records)],uses=[r['name'] for r in records if re.search(r'\b'+r['name']+r'\b',block)]))
assert len(records)==20
P('PHAT-SLU.json').write_text(json.dumps(dict(file='PhaseGeneral.lean',sha256=h(raw),records=records,nodes=nodes,order=order),indent=1,ensure_ascii=False))
print(len(ls),len(records))
