#!/usr/bin/env python3
"""make_phat_records.py -- PHAT / SLU records for PhaseDrift.lean.

Every record is built from the real source: the statement text and line number
are parsed from PhaseDrift.lean, the axiom report is read from axioms.log (the
output of `lean PhaseDrift.lean`), dependencies are the other declarations the
block mentions.  Status is KERNEL-CHECKED only if axioms.log reports the theorem
and carries no error or sorryAx.  Illustrative .ckfu-style text (PHAT-SLU-DESIGN-NOTE
v4 section 3), not a PHAT specification.
"""
import hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "PhaseDrift.lean").read_text()
log = (HERE / "axioms.log").read_text()
L = src.splitlines()
V3 = "dm3_toy_model_v3.tex (Zenodo 10.5281/zenodo.21147306; PDF md5 bc48106c305c70859ddb204528e77cc3)"
BAD = ("error" in log) or ("sorryAx" in log)

DEFS = ["delta", "eps", "Y12", "flow", "lieDelta", "lieEps", "Zfield", "rdot", "zdot",
        "Omegadot", "Omega", "torque2", "torque", "coupled"]

# name: (slu, provenance, not_established)
I = {
 "delta_rate": ("Along the product field Y12 the quantity delta, theta one minus two theta two, changes at the constant rate minus three.", V3+" l.437", "Arithmetic of the paper is right; its reading as decay is not (see decay_ode_false)."),
 "delta_flow": ("Following the product field for time t changes delta by exactly minus three t: it drifts linearly.", V3+" l.436-438", "Statement is on the universal cover (rational coordinates); no angle wrap-around."),
 "decay_ode_false": ("The equation delta-dot equals minus three delta, which the paper needs for decay, is false at delta equal zero.", V3+" l.437-438", ""),
 "gamma12_not_invariant": ("The set theta one equals two theta two is not preserved by the product field: a point on it leaves it.", V3+" l.376, 380, 437", ""),
 "no_multiplier": ("No function of time c can make delta at time t equal delta at zero times c of t, so delta times e to the minus three t is impossible for any c.", V3+" l.438", "Does not show what delta does on the circle (mod 2 pi)."),
 "delta_invariant_iff": ("For a constant field with components w one and w two, the set delta equals zero is preserved exactly when w one equals two w two.", V3+" l.380", ""),
 "deposited_not_delta_resonant": ("The deposited frequencies one and two do not satisfy w one equals two w two.", V3+" l.353-354, 376", ""),
 "eps_rate": ("Along the product field the quantity eps, theta two minus two theta one, has rate zero.", V3+" l.353-354", ""),
 "eps_flow": ("Following the product field, eps never changes.", V3+" l.353-354", ""),
 "eps_zero_invariant": ("The set eps equals zero is preserved by the product field.", V3+" l.353-358", ""),
 "eps_not_attracting": ("Two points with eps values differing by one keep that difference forever, so nothing is attracted to eps equals zero.", V3+" l.353-358, 376", "Cover coordinates; on the torus the statement is about the lifts."),
 "delta_under_Z": ("The paper's gradient field acts on delta at rate minus ten delta, not minus two delta.", V3+" l.362-363, 369-370", ""),
 "U_rate": ("With U equal to delta squared over five, its rate under that field is minus twenty U.", V3+" l.369-370", ""),
 "claimed_rate_wrong": ("The paper's claimed rate of minus four U is false whenever delta is not zero.", V3+" l.370", ""),
 "rescaled_rate": ("If the field is divided by five, the rate minus four U is correct; the paper omits that normalization.", V3+" l.369-370", "Shows what normalization would make the claim true; does not say what the authors intended."),
 "rdot_at": ("At r equals three halves and z equals zero, the radial rate is minus seven eighths.", V3+" l.95 (eq. 1.1), z = 0 so e^{-z} = 1", ""),
 "zdot_at": ("At that state the vertical rate is seven fourths.", V3+" l.97 (eq. 1.3)", ""),
 "Omega_at": ("At that state the angular velocity of equation 1.2 is one third.", V3+" l.96 (eq. 1.2)", "Rests on eq. 1.2; the abstract (l.51) says theta-dot equals one."),
 "Omegadot_at": ("At that state the angular acceleration is thirty-five eighteenths.", V3+" l.95-97", "Uses hand-derived partial derivatives (see the file header); not derived by the kernel."),
 "L_at": ("At that state the angular momentum r squared times omega is three quarters.", V3+" l.96", ""),
 "torque_V3_at": ("At that state the required torque for equation 1.2 is seven halves.", V3+" l.95-97", "Hand-derived partials; the torque identity is arithmetic given them."),
 "torque_LAW3M_at": ("With constant angular velocity one, the required torque at that state is minus twenty-one eighths.", V3+" l.51, 95", ""),
 "torque_signs_opposite": ("The two models have opposite torque signs at that state.", V3+" l.51, 96", ""),
 "torque_routes_agree_at": ("Computing the torque two different ways gives the same value at that state.", V3+" l.95-97", "A consistency check on the hand-derived partials, not a proof of them."),
 "torque_routes_agree": ("The two ways of computing the torque agree for every nonzero r at z equal zero.", V3+" l.95-97", "z = 0 slice only."),
 "eps_coupled": ("With coupling terms a and b through any function s, eps changes at rate minus b plus two a, times s of eps.", "new construction (not in V3)", "The coupling is proposed here, not in the deposit."),
 "eps_zero_stays": ("If s of zero is zero, the set eps equals zero stays invariant under the coupled field.", "new construction", ""),
 "eps_linear": ("With the linear coupling s equal to the identity, eps changes at rate minus b plus two a, times eps.", "new construction", "Linear coupling on the cover; the sine version on the torus needs real analysis."),
 "exponent_minus_three": ("If b plus two a equals three, the transverse exponent is exactly minus three.", "new construction", "Exponent of the linear model; sin'(0) = 1 and the torus Lyapunov argument are not formalized."),
 "master_slave_exponent": ("With a equal to zero and b equal to three, the exponent is minus three.", "new construction", ""),
 "mutual_exponent": ("With a and b both equal to one, the exponent is minus three.", "new construction", ""),
 "uncoupled_neutral": ("With no coupling the exponent is zero: the resonance is neutral.", V3+" l.376", ""),
}

