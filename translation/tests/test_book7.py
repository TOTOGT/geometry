"""Book VII inventory: statuses follow the recorded exit codes, chapters without a script are never shown as passing, and the
generated site passes the same link/anchor/manifest checker and carries the same record identity as Book VI."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import _tmpclean  # noqa
import json, os, re, shutil, sys, tempfile, unittest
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
