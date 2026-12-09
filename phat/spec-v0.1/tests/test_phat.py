import glob, os, random, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from phat import ckfu, expr, slu, emit, metrics, pysem
from phat.ast import *
from phat.errors import PhatError
R = metrics.ROOT; A = os.path.join(R, 'examples', 'arith.ckfu'); Bf = os.path.join(R, 'examples', 'corpus_b.ckfu')

def rand_term(rng, d, names):
    if d == 0 or rng.random() < .3: return Num(rng.randint(0, 99)) if rng.random() < .5 else Name(rng.choice(names))
    k = rng.random()
    if k < .35: return Bin('+', rand_term(rng, d-1, names), rand_term(rng, d-1, names))
    if k < .7: return Bin('*', rand_term(rng, d-1, names), rand_term(rng, d-1, names))
    return App(Name('f'), rand_term(rng, d-1, names))

class T(unittest.TestCase):
    def test_grammar_roundtrip_random(self):
        rng = random.Random(1)
        for style in ('math', 'lean'):
            for _ in range(500):
                a = Rel(rng.choice(sorted(RELS)), rand_term(rng, 3, ['x', 'y']), rand_term(rng, 3, ['x', 'y']))
                if rng.random() < .3: a = Forall('x', 'Nat', a)
                self.assertEqual(expr.parse(expr.render(a, style), style), a)

    def test_three_dimension_roundtrip(self):
        c = ckfu.load([A]); reg = c.reg
        for o in c.objects.values():
            ref = reg.to_lean(o.canon)
            self.assertEqual(reg.to_lean(reg.resolve(expr.parse(o.texts['math'], 'math'), o.ctxs)), ref, o.id)
            self.assertEqual(reg.to_lean(slu.parse(o.texts['slu'], reg, o.ctxs)), ref, o.id)
            self.assertEqual(reg.lean_raw(expr.parse(o.texts['lean'], 'lean')), ref, o.id)
            self.assertEqual(slu.render(slu.parse(o.texts['slu'], reg, o.ctxs), reg), o.texts['slu'])

    def test_lean_only_and_terse_objects_derive_other_dimensions(self):
        c = ckfu.load([A])
        self.assertEqual(c.objects['dbl_two'].texts['math'], 'dbl(2) = 4')
        self.assertEqual(c.objects['dbl_two'].texts['slu'], 'the double of 2 is equal to 4')
        self.assertIn('the double of the double of n', c.objects['dbl_dbl'].texts['slu'])

    def test_recursive_expansion(self):
        self.assertEqual(ckfu.expand_template("{iter dbl {0} n}", ['3']), 'dbl(dbl(dbl(n)))')
        c = ckfu.load([A]); self.assertEqual(c.objects['dbl_iter_3'].texts['math'], '∀ n : ℕ, dbl(dbl(dbl(dbl(n)))) = 16 · n')

    def test_context_dependent_symbol(self):
        c = ckfu.load([A]); reg = c.reg
        self.assertEqual(c.objects['pi_ge_three'].canon, Rel('>=', Sym('geometry.π'), Num(3)))
        self.assertEqual(c.objects['pi_count_10'].canon, Rel('=', App(Sym('counting.π'), Num(10)), Num(4)))
        self.assertNotEqual(reg.symbols['geometry.π'].lean, reg.symbols['counting.π'].lean)

    def test_encode_expand_roundtrip(self):
        c = ckfu.load([A])
        c2 = ckfu.Corpus().load_text(ckfu.expand(c)); self.assertEqual(list(c.objects), list(c2.objects))
        self.assertEqual([c.sig(o) for o in c.objects.values()], [c2.sig(o) for o in c2.objects.values()])
        c3 = ckfu.Corpus().load_text(ckfu.encode(c))          # ids of folded families are regenerated; compare statements
        self.assertEqual(metrics.canon_set(c), metrics.canon_set(c3))
        self.assertEqual(ckfu.expand(c), ckfu.expand(c2))      # deterministic

    def test_decoder_deterministic(self):
        self.assertEqual(ckfu.expand(ckfu.load([A])), ckfu.expand(ckfu.load([A])))

    def test_negative_controls(self):
        res = metrics.negative_results(); self.assertEqual(len(res), 11)
        for r in res: self.assertTrue(r['ok'], r)

    def test_tampered_encoding_is_detected(self):
        c = ckfu.load([A]); enc = ckfu.encode(c)
        bad = ckfu.Corpus().load_text(enc.replace('(3, 9)', '(3, 10)'))     # altered row: statement changes
        self.assertNotEqual(metrics.canon_set(c), metrics.canon_set(bad))
        pys = [pysem.check(bad.reg, o.canon) for o in bad.objects.values()]
        self.assertIn(False, pys)                                         # independent semantics flags sq(3)=10
        with self.assertRaises(PhatError): ckfu.Corpus().load_text(enc.replace('π(', 'ψ('))

    def test_tampered_decoder_symbol_map_is_detected(self):
        c = ckfu.load([A]); o = c.objects['dbl_def']
        c.reg.symbols['arith.dbl'] = type(c.reg.symbols['arith.dbl'])('dbl', 'arith', 'fun1', 'PhatDemo.sq', 'double')   # corrupt decoder table
        self.assertNotEqual(c.reg.to_lean(o.canon), expr.parse(o.authored['lean'], 'lean') and c.reg.lean_raw(expr.parse(o.authored['lean'], 'lean')))

    def test_composability(self):
        a = ckfu.load([A]); ab = ckfu.load([A, Bf]); self.assertEqual(len(ab.objects), len(a.objects) + 5)
        self.assertEqual(ckfu.load([Bf]).reg.symbols['arith.dbl'], a.reg.symbols['arith.dbl'])   # same identity

    def test_relation_levels(self):
        c = ckfu.load([A]); lv = {r.id: r.level for r in c.relations.values()}
        self.assertEqual(lv, {'r_syn': 'syntactic', 'r_def': 'definitional', 'r_prov': 'proved_equivalence', 'r_anal': 'analogy'})
        txt = emit.emit_positive(c, 'PRELUDE')
        self.assertIn('phat_rel_r_def', txt); self.assertIn('phat_rel_r_prov', txt)
        self.assertNotIn('phat_rel_r_anal', txt); self.assertNotIn('phat_rel_r_syn', txt)   # analogy/syntactic emit no obligation

    def test_python_semantics_sanity(self):
        c = ckfu.load([A, Bf])
        bad = [o.id for o in c.objects.values() if not pysem.check(c.reg, o.canon)]
        self.assertEqual(bad, [])

    def test_no_sorry_in_emitted_lean(self):
        c = ckfu.load([A, Bf]); t = emit.emit_positive(c, __import__('pathlib').Path(R, 'lean', 'Prelude.lean').read_text(encoding='utf8'))
        self.assertNotIn('sorry', t); self.assertEqual(t.count('#print axioms'), len(c.objects) + 2)

if __name__ == '__main__': unittest.main()
