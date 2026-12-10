"""Differential test: v0.2 scan registry vs indexed registry on randomly generated declaration streams with injected faults."""
import random
from phat.registry import Registry, Symbol
from phat.errors import PhatError
class Indexed(Registry):
    def __init__(self): super().__init__(); self._slu = {}
    def add_symbol(self, s, line=None):
        if s.ctx not in self.contexts: raise PhatError('E_UNRESOLVED', f"context {s.ctx!r} not declared", line)
        old = self.symbols.get(s.cid)
        if old is not None:
            if old == s: return
            raise PhatError('E_IDENTITY_COLLISION', f"{s.cid} redeclared with different definition (lean {old.lean!r} vs {s.lean!r}, kind {old.kind}/{s.kind}, slu {old.slu!r}/{s.slu!r})", line)
        o = self._slu.get((s.ctx, s.kind, s.slu))
        if o is not None: raise PhatError('E_IDENTITY_COLLISION', f"SLU phrase {s.slu!r} used by {o.cid} and {s.cid} in one context", line)
        self.symbols[s.cid] = s; self._slu[(s.ctx, s.kind, s.slu)] = s
def outcome(reg, s):
    try: reg.add_symbol(s); return ('ok', None)
    except PhatError as e: return (e.code if hasattr(e, 'code') else type(e).__name__, str(e))
def run(n_streams=40, length=400, seed=5):
    rng = random.Random(seed); cases = dis = 0; kinds = {}
    for _ in range(n_streams):
        a, b = Registry(), Indexed()
        for r in (a, b): r.add_context('c', ()); r.add_context('e', ())
        pool = []
        for _ in range(length):
            ch = rng.random()
            if pool and ch < 0.15: s = rng.choice(pool)                                                    # identical redeclaration
            elif pool and ch < 0.3:
                p = rng.choice(pool); s = Symbol(p.name, p.ctx, p.kind, p.lean + 'x', p.slu)               # same cid, different definition
            elif pool and ch < 0.45:
                p = rng.choice(pool); s = Symbol(f"z{rng.randint(0, 10**6)}", p.ctx, p.kind, 'L.z', p.slu)  # same SLU phrase, same ctx/kind
            elif pool and ch < 0.5:
                p = rng.choice(pool); s = Symbol(f"y{rng.randint(0, 10**6)}", 'e' if p.ctx == 'c' else 'c', p.kind, 'L.y', p.slu)   # same phrase, other ctx: allowed
            elif ch < 0.53: s = Symbol(f"q{rng.randint(0, 99)}", 'nope', 'fun1', 'L.q', f"p{rng.randint(0, 10**6)}")   # undeclared context
            else: s = Symbol(f"s{rng.randint(0, 10**9)}", rng.choice('ce'), rng.choice(['fun1', 'const']), 'L.s', f"phrase {rng.randint(0, 10**9)}")
            ra, rb = outcome(a, s), outcome(b, s); cases += 1; kinds[ra[0]] = kinds.get(ra[0], 0) + 1
            if ra != rb: dis += 1
            elif ra[0] == 'ok': pool.append(s)
    return {'cases': cases, 'disagreements': dis, 'outcome_mix': kinds}
