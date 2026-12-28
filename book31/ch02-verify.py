#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Pablo Nogueira Grossi / G6 LLC
"""
ch02-verify.py -- Book XXXI, Chapter II: mathematical semantics; which measures of sense similarity are metrics.

Written and run before the chapter's sentences (R24). Evidence class: AUTHOR-RUN. Standard library only, exact
Fractions and integers, no floats, seeded. Everything is abstract: integers and symbols, no dictionary or corpus text.
Models only; not legal advice; nothing here is Lean-checked. Finite checks are evidence, not proofs.

  [1] validity intervals: pairwise disjoint <=> at most one sense at each time; coverage gives at least one
  [2] jurisdiction trees: a chain with a unique most specific node; one definition at that node; DAGs can fail
  [3] similarity as distance: Jaccard (with a stated empty-set convention) versus Dice and overlap
  [4] sense graphs: positive edge lengths, symmetrized shortest-path distance, directed distance
  [5] pages: tags balance, links resolve, hashed private-name screen, no Lean claim, no float
--control plants faults; the planted run must exit 1.
"""
import hashlib, itertools, random, re, sys
from fractions import Fraction as F
from html.parser import HTMLParser
from pathlib import Path
H = Path(__file__).resolve().parent
CONTROL = "--control" in sys.argv
SEED = 20261227
fails = []
def ok(c, msg):
    print(("  ok   " if c else "  FAIL ") + msg)
    if not c: fails.append(msg)
PRIVATE_HASHES = set(['1b522736a9294392b1a6fb9bb012914eac0cfadf54cc57bfd06f91dcae8c5de1', 'a6541c8ce931876c9b2f6198f954e6624f5f7a165919fe55bc3d62df80f8d3e9', 'dd64642e2be56e71d55ef11c666ec426b80f44b641d27cbabc31d251e00a270f', 'de71292b22fa263f39fcc8a5816f7cd641ffc00604a8ba0463e9335452f09300', 'deb90661707704cfaba5ffeb115009fcc1015b0fa32f1042bb620690830c64b3'])
def private_hits(txt):
    t = txt.lower(); words = re.findall(r"[a-z0-9]+", t); toks = re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", t)
    cands = set(toks) | {x.replace("-", "").replace("_", "") for x in toks} | {a + " " + b for a, b in zip(words, words[1:])}
    return sorted(c for c in cands if hashlib.sha256(c.encode()).hexdigest() in PRIVATE_HASHES)

# ---------- [1] validity intervals ----------
def disjoint_pairs(fam, closed=False):
    for (a, b), (c, d) in itertools.combinations(fam, 2):
        if closed:
            if not (b < c or d < a): return False
        elif not (b <= c or d <= a): return False
    return True
def sorted_neighbours(fam):
    s = sorted(fam)
    return all(s[i][1] <= s[i + 1][0] for i in range(len(s) - 1))
DOM = range(0, 6)
ALLT = range(-1, 8)
def count_at(fam, t): return sum(a <= t < b for a, b in fam)
def clip(fam, lo=0, hi=6): return [(max(a, lo), min(b, hi)) for a, b in fam if max(a, lo) < min(b, hi)]
def b1():
    print("[1] validity intervals, half-open; disjointness gives at most one sense, coverage of the domain gives at least one")
    ivs = [(a, b) for a in range(-1, 7) for b in range(a + 1, 8)]          # ends from -1 to 7: intervals may reach outside the domain 0 to 5
    n = agree = disj = exact = cover_only = out_overlap = domain_agree = 0
    for k in range(1, 5):
        for fam in itertools.combinations(ivs, k):
            n += 1; p = disjoint_pairs(fam); q = sorted_neighbours(fam); r = max(count_at(fam, t) for t in ALLT) <= 1
            if CONTROL: q = q or (len(fam) == 3)                          # planted: a wrong neighbour test
            agree += (p == q == r); disj += p
            vc = [count_at(fam, t) for t in DOM]; one = (vc == [1] * 6)
            cov = min(vc) >= 1
            claim = disjoint_pairs(clip(fam)) and cov                      # disjoint inside the domain, and covering it
            domain_agree += (one == claim)
            exact += one; cover_only += (cov and not one); out_overlap += (one and not p)
    ok(n > 60000 and agree == n, f"{n} families of 1 to 4 intervals with ends from -1 to 7: pairwise disjoint == sorted-neighbour test == at most one valid at every integer time, in all")
    ok(0 < disj < n, f"non-vacuous: {disj} disjoint families and {n - disj} overlapping ones")
    ok(domain_agree == n, f"domain 0 to 5: exactly one valid sense at every time <=> disjoint after clipping to the domain and covering it, in all {n} families")
    ok(out_overlap > 0, f"overlap outside the domain does not break uniqueness inside it: {out_overlap} families overlap somewhere yet have exactly one valid sense at every time of the domain (CJ-18)")
    ok(exact > 0 and cover_only > 0, f"existence needs coverage as well: {exact} families have exactly one valid sense at every time of the domain; {cover_only} cover the domain but have two valid at some time")
    ok(disjoint_pairs([(0, 2), (2, 4)]) and not disjoint_pairs([(0, 2), (2, 4)], closed=True), "convention matters: [0,2) and [2,4) are disjoint, [0,2] and [2,4] share the time 2")

