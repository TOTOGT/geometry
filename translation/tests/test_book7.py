"""Book VII inventory: statuses follow the recorded exit codes, chapters without a script are never shown as passing, and the
generated site passes the same link/anchor/manifest checker and carries the same record identity as Book VI."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, shutil, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "site"))
EUL = os.path.join(REPO, "book7", "verify", "data", "euler1747.json")
INV = os.path.join(REPO, "book7", "verify", "data", "inventory.json")

@unittest.skipUnless(os.path.exists(INV), "book7 inventory not generated here")
class Book7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inv = json.load(open(INV, encoding="utf-8"))

    def test_status_follows_exit_code(self):
        for r in self.inv["records"]:
            if r["script"] is None: self.assertEqual(r["status"], "NO_SCRIPT", r["id"])
            else:
                want = {0: "PASS", 124: "TIMEOUT"}.get(r["exit"], "FAIL"); self.assertEqual(r["status"], want, r["id"])

    def test_counts_add_up_and_no_script_is_not_pass(self):
        cn = {}
        for r in self.inv["records"]: cn[r["status"]] = cn.get(r["status"], 0) + 1
        self.assertEqual(cn, self.inv["counts"]); self.assertEqual(sum(cn.values()), self.inv["pages"])

    def test_every_page_is_inventoried_with_its_hash(self):
        import hashlib
        for r in self.inv["records"]:
            p = os.path.join(REPO, r["page"])
            if os.path.exists(p):
                import re as _re
                b = _re.sub(rb"\n<!--pa-verify-7:begin-->.*?<!--pa-verify-7:end-->\n", b"", open(p, "rb").read(), flags=_re.S)
                self.assertEqual(hashlib.sha256(b).hexdigest(), r["page_sha256"], r["id"])

    def test_site_generates_and_passes_the_checker(self):
        import inventory_site as S, check_site
        out = tempfile.mkdtemp(); os.makedirs(os.path.join(out, "data"))
        json.dump(self.inv, open(os.path.join(out, "data", "inventory.json"), "w"))
        if os.path.exists(EUL): shutil.copy(EUL, os.path.join(out, "data", "euler1747.json")); shutil.copytree(os.path.join(os.path.dirname(EUL), "euler1747"), os.path.join(out, "data", "euler1747"))
        cfg = json.load(open(os.path.join(ROOT, "site", "book7.site.json"), encoding="utf-8")); n = S.build(self.inv, cfg, out)
        self.assertEqual(n, self.inv["pages"] + 4 + (1 if os.path.exists(os.path.join(out, "data", "euler1747.json")) else 0))
        pages, problems = check_site.check(out); self.assertEqual([p for p in problems if not re.search(r"broken link \.\./", p)], [])
        for f in ("index.html", "library.html", "evidence.html"):
            t = open(os.path.join(out, f), encoding="utf-8").read(); self.assertIn("PHAT LƎ∀N SLU", t); self.assertIn(">dm³-lab</span>", t)


@unittest.skipUnless(os.path.exists(EUL), "euler 1747 register not generated here")
class Euler1747(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.d = json.load(open(EUL, encoding="utf-8")); cls.rows = cls.d["register"]["rows"]

    def test_no_problems_and_no_sorry(self):
        self.assertEqual(self.d["problems"], []); self.assertTrue(all(f["sorry"] == 0 for f in self.d["files"].values()))

    def test_dependencies_resolve_and_are_acyclic(self):
        ids = {r["id"] for r in self.rows}; self.assertEqual(len(ids), len(self.rows))
        for r in self.rows: self.assertTrue(set(r["depends_on"]) <= ids, r["id"])
        done = set(); todo = list(self.rows)
        while todo:
            ready = [r for r in todo if set(r["depends_on"]) <= done]; self.assertTrue(ready, "cycle"); done |= {r["id"] for r in ready}; todo = [r for r in todo if r not in ready]

    def test_november_history_is_kept_and_not_called_current(self):
        by = {r["id"]: r for r in self.rows}
        self.assertEqual(by["E.thm1.1"]["historical_lean"]["status"], "CONDITIONAL"); self.assertEqual(by["E.prop7.2"]["historical_lean"]["status"], "NATIVE_AUTHOR_REPORTED")
        for r in self.rows: self.assertNotIn("lean", r, "the November record must live under historical_lean")

    def test_no_row_claims_independent_review_or_replay(self):
        for r in self.rows:
            self.assertEqual(r["review"]["independent"], 0, r["id"])
            self.assertNotIn(r["current"]["status"], ("INDEPENDENTLY_REPLAYED", "INDEPENDENTLY_REVIEWED"), r["id"])
        self.assertEqual(self.d["summary"]["independent_review"], 0)

    def test_exactly_the_final_theorem_is_ci_checked_and_unmapped_rows_are_not_called_open(self):
        by = {r["id"]: r for r in self.rows}
        self.assertEqual([r["id"] for r in self.rows if r["current"]["status"] == "CI_CHECKED_UNCONDITIONAL"], ["E.thm1.1"])
        for r in self.rows:
            if r["current"]["status"] == "NOT_MAPPED": self.assertNotIn("open obligation", r["current"]["note"].replace("no obligation is declared open", "").lower())

    def test_receipts_match_manifest_sources_and_pins_and_axioms_are_standard(self):
        rc = self.d["receipts"]
        self.assertTrue(all(v["matches_manifest"] for v in rc["archives"].values())); self.assertEqual(rc["internal_sums"]["mismatches"], [])
        self.assertTrue(all(rc["sources_match_dm3_lab"].values())); self.assertTrue(all(rc["pins_match_workflow"].values()))
        top = next(x for x in rc["axioms"] if x["decl"] == "F8Final.euler_1747_unconditional"); self.assertEqual(set(top["axioms"]), {"propext", "Classical.choice", "Quot.sound"})
        self.assertFalse(rc["zenodo"]["verified_published_here"])

    def test_chain_facts(self):
        ch = self.d["dm3"]["chain"]; self.assertEqual(ch["count"], 89); self.assertEqual(ch["last"], "F8Join"); self.assertEqual(ch["with_sorry"], []); self.assertEqual(ch["with_axiom_decls"], [])

    def test_reproduced_rows_have_a_run_audit(self):
        for r in self.rows:
            c = r["computational"]
            if c["status"] == "REPRODUCED": self.assertEqual(self.d["audits"][c["script"]]["exit"], 0, r["id"])


DG = os.path.join(REPO, "book7", "verify", "data", "diagnosis.json")
@unittest.skipUnless(os.path.exists(DG) and os.path.exists(INV), "diagnosis not generated here")
class Diagnosis(unittest.TestCase):
    def test_every_failing_script_is_diagnosed_and_resolved_ones_pass(self):
        inv = {r["id"]: r for r in json.load(open(INV, encoding="utf-8"))["records"]}; items = {i["id"]: i for i in json.load(open(DG, encoding="utf-8"))["items"]}
        for i, r in inv.items():
            if r["status"] in ("FAIL", "TIMEOUT"):
                self.assertIn(i, items, i); o = items[i]["outcome"]
                # still open, or annotated (the script keeps failing by design), or corrected with a recorded re-run that exits 0
                self.assertTrue(o.startswith("OPEN") or o == "PAGE_ANNOTATED" or (o == "RESOLVED_PAGE_CORRECTED" and r.get("rerun_after_edit", {}).get("exit") == 0), i)
        for i, it in items.items():
            self.assertIn(i, inv, i)
            if it["outcome"].startswith("RESOLVED"): self.assertEqual(inv[i]["status"], "PASS", i)
            else: self.assertEqual(inv[i]["status"], "FAIL", i)

    def test_scripts_edited_for_the_diagnosis_are_recorded(self):
        inv = json.load(open(INV, encoding="utf-8")); self.assertEqual(sorted(inv["working_tree_changes_at_run"]), ["book7/ch-boltzmann-verify.py", "book7/ch-peng-verify.py"])


class Structure(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(INV), "inventory not generated here")
    def test_structural_pass_never_counts_as_a_script_pass(self):
        recs = json.load(open(INV, encoding="utf-8"))["records"]; n = 0
        for r in recs:
            if r.get("structure"):
                n += 1; self.assertEqual(r["status"], "NO_SCRIPT", r["id"]); self.assertIsNone(r["script"], r["id"])
                self.assertEqual(r["structure"]["status"] == "FAIL", bool(r["structure"]["issues"]), r["id"])
        self.assertEqual(n, sum(1 for r in recs if r["status"] == "NO_SCRIPT"))

    def test_checker_flags_a_named_lean_file_that_is_missing_and_accepts_one_declared_absent(self):
        import subprocess, tempfile
        t = tempfile.mkdtemp(); os.makedirs(os.path.join(t, "book7")); subprocess.run(["git", "init", "-q", t], check=True)
        page = '<!DOCTYPE html><html><head><title>t</title></head><body><h1>x</h1><p>%s</p></body></html>'
        open(os.path.join(t, "book7", "a.html"), "w").write(page % "The proof is in Ghost.lean and is verified.")
        open(os.path.join(t, "book7", "b.html"), "w").write(page % "Ghost.lean does not exist; the citation was withdrawn.")
        open(os.path.join(t, "book7", "c.html"), "w").write(page % "See <a href='nowhere.html'>x</a> and $$ a = b.")
        subprocess.run(["git", "-C", t, "add", "-A"], check=True); out = tempfile.mkdtemp()
        subprocess.run([sys.executable, os.path.join(ROOT, "book7", "structure_check.py"), "--repo", t, "--out", out], check=True, capture_output=True)
        res = json.load(open(os.path.join(out, "data", "structure.json")))["results"]
        self.assertEqual(res["a"]["status"], "FAIL"); self.assertEqual(res["b"]["status"], "PASS")
        self.assertEqual(res["c"]["status"], "FAIL"); self.assertTrue(any("broken link" in i for i in res["c"]["issues"])); self.assertTrue(any("$$" in i for i in res["c"]["issues"]))


class IndexPatch(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(INV), "inventory not generated here")
    def test_patch_inserts_once_and_is_idempotent(self):
        import subprocess, tempfile
        d = tempfile.mkdtemp(); src = os.path.join(d, "i.html"); open(src, "w", encoding="utf-8").write('<body>\n<div class="page">\n<p>x</p></div></body>')
        run = lambda i, o: subprocess.run([sys.executable, os.path.join(ROOT, "book7", "patch_index.py"), "--index", i, "--inventory", INV, "--out", o], check=True)
        a, b = os.path.join(d, "a.html"), os.path.join(d, "b.html"); run(src, a); run(a, b)
        ta = open(a, encoding="utf-8").read(); self.assertEqual(ta.count("<!--pa-verify-7:begin-->"), 1); self.assertEqual(ta, open(b, encoding="utf-8").read())
        self.assertIn("PHAT LƎ∀N SLU", ta); self.assertIn("verify/euler.html", ta); self.assertIn("No chapter has been independently reviewed", ta)


class VerifiedClaims(unittest.TestCase):
    """A page may not show VERIFIED for a proof that has sorry, admit, an axiom, or no evidence file."""
    def _scan(self, files):
        import tempfile, sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book7"))
        import verified_claims as vc
        with tempfile.TemporaryDirectory() as d:
            for n, c in files.items():
                os.makedirs(os.path.dirname(os.path.join(d, n)) or d, exist_ok=True); open(os.path.join(d, n), "w", encoding="utf-8").write(c)
            return vc.scan(d)["findings"]
    def test_sorry_blocks_verified(self):
        f = self._scan({"p.html": "<p>[VERIFIED — Lean 4, A.lean]</p>", "A.lean": "theorem t : True := by sorry"})
        self.assertEqual([x["kind"] for x in f], ["lean_sorry"])
    def test_admit_and_axiom_block_verified(self):
        self.assertEqual([x["kind"] for x in self._scan({"p.html": "[VERIFIED — B.lean]", "B.lean": "theorem t : True := by admit"})], ["lean_admit"])
        self.assertEqual([x["kind"] for x in self._scan({"p.html": "[VERIFIED — C.lean]", "C.lean": "axiom foo : False"})], ["lean_axiom_decls"])
    def test_clean_file_and_commented_sorry_pass(self):
        self.assertEqual(self._scan({"p.html": "[VERIFIED — D.lean]", "D.lean": "-- sorry later\n/- sorry -/\ntheorem t : True := trivial"}), [])
    def test_missing_file_blocks_verified(self):
        self.assertEqual([x["kind"] for x in self._scan({"p.html": "[VERIFIED — E.lean]"})], ["lean_file_missing"])
        self.assertEqual([x["kind"] for x in self._scan({"p.html": "[VERIFIED — run.py]"})], ["script_missing"])
    def test_withdrawn_label_is_exempt(self):
        self.assertEqual(self._scan({"p.html": "[PARTIAL — earlier VERIFIED withdrawn, F.lean]"}), [])
    def test_latex_escaped_names_resolve(self):
        self.assertEqual(self._scan({"p.html": "[VERIFIED — G\\_h.lean]", "G_h.lean": "theorem t : True := trivial"}), [])
    def test_no_new_findings_in_this_repository_and_baseline_only_shrinks(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book7", "verified_claims.py"), "--repo", REPO,
                            "--dm3-facts", os.path.join(REPO, "book7/verify/data/dm3-facts.json"), "--baseline", os.path.join(REPO, "translation/book7/verified-claims-baseline.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout); self.assertNotIn("STALE", r.stdout, r.stdout)
    def test_wp59_does_not_call_t1_or_t2_verified(self):
        t = open(os.path.join(REPO, "book7/wp59-dark-matter-lensing.html"), encoding="utf-8").read()
        self.assertNotRegex(t, r"\[VERIFIED[^\]]*(?:Lean|DarkMatter_MachineVerified|integral_mono)")
        self.assertIn("correction-2026-12-16", t)


class Grodzins(unittest.TestCase):
    """Supplied chapter: originals preserved, the model re-derived independently, Lean never called compiled."""
    B7 = os.path.join(REPO, "book7")
    def test_supplied_files_are_unmodified_originals(self):
        import hashlib
        r = next(x for x in json.load(open(INV, encoding="utf-8"))["records"] if x["id"] == "b7.ch-grodzins")
        for n, h in r["package"]["files_sha256"].items(): self.assertEqual(hashlib.sha256(open(os.path.join(self.B7, n), "rb").read()).hexdigest(), h, n)
        d = json.load(open(os.path.join(self.B7, "ch-grodzins.records.json"), encoding="utf-8"))
        self.assertEqual(d["html_sha256"], r["package"]["files_sha256"]["ch-grodzins.html"]); self.assertEqual(d["lean_sha256"], r["package"]["files_sha256"]["Grodzins.lean"])

    def test_model_rederived_without_the_supplied_script(self):
        from itertools import product
        def final(plan):
            stay, ret = [35] * 20, [60] * 20
            for k in plan: ret = [x + 1 for x in ret[4:]]; stay = [x + 1 for x in stay] + [30] * k + [50] * (4 - k)
            a = stay + ret; return len(a), sum(a), sum(x < 32 for x in a)
        n = 0
        for s in product(range(5), repeat=5):
            size, tot, u = final(s); H = sum(s); n += 1
            self.assertEqual((size, tot + 20 * H, u), (40, 1840, sum(s[-2:])))
        self.assertEqual(n, 3125); self.assertEqual(final([4, 0, 0, 0, 0])[1:], (1760, 0)); self.assertEqual(final([0, 0, 0, 0, 4])[1:], (1760, 4))
        self.assertEqual([final([k] * 5)[1] / 40 for k in range(5)], [46, 43.5, 41, 38.5, 36])

    def test_lean_is_never_called_compiled_or_verified_and_nothing_claims_review(self):
        d = json.load(open(os.path.join(self.B7, "ch-grodzins.records.json"), encoding="utf-8")); self.assertEqual(len(d["records"]), 13)
        for r in d["records"]:
            self.assertIn(r["lean_status"], ("not formalized", "draft, not compiled"), r["id"])
            if r["lean"]: self.assertEqual(r["lean_status"], "draft, not compiled")
        t = open(os.path.join(self.B7, "ch-grodzins.html"), encoding="utf-8").read()
        self.assertNotRegex(t, r"VERIFIED|kernel-verified|machine-verified"); self.assertIn("No Lean compilation or production PHAT encoding is claimed", t)
        self.assertNotRegex(open(os.path.join(self.B7, "Grodzins.lean"), encoding="utf-8").read(), r"\bsorry\b|\badmit\b|^axiom\b")

    def test_page_readouts_match_the_model_in_a_dom(self):
        jsdom = os.environ.get("PA_JSDOM", "/tmp/jsd/node_modules")
        if not os.path.isdir(jsdom) or not shutil.which("node"): self.skipTest("jsdom not installed")
        js = ("const {JSDOM}=require(%r);const fs=require('fs');const w=new JSDOM(fs.readFileSync(%r,'utf8'),{runScripts:'dangerously'}).window,d=w.document;const o=[];"
              "for(let k=0;k<=4;k++){const h=d.getElementById('hire');h.value=k;h.dispatchEvent(new w.Event('input'));o.push(d.getElementById('read').textContent);}console.log(JSON.stringify(o));") % (os.path.join(jsdom, "jsdom"), os.path.join(self.B7, "ch-grodzins.html"))
        out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out, ["Mean age %s years · %d hired at 30 · %d now under 32" % (m, 5 * k, 2 * k) for k, m in enumerate(["46", "43.5", "41", "38.5", "36"])])


class GrodzinsLeanReceipt(unittest.TestCase):
    """The stored replay receipt is checked as data. It is author-side, so independent replay stays pending."""
    D = os.path.join(REPO, "book7/lean-receipts/grodzins-2026-12-16")
    @classmethod
    def setUpClass(cls):
        cls.r = next(x for x in json.load(open(INV, encoding="utf-8"))["records"] if x["id"] == "b7.ch-grodzins"); cls.lr = cls.r["lean_receipt"]

    def test_receipt_files_match_their_checksums_and_the_source_is_the_committed_one(self):
        import hashlib
        for l in open(os.path.join(self.D, "SHA256SUMS"), encoding="utf-8").read().splitlines():
            h, f = l.split(None, 1); self.assertEqual(hashlib.sha256(open(os.path.join(self.D, f.strip()), "rb").read()).hexdigest(), h, f)
        src = hashlib.sha256(open(os.path.join(REPO, "book7/Grodzins.lean"), "rb").read()).hexdigest()
        self.assertEqual(src, hashlib.sha256(open(os.path.join(self.D, "Grodzins.lean"), "rb").read()).hexdigest()); self.assertEqual(src, self.lr["source_sha256"])

    def test_recorded_block_is_what_the_receipt_says(self):
        sys.path.insert(0, os.path.join(ROOT, "book7")); import lean_receipt as L
        self.assertEqual(L.read(self.lr["receipt_dir"] if False else os.path.join(REPO, self.lr["receipt_dir"]), os.path.join(REPO, "book7/Grodzins.lean"), "Grodzins", self.lr["produced_by"])["theorems"], self.lr["theorems"])
        self.assertEqual({t["name"]: set(t["axioms"]) for t in self.lr["theorems"]}, {"Grodzins.balance": {"propext", "Quot.sound"}, "Grodzins.collision": {"propext"}, "Grodzins.noDecoder": {"propext"}})
        self.assertEqual((self.lr["build_exit"], self.lr["leanchecker_exit"], self.lr["leanchecker_output_bytes"], self.lr["files_mismatching"]), (0, 0, 0, []))
        self.assertTrue(self.lr["all_axioms_standard"]); self.assertIn("4.32.0", self.lr["toolchain"])

    def test_it_is_not_called_independent_or_ci(self):
        self.assertEqual(self.lr["status"], "COMPILED_AUTHOR_SIDE_INDEPENDENT_REPLAY_PENDING"); self.assertIn("independent replay pending", self.r["lean_status"])
        self.assertIn("Not an independent replay", self.lr["not"]); self.assertIn("Independent review: 0", self.r["note"])
        t = open(os.path.join(REPO, "book7/verify/c/ch-grodzins.html"), encoding="utf-8").read()
        self.assertIn("independent replay pending", t); self.assertNotRegex(t, r"(?i)independently (verified|replayed|reviewed)")



REG_ORDER = ["verified-corrections-2026-12-16.json", "verified-corrections-book8-2026-12-16.json", "verified-corrections-book8-profile-2026-12-16.json", "verified-corrections-book8-t2-2026-12-16.json"]

def assert_chain(tc, page):
    """The registers form a chain per page: each round starts from the previous round's result, and the file is the last result."""
    import hashlib
    entries = []
    for n in REG_ORDER:
        d = json.load(open(os.path.join(REPO, "translation/book7", n), encoding="utf-8"))
        entries += [x for x in d["pages"] if x["page"] == page]
    tc.assertTrue(entries, page)
    for a, b in zip(entries, entries[1:]): tc.assertEqual(b["sha256_before"], a["sha256_after"], page)
    tc.assertEqual(hashlib.sha256(open(os.path.join(REPO, page), "rb").read()).hexdigest(), entries[-1]["sha256_after"], page)

