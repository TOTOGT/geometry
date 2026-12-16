#!/usr/bin/env python3
"""Write ledger/review-packet.json: everything a reviewer needs to challenge a unit without trusting the translator.
A review is appended to ledger/reviews.json as {unit, gate, reviewer, verdict, evidence, digest}; digest must equal the unit's current digest."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import independent_check as ic
led = json.load(open(ROOT + "/ledger/ledger.json")); gates = json.load(open(ROOT + "/ledger/gates.json"))["units"]
pk = []
for u in led["units"]:
    g = gates[u["id"]]["gates"]
    ready = u["source"]["resolved"] and g["G2"]["status"] == "PASS" and g["G3"]["status"] in ("PASS", "PASS_BY_RECEIPT")
    pk.append({"unit": u["id"], "digest": ic.digest(u), "ready_for_review": ready,
               "G1_question": "Do the cited source lines state this claim, with the same assumptions and quantifiers?",
               "G4_question": "Does the SLU text mean the same as the Lean statement and the source?",
               "G5_question": "Reproduce the machine gates yourself (see commands) and try to break the unit.",
               "source": {k: u["source"].get(k) for k in ("work", "authoritative_file", "authoritative_sha256", "locator", "excerpt")},
               "slu": u["slu"], "statement": u["lean"].get("statement") or u["math"], "assumptions_and_non_claims": u["assumptions"],
               "lean": {k: u["lean"].get(k) for k in ("file", "decl", "line", "axioms", "receipt")},
               "machine_gates": {k: v["status"] for k, v in g.items()}, "open_obligations": [o["code"] for o in u["obligations"] if o["open"]]})
json.dump({"commands": open(ROOT + "/REPRODUCE.md").read().split("```")[1], "packets": pk}, open(ROOT + "/ledger/review-packet.json", "w"), indent=1, ensure_ascii=False)
print(len(pk), "packets;", sum(p["ready_for_review"] for p in pk), "ready for review")