# ---------- [2] jurisdiction trees ----------
def rand_tree(r, n): return [None] + [r.randrange(0, i) for i in range(1, n)]
def ancestors_or_self(par, j):
    out = []
    while j is not None: out.append(j); j = par[j]
    return out
def depth(par, j): return len(ancestors_or_self(par, j)) - 1
def b2():
    print("[2] jurisdiction trees and DAGs; a tree guarantees a unique most specific node, and a unique sense also needs one sense label there")
    r = random.Random(SEED); cases = chain_ok = unique_ok = res_unique = res_conflict = 0
    for _ in range(5000):
        n = r.randint(2, 12); par = rand_tree(r, n); j = r.randrange(n)
        anc = ancestors_or_self(par, j)
        defs = {a: [f"s{a}_{k}" for k in range(r.choice([1, 1, 1, 2]))] for a in anc if r.random() < 0.5}   # senses defined at some ancestors; some nodes carry two
        if not defs: continue
        cases += 1
        ds = [depth(par, a) for a in defs]
        chain_ok += (len(set(ds)) == len(ds)); unique_ok += (sum(d == max(ds) for d in ds) == 1)
        if CONTROL and cases == 1: unique_ok -= 1                          # planted
        top = max(defs, key=lambda a: depth(par, a)); sensecount = len(defs[top])
        res_unique += (sensecount == 1); res_conflict += (sensecount > 1)
    ok(cases > 3000 and chain_ok == cases and unique_ok == cases, f"{cases} random (tree, node, definitions at ancestors): distinct depths and a unique most specific node in all")
    ok(res_unique > 0 and res_conflict > 0, f"a unique sense also needs one definition at that node: {res_unique} cases resolve to one sense, {res_conflict} meet two conflicting definitions at the most specific node")
    parents = {0: [], 1: [0], 2: [0], 3: [1, 2]}
    def anc_set(v):
        out = {v}
        for p in parents[v]: out |= anc_set(p)
        return out
    app = {1, 2}
    maximal = [a for a in app if a in anc_set(3) and not any(b != a and a in anc_set(b) for b in app)]
    ok(sorted(maximal) == [1, 2], "DAG counterexample: node 3 with parents 1 and 2, both applicable and neither above the other: two maximal, no unique most specific")
    amb = tot = 0
    for ps in itertools.product(*[[c for k in range(1, i + 1) for c in itertools.combinations(range(i), k)] for i in range(1, 5)]):
        par = {i + 1: list(ps[i]) for i in range(4)}; par[0] = []
        memo = {}
        def an(v):
            if v not in memo:
                out = {v}
                for p in par[v]: out |= an(p)
                memo[v] = out
            return memo[v]
        A = sorted(an(4))
        for mask in range(1, 2 ** len(A)):
            app = [a for i, a in enumerate(A) if mask >> i & 1]
            mx = [a for a in app if not any(b != a and a in an(b) for b in app)]
            tot += 1; amb += (len(mx) > 1)
    ok(amb > 0 and tot - amb > 0 and tot > 1000, f"{tot} (DAG, applicable set) cases on 5 nodes: {amb} have more than one most specific node and {tot - amb} still have exactly one, so a tree is sufficient for uniqueness and not necessary (CJ-20)")

