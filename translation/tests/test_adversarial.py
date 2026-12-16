"""Adversarial suite: each case corrupts one thing and requires the independent checker (or tl.validate) to notice.
Pins are re-computed after a source mutation, so these test the checks themselves, not just the pin hashes."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import copy, json, os, subprocess, sys, unittest, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "check"))
import independent_check as ic
import tl

REPO = os.environ.get("GEOMETRY_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the checkout this file is in, unless overridden
LED = json.load(open(ROOT + "/ledger/ledger.json")); SRC = json.load(open(ROOT + "/sources.json"))
BASE = ic.git_getter(REPO)


def world(over=None, led=None, repin=True):
    over = over or {}
    src = copy.deepcopy(SRC)
    if repin:
        for s in src["sources"]:
            if s["key"] in over: s["sha256"] = hashlib.sha256(over[s["key"]]).hexdigest()
    keyof = {s["path"] + s["commit"]: s["key"] for s in SRC["sources"]}
    get = lambda s: over.get(keyof[s["path"] + s["commit"]], None) or BASE(s)
    return led or copy.deepcopy(LED), src, get


def check(over=None, led=None, reviews=(), repin=True):
    l, s, g = world(over, led, repin)
    return ic.run(l, s, list(reviews), g)


def unit(led, i): return next(u for u in led["units"] if u["id"] == i)
def raw(key): return BASE(next(s for s in SRC["sources"] if s["key"] == key))


class Adversarial(unittest.TestCase):
    def test_baseline_has_no_failures(self):
        r = check()
        self.assertFalse([(i, k) for i, x in r.items() for k, v in x["gates"].items() if v["status"] == "FAIL"])
        self.assertEqual(sum(x["accepted"] for x in r.values()), 0)

    def test_altered_quantifier(self):
        t = raw("pd.lean").decode()
        self.assertIn("¬ ∀ p : Pt", t)
        r = check({"pd.lean": t.replace("¬ ∀ p : Pt", "¬ ∃ p : Pt", 1).encode()})
        self.assertEqual(r["b6.pd.decay_ode_false"]["gates"]["G3"]["status"], "FAIL")

    def test_omitted_assumption(self):
        t = raw("pd.lean").decode()
        line = next(l for l in t.split("\n") if l.startswith("theorem eps_linear"))
        self.assertIn("(a b : Rat)", line)
        r = check({"pd.lean": t.replace(line, line.replace("(a b : Rat) ", "", 1), 1).encode()})
        self.assertEqual(r["b6.pd.eps_linear"]["gates"]["G3"]["status"], "FAIL")

    def test_sorry_injected(self):
        t = raw("pd.lean").decode()
        line = next(l for l in t.split("\n") if l.startswith("theorem delta_rate"))
        new = line.split(":=")[0] + ":= by sorry"
        r = check({"pd.lean": t.replace(line, new, 1).encode()})
        self.assertEqual(r["b6.pd.delta_rate"]["gates"]["G3"]["status"], "FAIL")

    def test_receipt_with_sorryAx(self):  # legacy receipt path (v2 receipts disabled for this case)
        from unittest import mock
        a = raw("pd.axioms").decode().replace("[propext, Classical.choice, Quot.sound]", "[sorryAx]", 1)
        with mock.patch.object(ic, "v2_table", lambda *x, **k: None):
            r = check({"pd.axioms": a.encode()})
        self.assertTrue(any(x["gates"]["G3"]["status"] == "FAIL" for x in r.values()))

    def test_ledger_forges_axiom_list(self):
        l = copy.deepcopy(LED); unit(l, "b6.pd.delta_rate")["lean"]["axioms"] = []
        self.assertEqual(check(led=l)["b6.pd.delta_rate"]["gates"]["G3"]["status"], "FAIL")

    def test_incorrect_dependency_in_ledger(self):
        l = copy.deepcopy(LED); u = unit(l, "b6.pg.solvesK"); self.assertTrue(u["depends"])
        u["depends"] = u["depends"][1:]
        self.assertEqual(check(led=l)["b6.pg.solvesK"]["gates"]["G2"]["status"], "FAIL")

    def test_incorrect_dependency_in_store(self):
        st = json.loads(raw("pg.store"))
        rec = next(r for r in st["records"] if r["name"] == "solvesK"); rec["uses"] = []
        r = check({"pg.store": json.dumps(st).encode()})
        self.assertEqual(r["b6.pg.solvesK"]["gates"]["G2"]["status"], "FAIL")

    def test_semantic_drift_ledger_only(self):
        l = copy.deepcopy(LED); unit(l, "b6.pd.delta_rate")["slu"] += " It always decays."
        self.assertEqual(check(led=l)["b6.pd.delta_rate"]["gates"]["G2"]["status"], "FAIL")

    def test_semantic_drift_record_edited_without_rehash(self):
        d = json.loads(raw("pd.records")); d["records"][0]["slu"] += " It always decays."
        r = check({"pd.records": json.dumps(d).encode()})
        self.assertEqual(r["b6.pd.delta_rate"]["gates"]["G2"]["status"], "FAIL")

    def test_semantic_drift_everywhere_is_not_accepted(self):
        """Mechanical checks cannot see drift applied consistently to every layer; the review gates must still block acceptance."""
        d = json.loads(raw("pd.records")); rec = d["records"][0]; rec["slu"] += " It always decays."
        body = {k: v for k, v in rec.items() if k != "sha256"}
        rec["sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        l = copy.deepcopy(LED); u = unit(l, "b6.pd.delta_rate"); u["slu"] = rec["slu"]; u["phat"]["record_sha256"] = rec["sha256"]
        r = check({"pd.records": json.dumps(d).encode()}, led=l)["b6.pd.delta_rate"]
        self.assertEqual(r["gates"]["G2"]["status"], "PASS")          # known blind spot, stated
        self.assertEqual(r["gates"]["G4"]["status"], "NOT_ESTABLISHED")
        self.assertFalse(r["accepted"])

    def test_invalid_equivalence_claim(self):
        l = copy.deepcopy(LED); u = unit(l, "b6.pd.delta_rate")
        u["correspondence"] = {"status": "EQUIVALENCE_PROVED", "evidence": [{"kind": "lean-equivalence-proof", "decl": "PhaseDrift.not_a_real_theorem", "receipt": "x"}]}
        self.assertEqual(check(led=l)["b6.pd.delta_rate"]["gates"]["G2"]["status"], "FAIL")
        u["correspondence"]["evidence"] = []
        self.assertTrue(any("R3" in e for e in tl.validate(l)))

    def test_compilation_does_not_substitute(self):
        r = check()["b6.pd.delta_rate"]
        self.assertEqual(r["gates"]["G3"]["status"], "PASS_BY_RECEIPT")
        self.assertEqual(r["gates"]["G1"]["status"], "NOT_ESTABLISHED"); self.assertFalse(r["accepted"])

    def test_source_excerpt_tampered(self):
        l = copy.deepcopy(LED); unit(l, "b6.pd.delta_rate")["source"]["excerpt_sha256"] = "0" * 64
        self.assertEqual(check(led=l)["b6.pd.delta_rate"]["gates"]["G1"]["status"], "FAIL")

    def test_pinned_source_changed_is_flagged(self):
        r = check({"pd.lean": raw("pd.lean") + b"\n"}, repin=False)
        self.assertEqual(r["b6.pd.delta_rate"]["gates"]["G3"]["status"], "FAIL")

    def test_reviews(self):
        dg = ic.digest(unit(LED, "b6.pd.delta_rate"))
        mk = lambda who, g, d=dg: {"unit": "b6.pd.delta_rate", "gate": g, "reviewer": who, "verdict": "PASS", "evidence": "e", "digest": d}
        r = check(reviews=[mk("Sonnet 5.5", "G4")])["b6.pd.delta_rate"]
        self.assertEqual(r["gates"]["G4"]["status"], "NOT_ESTABLISHED")          # self-review ignored
        r = check(reviews=[mk("GPT", "G4", "stale")])["b6.pd.delta_rate"]
        self.assertEqual(r["gates"]["G4"]["status"], "NOT_ESTABLISHED")          # stale digest ignored
        r = check(reviews=[mk("GPT", "G4")])["b6.pd.delta_rate"]
        self.assertEqual(r["gates"]["G4"]["status"], "PASS"); self.assertEqual(r["gates"]["G1"]["status"], "NOT_ESTABLISHED")
        self.assertFalse(r["accepted"])                                           # one layer never substitutes for another
        r = check(reviews=[mk("GPT", g) for g in ("G1", "G4", "G5")])["b6.pd.delta_rate"]
        self.assertTrue(r["accepted"])


if __name__ == "__main__": unittest.main()
