#!/usr/bin/env python3
"""make_phat_records.py -- PHAT / SLU records for the general-coupling folder.  Illustrative .ckfu-style text
(PHAT-SLU-DESIGN-NOTE v4 section 3), not a PHAT specification.  Statuses come from the run, never typed:
  KERNEL            Coupled.lean theorem, present in axioms report with standard axioms only (core Lean replay)
  NUMERIC-PASS      a PASS line of general_check.out
  PAPER             proof in GENERAL.md; not machine-checked
  DRAFT-UNCOMPILED  PhaseGeneral.lean declaration, never compiled
Run after verify-general.sh (needs Coupled.axioms.log and general_check.out)."""
import hashlib, json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
rd = lambda f: (H/f).read_text()
S = {  # name: (slu, provenance, not_established)
 "eps_rate": ("With any real a and b, the phase mismatch changes at rate minus (b plus two a) times sin eps.", "GENERAL.md G0; V3 l.353-354, 376", ""),
 "sq_nonneg'": ("A rational times itself is not negative.", "helper", ""),
 "lyap_value": ("The derivative of V = 1 - cos eps along the flow is minus k times sin squared.", "GENERAL.md G3", "The chain rule V' = sin eps * eps' is not formalised."),
 "lyap_nonpos": ("When k is not negative, V does not increase.", "GENERAL.md G3", "Same chain-rule caveat."),
 "lyap_nonneg_of_neg": ("When k is not positive, V does not decrease.", "GENERAL.md G3", "Same chain-rule caveat."),
 "lyap_zero": ("When k is zero, V is constant.", "GENERAL.md G3", ""),
 "lin_zero": ("Given cos 0 = 1, the slope of minus k sin at 0 is minus k.", "GENERAL.md G3", "cos 0 = 1 is a hypothesis here."),
 "lin_pi": ("Given cos pi = -1, the slope of minus k sin at pi is plus k.", "GENERAL.md G3", "cos pi = -1 is a hypothesis here."),
 "torque1": ("The torque of body 1 splits into the uncoupled V3 torque plus two coupling terms.", "GENERAL.md G5; V3 l.95-97", "w' = Om' - a k s c is supplied as a hypothesis (chain rule not formalised)."),
 "torque_V3_value": ("At r = 3/2, z = 0 the uncoupled torque is 7/2.", "GENERAL.md G5; PhaseDrift.torque_V3_at", ""),
 "torque1_at": ("At that state the coupled torque is 7/2 minus (21/8) a s minus (9/4) a k s c.", "GENERAL.md G5", "Uses the F, Om, Om' values from PhaseDrift, which rest on hand-derived partials proved for general r, z by Phase.angular (not replayed here)."),
 "body2": ("Under an assumed unit inertia, body 2's angular acceleration is b k s c.", "GENERAL.md G5", "Unit inertia and the existence of a second body are assumptions; V3 has no second radius."),
 "exchange": ("The coupling terms of the two bodies combine into one expression.", "GENERAL.md G5", "Same assumption as body2."),
}
ax = rd("Coupled.axioms.log"); src = rd("Coupled.lean"); recs = []
names = re.findall(r"^theorem (\S+)", src, re.M)
assert set(names) == set(S), set(names) ^ set(S)
for n in names:
    m = re.search(r"'Coupled\.%s' depends on axioms: \[([^\]]*)\]" % re.escape(n), ax)
    ok = bool(m) and "sorryAx" not in m.group(1) and set(x.strip() for x in m.group(1).split(",")) <= {"propext","Classical.choice","Quot.sound"}
    slu, prov, ne = S[n]
    line = src[:src.index("theorem %s" % n)].count("\n") + 1
    recs.append(dict(id="gc-"+n, tier="kernel", slu=slu, lean="Coupled.lean line %d" % line, provenance=prov,
                     calc="sh verify-general.sh", status="KERNEL" if ok else "FAIL", not_established=ne))
# draft file
P = rd("PhaseGeneral.lean")
for n in re.findall(r"^theorem (\w+)", P, re.M):
    recs.append(dict(id="gc-draft-"+n, tier="draft", slu="Generalises the k = 3 statement of the same name in Phase.lean to any real k.",
                     lean="PhaseGeneral.lean (never compiled)", provenance="Phase.lean", calc="lake env lean PhaseGeneral.lean  (NOT RUN)",
                     status="DRAFT-UNCOMPILED", not_established="No compile, no axiom report. pathBoundK uses an unverified lemma name."))
paper = [("G1","Existence: 2 arctan(tan(e0/2) e^{-kt}) solves eps' = -k sin eps for every real k, for all time."),
         ("G2","Uniqueness: any solution with the same start equals it (Gronwall with sine 1-Lipschitz)."),
         ("G3","Torus convergence: k>0 every start except the antipode converges to 0 at rate e^{-kt}; k=0 neutral; k<0 swapped."),
         ("G4","Locked phases: the integral of sin eps over [0, infinity) is e0/k, which fixes the limits of theta1 - t and theta2 - 2t."),
         ("G5","Coupled angular-momentum balance (algebra kernel-checked in the gc-torque1 family; chain rule not)."),
         ("G6","Contact: no contact form in dimension 4; the tested family on (r,z,eps) fails at the dr-component 2r - 4(r-1)e^{-z}.")]
for k, t in paper:
    recs.append(dict(id="gc-"+k, tier="paper", slu=t, lean="none", provenance="GENERAL.md "+k, calc="python3 general_check.py (G1-G4), python3 contact_check.py (G6)",
                     status="PAPER (not machine-checked)", not_established="Proof written and read by an AI reviewer. Not formalised."))
# numeric lines
for i, l in enumerate(x for x in rd("general_check.out").splitlines() if x.startswith(("PASS", "FAIL"))):
    recs.append(dict(id="gc-num-%02d" % (i+1), tier="control" if "CONTROL" in l else "numeric", slu="The run reports: "+l[5:].split("  ")[0],
                     lean="none", provenance="general_check.py", calc="python3 -I general_check.py", status="NUMERIC-PASS" if l.startswith("PASS") else "FAIL",
                     not_established="Floating-point evidence, not a proof." if "CONTROL" not in l else "A control: the test must reject a false claim."))
for r in recs:
    r["sha256"] = sha(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode())
ctx = dict(coupled_sha256=sha(src.encode()), phase_general_sha256=sha(P.encode()), general_md_sha256=sha(rd("GENERAL.md").encode()))
(H/"general.records.json").write_text(json.dumps(dict(context=ctx, records=recs), indent=1, ensure_ascii=False)+"\n")
out = ["-- PHAT / SLU records, general coupling. Illustrative .ckfu-style text, not a PHAT specification.", ""]
for r in recs:
    out += ["object "+r["id"], "    slu:         "+r["slu"], "    lean:        "+r["lean"], "    provenance:  "+r["provenance"],
            "    calc:        "+r["calc"], "    tier:        "+r["tier"], "    status:      "+r["status"]]
    if r["not_established"]: out.append("    not established: "+r["not_established"])
    out += ["end", ""]
(H/"general.ckfu").write_text("\n".join(out))
from collections import Counter
print(Counter(r["status"] for r in recs))
sys.exit(1 if any(r["status"]=="FAIL" for r in recs) else 0)