# ---------- [3] similarity measures as distances ----------
def jacc(A, B, empty=F(0)):
    u = len(A | B)
    if CONTROL: u = max(u - 1, 1)                                           # planted: wrong denominator
    return empty if u == 0 else 1 - F(len(A & B), u)
def dice(A, B):
    s = len(A) + len(B)
    return F(0) if s == 0 else 1 - F(2 * len(A & B), s)
def overlap(A, B, one_empty=F(0)):
    if not A and not B: return F(0)
    m = min(len(A), len(B))
    if m == 0: return one_empty                                             # exactly one set empty: an explicit convention
    return 1 - F(len(A & B), m)
def check_metric(d, sets):
    ident = sym = tri = 0; worst = None
    for A in sets:
        for B in sets:
            if (d(A, B) == 0) != (A == B): ident += 1
            if d(A, B) != d(B, A): sym += 1
    for A, B, C in itertools.product(sets, repeat=3):
        if d(A, C) > d(A, B) + d(B, C):
            tri += 1
            if worst is None: worst = (sorted(A), sorted(B), sorted(C))
    return ident, sym, tri, worst
def subsets(n): return [frozenset(c) for k in range(0, n + 1) for c in itertools.combinations(range(n), k)]
def b3():
    print("[3] similarity measures as distances, with an explicit convention for two empty sets")
    s5 = subsets(5)
    ij, sj, tj, _ = check_metric(jacc, s5)
    ok(ij == 0 and sj == 0 and tj == 0, f"Jaccard distance with d(empty, empty) = 0: identity, symmetry and the triangle inequality hold on all {len(s5) ** 3} triples of subsets of a 5-element universe (finite evidence, not a proof for every universe)")
    s4m = subsets(4); perms = list(itertools.permutations(range(4)))
    def h(S, order): return next((x for x in order if x in S), "sentinel")
    minwise = all(F(sum(h(X, o) != h(Y, o) for o in perms), len(perms)) == jacc(X, Y) for X in s4m for Y in s4m)
    ok(minwise, f"minwise identity: Pr[h(X) != h(Y)] equals the Jaccard distance exactly, for all {len(s4m) ** 2} ordered pairs of subsets of a 4-element universe over all {len(perms)} orders (corroborates the proof of M3c; not the proof)")
    ie, _, _, _ = check_metric(lambda A, B: jacc(A, B, empty=F(1)), s5)
    ok(ie > 0, "the other convention d(empty, empty) = 1 breaks identity of indiscernibles, so the convention must be stated")
    s4 = subsets(4)
    idd, sd, td, wd = check_metric(dice, s4)
    ok(idd == 0 and sd == 0 and td > 0, f"Dice distance: identity and symmetry hold, the triangle inequality fails in {td} triples of a 4-element universe, for example {wd}")
    A, B, C = frozenset({1}), frozenset({2}), frozenset({1, 2})
    ok(dice(A, B) == 1 and dice(A, C) == F(1, 3) and dice(C, B) == F(1, 3) and dice(A, B) > dice(A, C) + dice(C, B), "Dice counterexample by hand: d({1},{2}) = 1 > 1/3 + 1/3")
    io, so, to, _ = check_metric(overlap, s4)
    ok(io > 0 and so == 0, f"overlap distance, convention d(empty, A) = 0 for A nonempty: identity fails in {io} ordered pairs (distance 0 between different sets), symmetry holds, the triangle fails in {to} triples")
    i1, s1, t1, w1 = check_metric(lambda X, Y: overlap(X, Y, one_empty=F(1)), s4)
    ok(i1 > 0 and io - i1 == 2 * (len(s4) - 1) and s1 == 0 and t1 > 0, f"overlap distance, convention d(empty, A) = 1 for A nonempty: identity still fails in {i1} ordered pairs (the {io - i1} pairs with an empty set are repaired, the pairs of nested nonempty sets are not), symmetry holds, the triangle fails in {t1} triples, for example {w1}: the failure does not depend on the convention (CJ-19)")
    ok(overlap(A, C) == 0 and A != C, "overlap counterexample under both conventions: d({1},{1,2}) = 0 although the sets differ, and d({1},{2}) = 1 > 0 + 0 via {1,2}")
