#!/usr/bin/env python3
"""Generate EXEMPLAR-<unit>.md: the dossier a separate reviewer needs to decide gates G1, G4, G5 for one unit."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import independent_check as ic
uid = sys.argv[1] if len(sys.argv) > 1 else "b6.pd.delta_rate"; repo = sys.argv[2] if len(sys.argv) > 2 else "."
led = json.load(open(ROOT + "/ledger/ledger.json")); gates = json.load(open(ROOT + "/ledger/gates.json"))["units"][uid]
u = next(x for x in led["units"] if x["id"] == uid); dg = ic.digest(u)
src = {s["key"]: s for s in json.load(open(ROOT + "/sources.json"))["sources"]}
get = ic.git_getter(repo)
tex = get(src["dm3.tex"]).decode().split("\n"); lean = get(src["pd.lean"]).decode().split("\n")
nums = [int(x) for x in u["source"]["locator"][2:].replace("-", ",").split(",") if x.strip().isdigit()]
lo, hi = max(1, min(nums) - 6), max(nums) + 3
L = ["# Exemplar dossier: %s" % uid, "", "Unit digest (binds a review to this exact content): `%s`" % dg, "",
     "## Claim in the book", "dm3_toy_model_v3.tex (pinned %s, sha256 %s…), lines %d-%d:" % (src["dm3.tex"]["commit"][:8], src["dm3.tex"]["sha256"][:12], lo, hi), "```"] + \
    ["%d: %s" % (i, tex[i - 1]) for i in range(lo, hi + 1)] + ["```", "The Lean field Y12 = (1,2) cites tex line 376 for the product field; context:", "```"] + ["%d: %s" % (i, tex[i - 1]) for i in range(373, 380)] + ["```", "Cited location: %s" % u["source"]["locator"], "",
     "## SLU", u["slu"], "", "## Lean (PhaseDrift.lean, pinned %s)" % src["pd.lean"]["commit"][:8], "Statement: `%s`" % u["lean"]["statement"], "Definitions it depends on (verbatim):", "```"]
L += lean[26:46] + ["```", "Axioms (declaration-level, from the v2 compile receipt): %s" % u["lean"]["axioms"], "",
     "## Machine gates (independent checker)"] + ["- %s: %s. %s" % (k, v["status"], v["detail"]) for k, v in gates["gates"].items()] + \
    ["", "## What the author states is NOT established", u["assumptions"] or "(nothing recorded)", "",
     "## Questions for the reviewer", "- G1 source fidelity: does the cited passage state this claim, including assumptions and quantifiers? Note the book's later use (e^{-3t} decay) is a separate claim that the ledger records as false (unit `b6.pd.decay_ode_false`).",
     "- G4 SLU correspondence: does the SLU sentence mean the Lean statement and the book's arithmetic claim?",
     "- G5 independent verification: reproduce the machine gates yourself (REPRODUCE.md) and try to break the unit.", "",
     "## How to record a review (append to ledger/reviews.json, key `reviews`)", "```json",
     json.dumps({"unit": uid, "gate": "G1", "reviewer": "<your name>", "verdict": "PASS or FAIL", "evidence": "<what you checked>", "digest": dg}, indent=1), "```",
     "Reviews by the translating agent (Claude / Sonnet 5.5) are ignored. A review of an older digest is ignored."]
open(os.path.join(ROOT, "EXEMPLAR-%s.md" % uid.split(".")[-1]), "w").write("\n".join(L) + "\n")
print("EXEMPLAR-%s.md written" % uid.split(".")[-1])