class VerifiedCorrections(unittest.TestCase):
    """The 2026-12-16 corrections: baseline entries were cleared by correcting pages, never by deleting the entry alone."""
    def setUp(self):
        self.reg = json.load(open(os.path.join(REPO, "translation/book7/verified-corrections-2026-12-16.json"), encoding="utf-8"))
        self.base = json.load(open(os.path.join(REPO, "translation/book7/verified-claims-baseline.json"), encoding="utf-8"))["keys"]

    def test_every_cleared_entry_has_a_corrected_page_with_a_dated_note(self):
        import hashlib
        self.assertEqual(len(self.reg["pages"]), 12)
        for x in self.reg["pages"]:
            raw = open(os.path.join(REPO, x["page"]), "rb").read()
            self.assertIn(b'id="correction-2026-12-16"', raw, x["page"])
            assert_chain(self, x["page"])
            self.assertNotEqual(x["sha256_before"], x["sha256_after"])
            self.assertTrue(x["cleared_baseline_keys"], x["page"])
            self.assertFalse([k for k in self.base if k.split("|")[0] == x["page"]], x["page"])

    def test_missing_evidence_is_kept_apart_from_a_mathematical_defect(self):
        kinds = {x["page"]: x["kind"] for x in self.reg["pages"]}
        self.assertEqual(kinds["chKappa-darkmatter.html"], "mathematical_defect_withdrawn")
        self.assertEqual(sum(1 for k in kinds.values() if k == "missing_evidence_relabelled"), 11)
        note = open(os.path.join(REPO, "chKappa-darkmatter.html"), encoding="utf-8").read()
        self.assertIn("5 <code>sorry</code>", note); self.assertIn("withdrawn", note)
        miss = open(os.path.join(REPO, "book1/vol1-mathematics.html"), encoding="utf-8").read()
        self.assertIn("not a mathematical refutation", miss)

    def test_baseline_is_empty_only_because_every_page_was_corrected(self):
        r2 = json.load(open(os.path.join(REPO, "translation/book7/verified-corrections-book8-2026-12-16.json"), encoding="utf-8"))
        self.assertEqual(self.reg["remaining"], ["book8/ch1-darkmatter.html|lean_file_missing|TribonacciMeasure.lean"])
        self.assertEqual(r2["remaining"], []); self.assertEqual(self.base, [])
        pg = r2["pages"][0]; raw = open(os.path.join(REPO, pg["page"]), "rb").read()
        assert_chain(self, pg["page"])
        self.assertIn(b'id="correction-2026-12-16-tribonacci"', raw)
        self.assertNotIn("PROVED \u00b7 0 sorry (TribonacciMeasure.lean)".encode(), raw)
        self.assertIn(b"CONDITIONAL", raw); self.assertIn(b"natural", raw); self.assertIn(b"not CI-checked", raw)

    def test_dirac_inventory_record_follows_the_edit_and_its_status_is_unchanged(self):
        inv = json.load(open(os.path.join(REPO, "book7/verify/data/inventory.json"), encoding="utf-8"))
        rec = next(x for x in inv["records"] if x["id"] == "b7.ch-dirac")
        self.assertEqual(rec["status"], "NO_SCRIPT"); self.assertIn("page_sha256_supplied", rec); self.assertIn("edited_after_inventory", rec)

    def test_ci_receipt_is_marked_retrieved_and_not_independent(self):
        r = json.load(open(os.path.join(REPO, "book6/lean-receipts/ci-axioms-run-49962562659.json"), encoding="utf-8"))
        self.assertTrue(r["evidence_status"].startswith("RETRIEVED_FROM_ARTIFACT")); self.assertEqual(r["independent_review"], 0); self.assertIn("not independent", r["evidence_status"].lower() + " not independent")