# ---------- [4] sense graphs ----------
def dijkstra(adj, s):
    dist = {s: 0}; todo = {s}; done = set()
    while todo:
        u = min(todo, key=lambda x: dist[x]); todo.discard(u); done.add(u)
        for v, w in adj[u]:
            if v not in done and (v not in dist or dist[u] + w < dist[v]): dist[v] = dist[u] + w; todo.add(v)
    return dist
def b4():
    print("[4] sense graphs: positive edge lengths, shortest-path distance")
    r = random.Random(SEED + 1); graphs = pairs = bad_id = bad_sym = bad_tri = asym = 0
    for _ in range(2000):
        n = r.randint(2, 7); E = {(a, b): r.randint(1, 5) for a in range(n) for b in range(n) if a != b and r.random() < 0.25}
        und = {i: [] for i in range(n)}; dr = {i: [] for i in range(n)}
        for (a, b), w in E.items(): und[a].append((b, w)); und[b].append((a, w)); dr[a].append((b, w))
        D = {i: dijkstra(und, i) for i in range(n)}; graphs += 1
        for a in range(n):
            for b in range(n):
                if b in D[a]:
                    pairs += 1; bad_id += ((D[a][b] == 0) != (a == b)); bad_sym += (D[a][b] != D[b][a])
                    for c in range(n):
                        if c in D[a] and c in D[b]: bad_tri += (D[a][c] > D[a][b] + D[b][c])
        if CONTROL and graphs == 1: bad_tri += 1                           # planted
        Dr = {i: dijkstra(dr, i) for i in range(n)}
        asym += any((b in Dr[a]) != (a in Dr[b]) or (b in Dr[a] and Dr[a][b] != Dr[b][a]) for a in range(n) for b in range(n))
    ok(bad_id == 0 and bad_sym == 0 and bad_tri == 0, f"{graphs} random weighted graphs, {pairs} connected ordered pairs: symmetrized shortest-path distance obeys identity, symmetry and the triangle inequality (distances within one connected component)")
    ok(asym > 0, f"directed distance is not symmetric in {asym} of {graphs} graphs: a one-way edge a to b gives d(a,b) finite and no path back")
    zero = {0: [(1, 0)], 1: [(0, 0)]}; Dz = dijkstra(zero, 0)
    ok(Dz[1] == 0 and 0 != 1, "a zero-length edge breaks identity of indiscernibles: two different senses at distance 0, so edge lengths must be positive")

# ---------- [5] pages ----------
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
def b5():
    print("[5] pages")
    ch = H / "ch02-mathematical-semantics.html"
    if not ch.exists(): ok(False, "ch02-mathematical-semantics.html missing"); return
    s = ch.read_text(encoding="utf8"); txt = re.sub(r"<[^>]+>", " ", s)
    p = P(); p.feed(s); ok(not p.st and not p.bad, "chapter tags balance")
    for u in re.findall(r'href="([^"]+)"', s):
        if u.startswith(("http", "#", "mailto")): continue
        ok((ch.parent / u.split("#")[0]).resolve().exists(), f"link {u} resolves")
    ok(not private_hits(txt) and not private_hits(s), "chapter names no private project (hashed screen over text and markup; a screen, not a release control)")
    quotes = re.findall(r"[\u201c\"]([^\u201d\"<>]{3,}?)[\u201d\"]", txt)
    ok(all(len(q.split()) <= 15 for q in quotes), "no quoted run over 15 words")
    bad = [m for m in re.finditer(r"Lean[- ](checked|verified|compiled)", txt, re.I) if not re.search(r"\b(nothing|not|no|never|none|neither)\b", txt[max(0, m.start() - 60):m.start()], re.I)]
    ok(not bad, "no unnegated Lean-checked claim")
    ok("not legal advice" in txt.lower() and "no dictionary" in txt.lower(), "the chapter says it is not legal advice and uses no dictionary or corpus text")
    src = Path(__file__).read_text(encoding="utf8")
    ok(not re.search("fl" + "oat\\(|random\\.(uniform|gauss)|math\\.sqrt", src), "this script uses no floating-point call")
def main():
    for b in (b1, b2, b3, b4, b5): b()
    print("\nall blocks hold." if not fails else f"\n{len(fails)} block(s) failed.")
    sys.exit(1 if fails else 0)
main()
