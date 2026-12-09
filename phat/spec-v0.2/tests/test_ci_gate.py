"""Regression tests for the fail-closed Lean gate (PHAT-001, PHAT-002 and the negative-control reason checks)."""
import json, os, shutil, subprocess, sys, tempfile, unittest, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / 'scripts'))
import run_lean_checks as gate
from phat import ckfu, emit, metrics
FAKE = str(R / 'tests' / 'fake_lean.py'); os.chmod(FAKE, 0o755)
PRE = pathlib.Path(R, 'lean', 'Prelude.lean').read_text(encoding='utf8')
CORP = [str(R / 'examples' / 'arith.ckfu'), str(R / 'examples' / 'corpus_b.ckfu')]

class G(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.out = os.path.join(self.d, 'out'); self.res = os.path.join(self.d, 'res'); os.makedirs(self.out)
        c = ckfu.load(CORP); self.c = c
        pathlib.Path(self.out, 'positive.lean').write_text(emit.emit_positive(c, PRE), encoding='utf8')
        self.man = [{'file': 'positive.lean', 'expect': 'pass'}]
        for n, s, e in emit.negatives(PRE):
            pathlib.Path(self.out, n + '.lean').write_text(s, encoding='utf8'); self.man.append({'file': n + '.lean', 'expect': e})
        self.inv = os.path.join(self.d, 'inv.json'); json.dump(emit.inventory(c, PRE), open(self.inv, 'w'))
        self.write_man()
    def tearDown(self): shutil.rmtree(self.d)
    def write_man(self): json.dump(self.man, open(os.path.join(self.out, 'manifest.json'), 'w'))
    def go(self, modes=None, lean=FAKE):
        os.environ['FAKE_MODES'] = json.dumps(modes or {})
        return gate.run(self.out, self.inv, self.res, lean)
    def fails(self, text, **kw):
        ok, rep = self.go(**kw); self.assertFalse(ok, rep['reasons']); self.assertTrue(any(text in r for r in rep['reasons']), rep['reasons']); return rep

    def test_happy_path(self):
        ok, rep = self.go(); self.assertTrue(ok, rep['reasons']); self.assertEqual(len(rep['files']), 6)
        self.assertEqual(len(rep['files'][0]['axiom_reports']) if rep['files'][0]['file'] == 'positive.lean' else 29, 29)
        self.assertIn('4.32.0', rep['lean_version']); self.assertTrue(os.path.exists(os.path.join(self.res, 'logs', 'positive.lean.log')))
    def test_PHAT001_empty_manifest(self): self.man = []; self.write_man(); self.fails('manifest is empty')
    def test_PHAT001_missing_positive_in_manifest(self): self.man = self.man[1:]; self.write_man(); self.fails('missing')
    def test_PHAT001_extra_file_in_manifest(self): self.man.append({'file': 'extra.lean', 'expect': 'pass'}); self.write_man(); self.fails('extra')
    def test_PHAT001_flipped_expectation(self): self.man[0]['expect'] = 'fail'; self.write_man(); self.fails('manifest expectation')
    def test_PHAT001_positive_file_missing_on_disk(self): os.remove(os.path.join(self.out, 'positive.lean')); self.fails('file missing')
    def test_PHAT001_manifest_absent(self): os.remove(os.path.join(self.out, 'manifest.json')); self.fails('manifest unreadable')
    def test_PHAT001_empty_inventory(self): json.dump({'allowed_axioms': [], 'files': {}}, open(self.inv, 'w')); self.fails('inventory is empty')
    def test_PHAT001_lean_missing_fails_closed(self): self.fails('lean unavailable', lean='/nonexistent/lean')
    def test_PHAT002_missing_axiom_report(self): self.fails('no axiom report for phat_pi_ge_three', modes={'positive.lean': 'drop_report:phat_pi_ge_three'})
    def test_PHAT002_sorryAx(self): self.fails('disallowed axioms', modes={'positive.lean': 'axioms:sorryAx'})
    def test_PHAT002_native_decide_axiom(self): self.fails('Lean.ofReduceBool', modes={'positive.lean': 'axioms:propext, Lean.ofReduceBool'})
    def test_PHAT002_unknown_axiom(self): self.fails('disallowed axioms', modes={'positive.lean': 'axioms:myAxiom'})
    def test_PHAT002_duplicate_report(self): self.fails('duplicate axiom report', modes={'positive.lean': 'dup_report'})
    def test_positive_sorry_warning(self): self.fails('sorry', modes={'positive.lean': 'pos_sorry'})
    def test_positive_error(self): self.fails('rc 1', modes={'positive.lean': 'pos_error'})
    def test_negative_must_fail(self): self.fails('Lean accepted', modes={'neg_altered_statement.lean': 'neg_passes'})
    def test_negative_unrelated_error_before_marker(self): self.fails('unrelated failure', modes={'neg_wrong_decoding.lean': 'neg_early_error'})
    def test_negative_wrong_reason(self): self.fails('intended reason', modes={'neg_incompatible_declaration.lean': 'neg_wrong_reason'})
    def test_misleading_slu_file_must_pass(self): self.fails('rc 1', modes={'pos_misleading_slu_not_detected_by_lean.lean': 'pos_error'})
    # --- Phase D audit findings (PHAT-D-002, -003, -004): each test below fails against the gate as audited at c9438ca ---
    def test_D002_wrong_lean_version_rejected(self):
        os.environ['FAKE_LEAN_VERSION'] = '4.31.0'
        try: self.fails('pinned')
        finally: os.environ.pop('FAKE_LEAN_VERSION', None)
    def test_D003_intended_text_only_in_a_warning_is_not_enough(self): self.fails('intended reason', modes={'neg_altered_statement_iff.lean': 'neg_reason_in_warning'})
    def test_D004_undeclared_theorem_in_positive_file(self):
        p = os.path.join(self.out, 'positive.lean'); open(p, 'a', encoding='utf8').write('\ntheorem sneaky : True := trivial\n'); self.fails('theorems in file differ')
    def test_D004_axiom_declaration_in_positive_file(self):
        p = os.path.join(self.out, 'positive.lean'); open(p, 'a', encoding='utf8').write('\naxiom bad : False\n'); self.fails('forbidden construct')
    def test_inventory_matches_generator(self):
        committed = json.load(open(R / 'ci' / 'lean-inventory.json', encoding='utf8')); self.assertEqual(committed, emit.inventory(self.c, PRE))
    def test_cli_exit_codes(self):
        env = dict(os.environ, PHAT_LEAN=FAKE, FAKE_MODES='{}')
        ok = subprocess.run([sys.executable, str(R / 'scripts' / 'run_lean_checks.py'), self.out, '--inventory', self.inv, '--results', self.res], env=env, capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.man = []; self.write_man()
        bad = subprocess.run([sys.executable, str(R / 'scripts' / 'run_lean_checks.py'), self.out, '--inventory', self.inv, '--results', self.res], env=env, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)

if __name__ == '__main__': unittest.main()
