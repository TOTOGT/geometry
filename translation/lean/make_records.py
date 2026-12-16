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
     "antipodal_lower_bound": "‖x‖ ≤ max ‖d - x‖ ‖d - -x‖",
     "decoder_upper_bound": "∑ j ∈ Finset.range n, (decoder (α * a j) (β / ε ^ 2) (σ j) (x j) (η j) - x j) ^ 2 ≤ α + β",
     "diagDecoder_eq": "diagDecoder α β ε a σ (fun k => σ k * x k + η k) j = decoder (α * a j) (β / ε ^ 2) (σ j) (x j) (η j)",
     "diagonal_minimax": "(∀ D : (ℕ → ℝ) → (ℕ → ℝ), ∃ x η : ℕ → ℝ, ∑ j ∈ Finset.range n, a j * x j ^ 2 ≤ 1 ∧ ∑ j ∈ Finset.range n, η j ^ 2 ≤ ε ^ 2 ∧ α + β ≤ ∑ j ∈ Finset.range n, (D (fun k => σ k * x k + η k) j - x j) ^ 2) ∧",
     "minimax_optimal": "(∀ D : G → E, ∃ x ∈ S, r ≤ ‖D (R x) - x‖) ∧ (∀ x ∈ S, ‖D0 (R x) - x‖ ≤ r)"}
NE = {"dual_tail": "Abstract tail lemma only; the full dual feasibility for the worked example and the chapter's LP are not formalised.",
      "tail_mass_a": "One half of the primal tail reduction (budgets); the statement that the reduced point is again admissible and has the same objective is not assembled.",
      "tail_mass_b": "The other budget; the objective equality (total mass preserved) is by construction and not stated as a theorem.",
      "decoder_upper_bound": "Finite diagonal model with noise budget sum eta^2 <= eps^2; relation of this noise model to the chapter's observation map and infinite-mode truncation (tail reduction assembly) is not formalised.",
      "diagDecoder_eq": "Definitional unfolding only.",
      "diagonal_minimax": "Certificate form: the dual-feasible (alpha, beta) and the primal witness xs with squared norm alpha + beta are hypotheses, not constructed. Producing them for the heat-equation example rigorously (validated numerics or an analytical argument), the infinite-mode extension via the tail reductions, and the identification of this model with the chapter's observation map are open.",
      "minimax_optimal": "Abstract theorem. Instantiating S, R, D0 and the witness for the heat-equation setting, and proving hup from decoder_upper_bound, is open (GPT items A11, C).",
      "antipodal_lower_bound": "Normed-space core of the lower bound only; the construction of the witness x* from the LP optimum and its consistency with the zero record are not formalised."}
recs = []
_rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AlgebraicBound.receipt.json")
_ax = json.load(open(_rp)).get("axioms", {}) if os.path.exists(_rp) and json.load(open(_rp)).get("schema") == "lean-receipt/2" else {}
for n, sl in tl.IL_SLU.items():
    _k = "InfoLoss." + n in _ax
    r = {"id": "il-" + n, "tier": "kernel-checked" if _k else "written-not-compiled", "slu": sl, "math": M[n],
         "provenance": "Heat-Recovery v0.5.1, 'The best possible decoder' (chapter HTML l.265-268; Heat.tex l.697 as cited by gil-S4, unchecked)" if n not in NE else "translator-authored lemma supporting the chapter's tail/lower-bound arguments (GPT review items A7, A8, A11); no source passage",
         "depends": ["il-" + x for x in tl.IL_DEPS.get(n, [])], "calc": ("lean/run_lean.sh; receipt lean/AlgebraicBound.receipt.json; " if _k else "lean/run_lean.sh (not yet run); ") + "check/identity_check.py for the identity", "run_line": "", "status": "KERNEL-CHECKED" if _k else "NOT COMPILED",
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