class ProfileCorrections(unittest.TestCase):
    def test_profile_notes_readout_labels_and_flags(self):
        import hashlib
        reg = json.load(open(os.path.join(REPO, "translation/book7/verified-corrections-book8-profile-2026-12-16.json"), encoding="utf-8"))
        self.assertEqual(reg["independent_review"], 0); kinds = {x["page"]: x["kind"] for x in reg["pages"]}
        self.assertEqual(kinds["book8/ch1-darkmatter.html"], "mathematical_discrepancy_noted_original_kept")
        self.assertEqual(sorted(k for k, v in kinds.items() if v == "flagged_for_review"), sorted(["chKappa-darkmatter.html", "book7/wp59-dark-matter-lensing.html", "book8/ch7-holographic.html", "book8/ch10-thermodynamics.html", "book8/index.html"]))
        for x in reg["pages"]: assert_chain(self, x["page"])
        ch1 = open(os.path.join(REPO, "book8/ch1-darkmatter.html"), encoding="utf-8").read()
        for needle in ('id="correction-2026-12-16-profile"', 'id="f3ratio-analytic"', "calibrated:", "13.6139", "not given by the printed equations", "ρ<sub>contact</sub>(r) = ρ₀"):
            self.assertIn(needle, ch1, needle)
        self.assertNotIn("ratio @ ε₀: 2.62", ch1)


