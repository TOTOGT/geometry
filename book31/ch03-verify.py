#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Pablo Nogueira Grossi / G6 LLC
"""
ch03-verify.py -- Book XXXI, Chapter III: rights, duties, powers and immunities as finite models (Hohfeld's scheme).

Written and run before the chapter's sentences (R24). Evidence class: AUTHOR-RUN. Standard library only, exact
integers and Fractions, no floats, no randomness (every check is exhaustive on a stated finite size). Everything is
abstract: parties, acts and symbols, no statute, case or corpus text. Models only; not legal advice; nothing is
Lean-checked. Finite checks are evidence, not proofs; where a law holds by definition the script says DEFINITIONAL.

  [1] the eight positions: opposite and correlative maps; the Klein four-group structure; table fidelity
  [2] a first-order model: duty facts between parties; right, no-right, privilege defined from them
  [3] a second-order model: acts that change states; power, liability, immunity, disability
  [4] pages: tags balance, links resolve, hashed private-name screen, no Lean claim, no float
--control plants faults; the planted run must exit 1.
"""
import hashlib, itertools, re, sys
from html.parser import HTMLParser
from pathlib import Path
H = Path(__file__).resolve().parent
CONTROL = "--control" in sys.argv
fails = []
def ok(c, msg):
    print(("  ok   " if c else "  FAIL ") + msg)
    if not c: fails.append(msg)
PRIVATE_HASHES = set(['1b522736a9294392b1a6fb9bb012914eac0cfadf54cc57bfd06f91dcae8c5de1', 'a6541c8ce931876c9b2f6198f954e6624f5f7a165919fe55bc3d62df80f8d3e9', 'dd64642e2be56e71d55ef11c666ec426b80f44b641d27cbabc31d251e00a270f', 'de71292b22fa263f39fcc8a5816f7cd641ffc00604a8ba0463e9335452f09300', 'deb90661707704cfaba5ffeb115009fcc1015b0fa32f1042bb620690830c64b3'])
def private_hits(txt):
    t = txt.lower(); words = re.findall(r"[a-z0-9]+", t); toks = re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", t)
    cands = set(toks) | {x.replace("-", "").replace("_", "") for x in toks} | {a + " " + b for a, b in zip(words, words[1:])}
    return sorted(c for c in cands if hashlib.sha256(c.encode()).hexdigest() in PRIVATE_HASHES)


# ---------- [1] the eight positions ----------
POS = ["R", "D", "P", "N", "W", "L", "I", "B"]   # right, duty, privilege, no-right, power, liability, immunity, disability
# The source table, entered as literal pairs (opposites; correlatives). See the chapter's reading record.
TABLE_OPP = {frozenset(p) for p in [("R", "N"), ("P", "D"), ("W", "B"), ("I", "L")]}
TABLE_COR = {frozenset(p) for p in [("R", "D"), ("P", "N"), ("W", "L"), ("I", "B")]}
def to_map(pairs):
    m = {}
    for p in pairs:
        a, b = sorted(p); m[a] = b; m[b] = a
    return m
