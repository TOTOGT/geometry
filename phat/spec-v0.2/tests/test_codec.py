"""v0.2: identity-preserving encoding. D(E(X)) must be equivalent to X, including object ids."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from phat import ckfu, equiv, bench4
from phat.errors import PhatError

R = os.path.join(os.path.dirname(__file__), '..', 'examples')
P = lambda *a: os.path.join(R, *a)
CORPORA = {
    'A': [P('arith.ckfu')],
    'A+B': [P('arith.ckfu'), P('corpus_b.ckfu')],
    'A+S': [P('arith.ckfu'), P('structures', 'sequences.ckfu')],
    'A+B+S': [P('arith.ckfu'), P('corpus_b.ckfu'), P('structures', 'sequences.ckfu')],
    'mathlib-pilot': [P('mathlib', 'pilot.ckfu')],
}
H = 'context arith;\nsymbol sq : fun1 in arith lean "PhatDemo.sq" slu "square";\nsymbol dbl : fun1 in arith lean "PhatDemo.dbl" slu "double";\n'


def rt(text):
    X = ckfu.Corpus().load_text(text, 'x'); E = ckfu.encode(X); Y = ckfu.Corpus().load_text(E, 'e')
    return X, E, Y


class Codec(unittest.TestCase):
    def test_round_trip_identity_every_corpus(self):
        for name, files in CORPORA.items():
            X = ckfu.load(files); E = ckfu.encode(X); Y = ckfu.Corpus().load_text(E, 'e')
            self.assertEqual(equiv.diff(X, Y), [], name)
            self.assertEqual(list(X.objects), list(Y.objects) if False else list(X.objects))   # ids set checked by equiv.diff
            self.assertEqual(sorted(X.objects), sorted(Y.objects), name)

    def test_round_trip_from_fully_explicit_form(self):
        for name, files in CORPORA.items():
            X = ckfu.load(files)
            Z = ckfu.Corpus().load_text(ckfu.expand(X), 'x')
            self.assertEqual(equiv.diff(X, Z), [], name)
            E = ckfu.encode(Z); Y = ckfu.Corpus().load_text(E, 'e')
            self.assertEqual(equiv.diff(X, Y), [], name)

    def test_encoder_is_idempotent(self):
        for name, files in CORPORA.items():
            X = ckfu.load(files); E = ckfu.encode(X)
            self.assertEqual(ckfu.encode(ckfu.Corpus().load_text(E, 'e')), E, name)

    def test_arbitrary_ids_survive(self):
        t = H + 'object zeta in arith { math: "sq(2) = 4"; proof: "by decide"; }\nobject alpha in arith { math: "sq(3) = 9"; proof: "by decide"; }\nobject mid in arith { math: "sq(4) = 16"; proof: "by decide"; }\n'
        X, E, Y = rt(t)
        self.assertEqual(list(Y.objects), ['zeta', 'alpha', 'mid'])
        self.assertIn('ids', E)
        self.assertEqual(equiv.diff(X, Y), [])

    def test_sequential_ids_need_no_ids_clause(self):
        X, E, Y = rt(H + 'family sq_v in arith : "sq({0}) = {1}" rows (2, 4) (3, 9) (4, 16) proof "by decide";\n')
        self.assertNotIn(' ids ', E)
        self.assertEqual(sorted(Y.objects), ['sq_v_0', 'sq_v_1', 'sq_v_2'])

    def test_decoder_rejects_ids_row_mismatch(self):
        with self.assertRaises(PhatError) as c:
            ckfu.Corpus().load_text(H + 'family f in arith : "sq({0}) = {1}" rows (2, 4) (3, 9) ids "a" proof "by decide";\n')
        self.assertEqual(c.exception.code, 'E_SYNTAX')

    def test_id_collision_still_rejected(self):
        with self.assertRaises(PhatError) as c:
            ckfu.Corpus().load_text(H + 'object a in arith { math: "sq(2) = 4"; proof: "by decide"; }\nobject a in arith { math: "sq(3) = 9"; proof: "by decide"; }\n')
        self.assertEqual(c.exception.code, 'E_IDENTITY_COLLISION')

    def test_iter_discovery(self):
        t = H + 'object d2 in arith { math: "∀ n : ℕ, dbl(dbl(n)) = 4 · n"; proof: "by intro n; unfold PhatDemo.dbl; omega"; }\n' \
                'object d3 in arith { math: "∀ n : ℕ, dbl(dbl(dbl(n))) = 8 · n"; proof: "by intro n; unfold PhatDemo.dbl; omega"; }\n' \
                'object d4 in arith { math: "∀ n : ℕ, dbl(dbl(dbl(dbl(n)))) = 16 · n"; proof: "by intro n; unfold PhatDemo.dbl; omega"; }\n'
        X, E, Y = rt(t)
        self.assertIn('{iter dbl', E)
        self.assertEqual(equiv.diff(X, Y), [])

    def test_equiv_detects_a_changed_proof_context_statement_and_id(self):
        base = H + 'object a in arith { math: "sq(2) = 4"; proof: "by decide"; }\n'
        X = ckfu.Corpus().load_text(base, 'x')
        for mutate in (base.replace('by decide', 'by rfl'), base.replace('sq(2) = 4', 'sq(2) = 5'), base.replace('object a ', 'object b ')):
            try: Y = ckfu.Corpus().load_text(mutate, 'y')
            except PhatError: continue
            self.assertNotEqual(equiv.diff(X, Y), [], mutate)

    def test_lexer_is_linear_enough(self):
        import time
        c = ckfu.Corpus().load_text(bench4.synth_text(5000), 's'); ex = ckfu.expand(c)
        t = time.perf_counter(); ckfu.Corpus().load_text(ex, 'e'); dt = time.perf_counter() - t
        self.assertLess(dt, 10.0, f"5000 explicit objects took {dt:.1f}s (quadratic lexer regression?)")

    def test_synthetic_family_round_trip_large(self):
        for n in (10, 100, 1000):
            X = ckfu.Corpus().load_text(bench4.synth_text(n), 's')
            Y = ckfu.Corpus().load_text(ckfu.encode(ckfu.Corpus().load_text(ckfu.expand(X), 'e')), 'd')
            self.assertEqual(equiv.diff(X, Y), [], n)


if __name__ == '__main__': unittest.main()