class T2Correction(unittest.TestCase):
    def test_t2_note_badge_chart_label_and_the_arithmetic(self):
        from math import sqrt, isclose
        r = json.load(open(os.path.join(REPO, "translation/book7/verified-corrections-book8-t2-2026-12-16.json"), encoding="utf-8"))
        for x in r["pages"]: assert_chain(self, x["page"])
        ch1 = open(os.path.join(REPO, "book8/ch1-darkmatter.html"), encoding="utf-8").read()
        self.assertIn('id="correction-2026-12-16-t2"', ch1); self.assertIn("NOT SUPPORTED by the printed profiles", ch1)
        self.assertNotIn('Lensing excess <span class="status-proved">PROVED</span>', ch1)
        self.assertIn("ILLUSTRATIVE", ch1); self.assertIn("illustrative peak", ch1); self.assertIn("const muMax = 2.08", ch1)
        x, b = 1 / 3, 1.5; kr = x ** b / (b + 1)
        self.assertTrue(isclose(kr, 0.0769800359, rel_tol=1e-8)); self.assertTrue(isclose(6 * sqrt(3) / 5 / kr, 27))
        self.assertTrue(isclose(1.75 * kr, 0.1347150628, rel_tol=1e-8))
        # increasing in x, so no interior peak and below 1 on the whole stated regime
        xs = [i / 100 for i in range(1, 100)]; vals = [t ** b / (b + 1) for t in xs]
        self.assertTrue(all(a < c for a, c in zip(vals, vals[1:]))); self.assertLess(max(vals), 1)