def compose(f, g): return {x: f[g[x]] for x in POS}
def b1():
    print("[1] the eight positions: opposites, correlatives, and the group they generate")
    O, C = to_map(TABLE_OPP), to_map(TABLE_COR)
    if CONTROL: C["P"], C["N"] = "P", "P"; C["R"], C["D"] = "R", "D"               # planted: a wrong correlative map
    ok(len(O) == 8 and len(C) == 8, "both maps are total on the eight positions")
    ok(all(O[O[x]] == x and C[C[x]] == x for x in POS), "opposite and correlative are involutions")
    ok(all(O[x] != x and C[x] != x for x in POS), "neither map has a fixed point")
    OC, CO = compose(O, C), compose(C, O)
    ok(OC == CO, "opposite and correlative commute")
    ident = {x: x for x in POS}
    G = {tuple(sorted(m.items())) for m in (ident, O, C, OC)}
    ok(len(G) == 4, "the maps id, O, C, OC are four distinct permutations")
    closed = all(tuple(sorted(compose(dict(a), dict(b)).items())) in G for a in G for b in G)
    ok(closed and all(compose(dict(a), dict(a)) == ident for a in G), "they are closed under composition and every element squares to the identity: a Klein four-group")
    free = all(all(dict(g)[x] != x for x in POS) for g in G if dict(g) != ident)
    ok(free, "every non-identity element moves every position: the group acts freely, so each orbit has exactly 4 positions")
    orbits = {frozenset(dict(g)[x] for g in G) for x in POS}
    ok(orbits == {frozenset("RDPN"), frozenset("WLIB")}, f"the orbits are exactly the first-order positions R, D, P, N and the second-order positions W, L, I, B: {sorted(''.join(sorted(o)) for o in orbits)}")
    ok(OC["R"] == "P" and OC["D"] == "N" and OC["W"] == "I" and OC["L"] == "B", "the composite maps right to privilege and duty to no-right (and power to immunity, liability to disability); the source table gives this diagonal no name")
    ok({frozenset((x, O[x])) for x in POS} == TABLE_OPP and {frozenset((x, C[x])) for x in POS} == TABLE_COR, "the maps equal the table entered in this script, with the two tables not swapped (this compares the code to its own literal input; the input was checked against a transcription of the 1913 article by reading, not by this script)")
    Gdeg = {tuple(sorted(m.items())) for m in (ident, O, compose(O, O), O)}
    ok(len(Gdeg) == 2 and all(O[x] != x and C[x] != x and OC[x] != x for x in POS), "two commuting fixed-point-free involutions are not enough for a group of order four (O = C generates only 2 permutations); the table has O, C and OC all fixed-point-free and distinct, which gives four permutations and a free action (CJ-21, CJ-25)")
    Z = {x: x for x in POS}; Cp = {POS[i]: POS[i ^ 1] for i in range(8)}
    Gz = {tuple(sorted(m.items())) for m in (Z, Cp, compose(Z, Cp), compose(Cp, Z))}
    ok(Z != Cp and all(compose(Z, Cp)[x] != x for x in POS) and compose(Z, Cp) == compose(Cp, Z) and len(Gz) == 2, "counterexample for the weaker specification: O = identity and C a fixed-point-free involution give O != C, OC fixed-point-free, commuting, yet a group of order 2; O must be fixed-point-free too (CJ-25)")
    ok(not (TABLE_OPP & TABLE_COR), "no pair is both an opposite pair and a correlative pair")

# ---------- [2] first-order model ----------
def neg(l): return (l[0], -l[1])
def make(n, m):
    parties = list(range(n)); lits = [(a, s) for a in range(m) for s in (1, -1)]
    facts = [(x, y, l) for x in parties for y in parties if x != y for l in lits]
    return parties, lits, facts
def states(facts):
    for mask in range(1 << len(facts)):
        yield frozenset(f for i, f in enumerate(facts) if mask >> i & 1)
def consistent(s): return not any((x, y, neg(l)) in s for (x, y, l) in s)
# duty fact (x, y, l): x owes y that x do l (l = (act, +1) is doing the act, (act, -1) is refraining from it).
def R(s, h, o, l):  return (o, h, l) in s            # h has a right against o that o do l
def N(s, h, o, l):  return not R(s, h, o, l)         # h has no right against o that o do l
def Du(s, h, o, l): return (h, o, l) in s            # h has a duty to o to do l
def Pr(s, h, o, l):                                  # h has a privilege against o to do l: no duty to o to refrain
    return ((h, o, l) if CONTROL else (h, o, neg(l))) not in s
