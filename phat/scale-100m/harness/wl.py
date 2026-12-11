"""Deterministic, stateless workload model for the scale series.

Every object is a pure function of (workload, seed, oid). This makes shards independently generable and lets the test
oracle regenerate any object without holding the corpus. The *stores* never call this module to answer a query: they hold
the records as data (a store that recomputed objects from the seed would be a program, not a representation).

Node kinds:   0 def     introduces symbol k:   def d{k} (x : Nat) : Nat := [d{p} x +] x + a_k      (p = parent def in the same block)
              1 lemma   d{k} a = v             proof  by decide
              2 theorem d{k1} a1 = v1 ∧ d{k2} a2 = v2   proof ⟨n{c1}, n{c2}⟩
Edge classes (bitmask): 1 logical (statement mentions it)  2 proof (proof uses it)  4 representational (needs its notation)
Symbol cardinality is a workload parameter, independent of object cardinality (see SCHED).
"""
import hashlib, math, struct

BLOCK = 16
def h(*xs):
    return int.from_bytes(hashlib.blake2b(struct.pack('<%dq' % len(xs), *xs), digest_size=8).digest(), 'little')

# symbol-introduction schedules: oid -> symbol index or -1 ; nsym(oid) = symbols existing strictly before oid
def sched(name):
    if name == 'reuse':      # 256 symbols whatever N is
        return (lambda o: o if o < 256 else -1), (lambda o: min(o, 256))
    if name == 'new10':      # one new symbol per ten objects: symbols ~ N/10
        return (lambda o: o // 10 if o % 10 == 0 else -1), (lambda o: (o + 9) // 10)
    if name == 'new1':       # every third object defines a symbol: symbols ~ N/3
        return (lambda o: o // 3 if o % 3 == 0 else -1), (lambda o: (o + 2) // 3)
    if name == 'sqrt':       # symbols ~ sqrt(N)
        def d(o):
            if o == 0: return 0
            r = math.isqrt(o); return r if r * r == o else -1
        def n(o):
            return 1 + (math.isqrt(o - 1) if o >= 2 else 0) if o >= 1 else 0
        return d, n
    raise ValueError(name)
SCHEDS = ('reuse', 'sqrt', 'new10', 'new1')

class W:
    def __init__(self, name, seed=1, tower=False):
        self.name, self.seed, self.tower = name, seed, tower
        self.defsym, self.nsym = sched(name)
        self._defoid = {}
    # ---- symbols
    def sym_parent(self, k):
        r = k % BLOCK
        return None if r == 0 else k - 1 - (h(self.seed, 11, k) % r)
    def sym_a(self, k): return 1 + h(self.seed, 12, k) % 97
    def sym_cum(self, k):
        t = 0
        while k is not None: t += self.sym_a(k); k = self.sym_parent(k)
        return t
    def sym_slu(self, k): return f"quantity {k}"
    def sym_def_oid(self, k):
        """oid of the def that introduces symbol k (inverse of defsym)."""
        if self.name == 'reuse': return k
        if self.name == 'new10': return 10 * k
        if self.name == 'new1': return 3 * k
        return 0 if k == 0 else k * k
    # ---- objects
    def kind(self, o):
        if self.defsym(o) >= 0: return 0
        if self.tower and o >= 64 and 1 <= o % 64 <= 12: return 3
        return 1 if h(self.seed, 1, o) % 10 < 7 or o < 3 else 2
    def lemma_core(self, o):
        n = self.nsym(o); u = (h(self.seed, 2, o) % 1000003) / 1000003.0
        k = min(n - 1, int(n * u * u))               # skewed toward early symbols: heavy reuse
        a = h(self.seed, 3, o) % 1000
        return k, a, a + self.sym_cum(k)
    def pick_lemma(self, o, salt):
        # heavy-tailed reach into the past (programmes reuse old results): distance ~ Pareto
        u = (h(self.seed, salt, o) % 1000003 + 1) / 1000004.0
        d = int(1.0 / u ** 0.8)                        # >=1, heavy tail
        c = o - d
        while c >= 0 and self.kind(c) != 1: c -= 1
        return c if c >= 0 else None
    def record(self, o):
        """(kind, k, a, v, c1, c2) with -1 for absent."""
        kd = self.kind(o)
        if kd == 0: k = self.defsym(o); return (0, k, self.sym_a(k), self.sym_cum(k), -1, -1)
        if kd == 1: k, a, v = self.lemma_core(o); return (1, k, a, v, -1, -1)
        if kd == 3: return self.tower_record(o)
        c1 = self.pick_lemma(o, 4); c2 = self.pick_lemma(o, 5)
        if c1 is None or c2 is None or c1 == c2: k, a, v = self.lemma_core(o); return (1, k, a, v, -1, -1)
        return (2, -1, -1, -1, c1, c2)
    def pick_uniform_lemma(self, o, salt):
        c = h(self.seed, salt, o) % o
        while c >= 0 and self.kind(c) != 1: c -= 1
        return c if c >= 0 else None
    def tower_record(self, o):
        """programme node at level L=o%64 (1..12): three proof dependencies at level L-1 drawn uniformly from the WHOLE past
        (level 0 = any earlier lemma). Closure size is therefore ~ 3^L and independent of N; targets are spread over all history."""
        L = o % 64; cs = []
        for i in range(3):
            if L == 1: c = self.pick_uniform_lemma(o, 20 + i)
            else:
                m = o // 64
                c = 64 * (1 + h(self.seed, 30 + i, o) % max(1, m - 1)) + (L - 1) if m >= 2 else None
                if c is None or c >= o or self.kind(c) != 3: c = self.pick_uniform_lemma(o, 20 + i)
            if c is not None and c not in cs: cs.append(c)
        while len(cs) < 3: cs.append(-1)
        return (3, L, cs[2], -1, cs[0], cs[1])
    def edges(self, o, rec=None):
        """declared edges (dst, class) of object o."""
        kd, k, a, v, c1, c2 = rec or self.record(o)
        if kd == 0:
            p = self.sym_parent(k)
            return [] if p is None else [(self.sym_def_oid(p), 7)]
        if kd == 1: return [(self.sym_def_oid(k), 7)]
        if kd == 3: return [(c, 2) for c in (c1, c2, a) if c >= 0]
        out = []
        for c in (c1, c2):
            out.append((c, 3))
            kk = self.record(c)[1]; out.append((self.sym_def_oid(kk), 5))
        m = {}
        for d, c in out: m[d] = m.get(d, 0) | c
        return list(m.items())

# ------------------------------------------------------------------ renderings (lazy; derived from a record only)
def lean_def(w, k):
    p = w.sym_parent(k); a = w.sym_a(k)
    return f"def d{k} (x : Nat) : Nat := " + (f"d{p} x + {a}" if p is not None else f"x + {a}")
def lean_stmt(rec, get):
    kd, k, a, v, c1, c2 = rec
    if kd == 3: return "True"
    if kd == 1: return f"d{k} {a} = {v}"
    r1, r2 = get(c1), get(c2)
    return f"{lean_stmt(r1, get)} ∧ {lean_stmt(r2, get)}"
def lean_obj(o, rec, get):
    kd, k, a, v, c1, c2 = rec
    if kd == 0: return None
    if kd == 3: return f"theorem n{o} : True := by " + "".join(f"have _ := n{c}; " for c in (c1, c2, a) if c >= 0) + "trivial"
    if kd == 1: return f"theorem n{o} : d{k} {a} = {v} := by decide"
    return f"theorem n{o} : {lean_stmt(rec, get)} := ⟨n{c1}, n{c2}⟩"
def math_stmt(rec, get):
    kd, k, a, v, c1, c2 = rec
    if kd == 3: return "True"
    if kd == 1: return f"d{k}({a}) = {v}"
    return f"{math_stmt(get(c1), get)} and {math_stmt(get(c2), get)}"
def slu_stmt(rec, get):
    kd, k, a, v, c1, c2 = rec
    if kd == 3: return "the claim holds"
    if kd == 1: return f"quantity {k} of {a} equals {v}"
    return f"{slu_stmt(get(c1), get)} and {slu_stmt(get(c2), get)}"
def chash(rec, bits=63):
    return h(*rec) & ((1 << bits) - 1)       # content hash of the canonical record: NOT identity
