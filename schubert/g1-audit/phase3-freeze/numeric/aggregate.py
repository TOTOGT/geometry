# Rebuilds case-table.md and summary.json from the g1v2_*.json files in this directory.
import json,glob,collections
runs=[json.load(open(f)) for f in sorted(glob.glob("g1v2_p*_s[123].json"))]
m4=[json.load(open(f)) for f in sorted(glob.glob("g1v2_m4_*.json"))]
cases=collections.OrderedDict()
for run in runs+m4:
    for r in run:
        k=(r["m"],tuple(r["mu"]),r["j"])
        c=cases.setdefault(k,dict(len=r["length_demazure"],dimgeo=set(),exp=r["aug_demazure"],ranks=[],sat=0,n=0))
        c["ranks"].append(r["rank"]); c["dimgeo"].add(r["dim_geometric"]); c["n"]+=1; c["sat"]+=r["rank_saturated"]
        assert c["exp"]==r["aug_demazure"]
bad=[k for k,c in cases.items() if set(c["ranks"])!={c["exp"]}]
lines=["| m | coset sign vector mu | l(w) | dim X_w (geometric Jacobian) | j | aug(D_w e^{j omega}) | sampled rank values over runs | runs |","|---|---|---|---|---|---|---|---|"]
for (m,mu,j),c in cases.items():
    lines.append(f"| {m} | {','.join('+' if x>0 else '-' for x in mu)} | {c['len']} | {sorted(c['dimgeo'])[0]} | {j} | {c['exp']} | {sorted(set(c['ranks']))} | {c['n']} |")
open("case-table.regenerated.md","w").write("\n".join(lines)+"\n")
print("distinct cases",len(cases),"mismatches",len(bad),"evaluations",sum(c["n"] for c in cases.values()),"saturated",sum(c["sat"] for c in cases.values()))