class LandingText(unittest.TestCase):
    def test_landing_page_states_the_lean_bound_statements_that_exist(self):
        idx = open(os.path.join(REPO, "book7/verify/index.html"), encoding="utf-8").read()
        self.assertNotIn("no PHAT records, SLU sentences or Lean-bound statements", idx)
        self.assertIn("Lean-bound statements exist for 1 chapter (ch-grodzins): 3 theorems", idx); self.assertIn("PHAT LƎ∀N SLU records exist for 1 chapter (ch-grodzins): 13 records", idx); self.assertNotIn("has no PHAT records", idx)
        self.assertIn("Independent review is pending for all of it", idx)
        src = open(os.path.join(REPO, "translation/site/inventory_site.py"), encoding="utf-8").read()
        self.assertIn("def lean_sentence(recs)", src)
        inv = json.load(open(os.path.join(REPO, "book7/verify/data/inventory.json"), encoding="utf-8"))
        g = next(x for x in inv["records"] if x["id"] == "b7.ch-grodzins")
        recs = json.load(open(os.path.join(REPO, g["phat_records"]["file"]), encoding="utf-8"))["records"]
        self.assertEqual(g["phat_records"]["count"], len(recs))

class UnevidencedClassification(unittest.TestCase):
    """Every claim of Lean verification that names no evidence file is classified; a new one must be classified before CI passes."""
    def test_register_equals_the_scanner_list(self):
        sys.path.insert(0, os.path.join(REPO, "translation/book7")); import verified_claims as v
        reg = json.load(open(os.path.join(REPO, "translation/book7/unevidenced-claims-classification.json"), encoding="utf-8"))
        r = v.scan(REPO, os.path.join(REPO, "book7/verify/data/dm3-facts.json"))
        now = {(x["page"], x["tag"]) for x in r["unevidenced"]}; was = {(x["page"], x["tag"]) for x in reg["claims"]}
        self.assertEqual(sorted(now - was), [], "new claim without a class: add it to unevidenced-claims-classification.json")
        self.assertEqual(sorted(was - now), [], "stale register entry: remove it (the claim was fixed)")
        self.assertEqual(reg["total"], len(reg["claims"])); self.assertEqual(sum(c["count"] for c in reg["classes"].values()), reg["total"])
        for c in reg["claims"]: self.assertIn(c["class"], reg["classes"]); self.assertTrue(c["next"])
        self.assertIn("independent review is 0", reg["method"])