# parse theorem blocks
blocks = []
i = 0
while i < len(L):
    m = re.match(r"theorem (\w+)", L[i])
    if m:
        j = i + 1
        while j < len(L) and not re.match(r"(theorem|def|/-|end |#print|abbrev)", L[j]):
            j += 1
        blocks.append((m.group(1), i + 1, "\n".join(L[i:j]).rstrip()))
        i = j
    else:
        i += 1
names = [b[0] for b in blocks]
assert set(names) == set(I), (set(names) ^ set(I))

def statement(txt):
    s = txt.split(":=", 1)[0]
    return re.sub(r"\s+", " ", s).strip()

def axioms_for(n):
    m = re.search(r"'PhaseDrift\.%s' (depends on axioms: \[[^\]]*\]|does not depend on any axioms)" % re.escape(n), log)
    return m.group(1) if m else None

recs = []
for n, ln, txt in blocks:
    slu, prov, noest = I[n]
    body = txt
    deps_t = [m for m in names if m != n and re.search(r"\b%s\b" % re.escape(m), body)]
    deps_d = [d for d in DEFS if re.search(r"\b%s\b" % re.escape(d), body)]
    ax = axioms_for(n)
    status = "KERNEL-CHECKED" if (ax and not BAD) else "NOT CHECKED"
    r = {"id": "pd-" + n, "tier": "kernel-checked" if status == "KERNEL-CHECKED" else "unchecked",
         "slu": slu, "math_lean_statement": statement(txt), "lean": "PhaseDrift.lean line %d" % ln,
         "provenance": prov, "depends_theorems": ["pd-" + d for d in deps_t],
         "depends_definitions": deps_d, "axioms": ax, "status": status,
         "calc": "sh verify.sh  (lean PhaseDrift.lean; lean -o; leanchecker)",
         "not_established": noest}
    r["sha256"] = hashlib.sha256(json.dumps(r, sort_keys=True, ensure_ascii=False,
                                            separators=(",", ":")).encode()).hexdigest()
    recs.append(r)

ctx = {"file": "PhaseDrift.lean", "sha256": hashlib.sha256(src.encode()).hexdigest(),
       "lean": "Lean 4.32.0, core only (no Mathlib)", "axioms_log_sha256": hashlib.sha256(log.encode()).hexdigest(),
       "kernel_replay": "leanchecker PhaseDrift, exit 0 (see verify.sh)",
       "controls": "Controls.lean: five false variants rejected",
       "not_checked": ["ODE existence/uniqueness; e^{-3t}", "sin'(0)=1 and the torus Lyapunov argument",
                       "hand-derived partials dOmega/dr, dOmega/dz", "semantic fidelity to the intended model",
                       "contact structure"]}
(HERE / "PhaseDrift.records.json").write_text(json.dumps({"context": ctx, "records": recs}, indent=1, ensure_ascii=False) + "\n")

out = ["-- PHAT / SLU records for PhaseDrift.lean (dm3 toy model, Zenodo V3)",
       "-- Illustrative .ckfu-style text (PHAT-SLU-DESIGN-NOTE v4, section 3). Not a PHAT specification.",
       "-- file PhaseDrift.lean sha256 %s" % ctx["sha256"], "-- %s" % ctx["lean"], ""]
for r in recs:
    out += ["object %s" % r["id"],
            "    slu:         %s" % r["slu"],
            "    lean:        %s" % r["math_lean_statement"],
            "    source:      %s" % r["lean"],
            "    provenance:  %s" % r["provenance"],
            "    depends:     %s" % (", ".join(r["depends_theorems"] + r["depends_definitions"]) or "none"),
            "    axioms:      %s" % r["axioms"],
            "    calc:        %s" % r["calc"],
            "    status:      %s" % r["status"]]
    if r["not_established"]:
        out.append("    not established: %s" % r["not_established"])
    out += ["end", ""]
(HERE / "PhaseDrift.ckfu").write_text("\n".join(out))
bad = [r["id"] for r in recs if r["status"] != "KERNEL-CHECKED"]
print("records:", len(recs), " kernel-checked:", len(recs) - len(bad), " not:", bad)
sys.exit(1 if bad else 0)