def b2():
    print("[2] first-order model: duty facts; right, no-right and privilege defined from them")
    for (n, m) in ((2, 1), (3, 1), (2, 2)):
        parties, lits, facts = make(n, m); sts = list(states(facts))
        cor_r = cor_p = opp_r = opp_p = 0; cons = 0; ought_may_iff = True; tri = True; both_or_none = True
        for s in sts:
            c = consistent(s); cons += c; all_om = True
            for h in parties:
                for o in parties:
                    if h == o: continue
                    for l in lits:
                        cor_r += R(s, h, o, l) == Du(s, o, h, l)
                        cor_p += Pr(s, h, o, l) == N(s, o, h, neg(l))
                        opp_r += R(s, h, o, l) != N(s, h, o, l)
                        opp_p += Pr(s, h, o, l) != Du(s, h, o, neg(l))
                        if Du(s, h, o, l) and not Pr(s, h, o, l): all_om = False
                        if c and l[1] == 1:
                            k = (Du(s, h, o, l), Du(s, h, o, neg(l)), Pr(s, h, o, l) and Pr(s, h, o, neg(l)))
                            tri = tri and sum(k) == 1
                            both_or_none = both_or_none and (Pr(s, h, o, l) or Pr(s, h, o, neg(l)))
            ought_may_iff = ought_may_iff and (all_om == c)
        tot = len(sts) * n * (n - 1) * len(lits)
        ok(cor_r == tot, f"n={n} parties, {m} act(s), {len(sts)} states: right(h,o,l) iff duty(o,h,l) in all {tot} cases (DEFINITIONAL; this checks the code implements it)")
        ok(cor_p == tot, f"  privilege(h,o,l) iff no-right(o,h,not l) in all {tot} cases (DEFINITIONAL)")
        ok(opp_r == tot and opp_p == tot, f"  right/no-right and privilege/duty-to-refrain are contradictories (exactly one holds) in all {tot} cases (DEFINITIONAL)")
        ok(cons == 3 ** (n * (n - 1) * m), f"  consistent states (no state owes both l and not l to the same party): {cons} of {len(sts)}, equal to 3^{n * (n - 1) * m}")
        ok(ought_may_iff, "  'ought implies may' (every duty to do l comes with a privilege to do l) holds in a state if and only if the state is consistent")
        ok(tri, "  in a consistent state each (holder, other, act) is in exactly one of: duty to do, duty to refrain, liberty (privilege both ways)")
        ok(both_or_none, "  in a consistent state at least one of privilege to do l and privilege to refrain from l holds")
    ok(Du(frozenset(), 0, 1, (0, 1)) is False and Pr(frozenset(), 0, 1, (0, 1)) is True, "the pointwise implication from duty to privilege has no converse: with no duties there is a privilege without a duty (CJ-22)")
    w = frozenset({(0, 1, (0, 1)), (0, 1, (0, -1))})
    ok(not consistent(w) and Du(w, 0, 1, (0, 1)) and not Pr(w, 0, 1, (0, 1)), "outside consistent states the pointwise implication fails: an inconsistent state has a duty to do l with no privilege to do l (CJ-22)")

# ---------- [3] second-order model ----------
def promise(x, y, l): return (x, lambda s: s | {(x, y, l)}, f"promise({x},{y},{l})")
def release(y, x, l): return (y, lambda s: (s | {(x, y, neg(l))}) if CONTROL else (s - {(x, y, l)}), f"release({y},{x},{l})")   # planted under --control: release keeps the duty and adds its opposite
def power(M, sts, actor, f):                         # actor can change whether fact f is in the state by some act in M
    return any((f in s) != (f in a(s)) for (who, a, _) in M if who == actor for s in sts)
