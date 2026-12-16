#!/usr/bin/env python3
"""Regenerate AlgebraicBound.records.json (PHAT records, same sha256 scheme as the gil/pd records) and re-pin sources.json."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.argv = ["x"]
import tl
M = {"identity": "dd A B s * (A * x ^ 2 + B * η ^ 2) - (A * x - B * s * η) ^ 2 = A * B * (s * x + η) ^ 2",
     "identity_nonneg": "0 ≤ dd A B s * (A * x ^ 2 + B * η ^ 2) - (A * x - B * s * η) ^ 2",
     "decoder_error": "decoder A B s x η - x = (B * s * η - A * x) / dd A B s",
     "err_sq_le": "(decoder A B s x η - x) ^ 2 ≤ (A * x ^ 2 + B * η ^ 2) / dd A B s",
     "err_sq_le_of_one_le": "(decoder A B s x η - x) ^ 2 ≤ A * x ^ 2 + B * η ^ 2",
     "dual_tail": "∀ j, K + 1 ≤ j → 1 ≤ α * a j + β * b j",
     "tail_mass_a": "a (K + 1) * ∑ j ∈ T, z j ≤ ∑ j ∈ T, a j * z j",
     "tail_mass_b": "∑ j ∈ T, b j * z j = 0",
     "antipodal_lower_bound": "‖x‖ ≤ max ‖d - x‖ ‖d - -x‖"}
NE = {"dual_tail": "Abstract tail lemma only; the full dual feasibility for the worked example and the chapter's LP are not formalised.",
      "tail_mass_a": "One half of the primal tail reduction (budgets); the statement that the reduced point is again admissible and has the same objective is not assembled.",
      "tail_mass_b": "The other budget; the objective equality (total mass preserved) is by construction and not stated as a theorem.",
      "antipodal_lower_bound": "Normed-space core of the lower bound only; the construction of the witness x* from the LP optimum and its consistency with the zero record are not formalised."}
recs = []
for n, sl in tl.IL_SLU.items():
    r = {"id": "il-" + n, "tier": "written-not-compiled", "slu": sl, "math": M[n],
         "provenance": "Heat-Recovery v0.5.1, 'The best possible decoder' (chapter HTML l.265-268; Heat.tex l.697 as cited by gil-S4, unchecked)" if n not in NE else "translator-authored lemma supporting the chapter's tail/lower-bound arguments (GPT review items A7, A8, A11); no source passage",
         "depends": ["il-" + x for x in tl.IL_DEPS.get(n, [])], "calc": "lean/run_lean.sh (not yet run); check/identity_check.py for the identity", "run_line": "", "status": "NOT COMPILED",
         "not_established": NE.get(n, "Variable mapping to the chapter's alpha, beta, epsilon, sigma_j is a reconstruction; summation over modes and the budget constraints are not formalised here.")}
    r["sha256"] = hashlib.sha256(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    recs.append(r)
here = os.path.dirname(os.path.abspath(__file__))
json.dump({"context": {"file": "AlgebraicBound.lean"}, "records": recs}, open(os.path.join(here, "AlgebraicBound.records.json"), "w"), indent=1, ensure_ascii=False)
sp = os.path.join(here, "..", "sources.json"); src = json.load(open(sp))
for s in src["sources"]:
    if s["key"] in ("il.lean", "il.records"):
        b = open(os.path.join(here, "..", s["path"]), "rb").read(); s["sha256"] = hashlib.sha256(b).hexdigest(); s["bytes"] = len(b)
json.dump(src, open(sp, "w"), indent=1)
print(len(recs), "records")