def b3():
    print("[3] second-order model: acts that change states; power, liability, immunity, disability")
    parties, lits, facts = make(3, 1); sts = list(states(facts)); cons = [s for s in sts if consistent(s)]
    ok(len(cons) == 729, f"3 parties, 1 act: {len(cons)} consistent states of {len(sts)}")
    rel_ok = all(consistent(release(y, x, l)[1](s)) for s in cons for (x, y, l) in facts)
    ok(rel_ok, "release of any one duty preserves consistency in every consistent state")
    brk = 0; exact = True
    for (x, y, l) in facts:
        a = promise(x, y, l)[1]
        for s in cons:
            res = consistent(a(s)); blocked = (x, y, neg(l)) in s
            exact = exact and (res == (not blocked)); brk += (not res)
    ok(exact, "an unconditional promise(x,y,l) keeps a consistent state consistent if and only if the state has no duty of x to y to do the opposite of l")
    per = [sum(not consistent(promise(x, y, l)[1](s)) for s in cons) for (x, y, l) in facts]
    ok(per == [243] * 12, f"each of the 12 promises breaks consistency in exactly 243 consistent states, individually (CJ-23): {sorted(set(per))}")
    ok(brk == 12 * 243, f"counted over all {12} promises and {len(cons)} consistent states, {brk} of {12 * len(cons)} applications break consistency (each promise breaks it in 243 states)")
    acts = [promise(x, y, l) for (x, y, l) in facts] + [release(y, x, l) for (x, y, l) in facts]
    M = acts
    Mp = [a for a in acts if a[2].startswith("promise")]
    f = (0, 1, (0, 1))
    ok(power(M, sts, 0, f) and power(M, sts, 1, f) and not power(M, sts, 2, f), "with promises and releases, parties 0 and 1 have a power over fact 'party 0 owes party 1 to do the act' and party 2 has none (it holds: 0 promises, 1 releases)")
    ok(power(Mp, sts, 0, f) and not power(Mp, sts, 1, f), "with promises only, party 1 loses that power: powers belong to the pair (states, acts), not to a state")
    ok(not any(power([], sts, a, g) for a in range(3) for g in facts), "with no acts no party has a power over any of the 12 facts, over the same set of states")
    dis = lambda M_, x, f_: not power(M_, sts, x, f_)                           # disability: no power (DEFINITIONAL)
    lib = lambda M_, o, x, f_: (o in f_[:2]) and power(M_, sts, x, f_)           # o is liable to x over f_
    imm = lambda M_, o, x, f_: (o in f_[:2]) and not power(M_, sts, x, f_)       # o is immune from x over f_
    ok(lib(M, 1, 0, f) and imm(M, 1, 2, f) and imm(M, 0, 2, f), "liability and immunity of a concerned party follow: party 1 is liable to party 0 over f and immune from party 2 (DEFINITIONAL: liability is the other side of power, immunity of disability)")
    ok(all(dis(M, x, g) == (not power(M, sts, x, g)) for x in range(3) for g in facts), "disability is defined as the absence of power, for every party and fact (DEFINITIONAL)")
    ok(all(lib(M, o, x, g) != imm(M, o, x, g) for o in range(3) for x in range(3) for g in facts if o in g[:2]), "for a concerned party, liability and immunity are contradictories, and disability is the contradictory of power (DEFINITIONAL)")
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.bad = []
    def handle_starttag(s, t, a):
        if t not in ("meta", "link", "br", "hr", "img", "input"): s.st.append(t)
    def handle_endtag(s, t):
        if not s.st or s.st[-1] != t: s.bad.append(t)
        else: s.st.pop()
def b4():
    print("[4] pages")
    ch = H / "ch03-rights-duties-powers-immunities.html"
    if not ch.exists(): ok(False, "ch03-rights-duties-powers-immunities.html missing"); return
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
    ok("not legal advice" in txt.lower() and "no statute" in txt.lower(), "the chapter says it is not legal advice and uses no statute, case or corpus text")
    src = Path(__file__).read_text(encoding="utf8")
    ok(not re.search("fl" + "oat\\(|random\\.|math\\.sqrt", src), "this script uses no floating-point call and no randomness")
def main():
    for b in (b1, b2, b3, b4): b()
    print("\nall blocks hold." if not fails else f"\n{len(fails)} block(s) failed.")
    sys.exit(1 if fails else 0)
main()
