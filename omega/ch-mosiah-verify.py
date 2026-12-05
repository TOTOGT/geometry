#!/usr/bin/env python3
"""
omega/ch-mosiah-verify.py -- every number in the numerical sections of omega/ch-mosiah-standard.html, produced here.

Blocks:
  [1] Alma 11:3-19 as relations between units, evaluated in exact rational arithmetic (one measure of grain = 1)
  [2] The finite doubling identity and the two dyadic bases: {1,2,4} and {1/8,...,4}; unique representation; 63/8
  [3] What the extra denominations 7 and 3/2 do to the number of ways to form a value (each piece used at most once)
  [4] Minimum number of pieces under STATED assumptions, compared with other denomination sets over an identical range
  [6] Weighing models: one pan (binary) and two pans (ternary), and where Alma 11's eight units stand under the one-pan objective
  [7] The BBP series for pi (partial sums, hexadecimal digits) and a worked Eyring rate-equation example
  [5] Arithmetic on the time-marker numbers that are explicit in the verses (Mosiah 29, 3 Nephi 1-2), plus the Ether 1
      lineage list and the Omni year counts

This script checks ARITHMETIC only. It does not check that Alma 11 was a monetary system in use, that the units were
minted, weighed or traded as the table assumes, that the narrated chronology is historical, or any comparison with
other traditions. The verse numbers and the numbers in block [5] were read from the official text
(churchofjesuschrist.org, English edition) on 2026-12-05 and are entered below as data; re-check them against the text.
Standard library only.  Run:  python3 omega/ch-mosiah-verify.py
"""
from fractions import Fraction as F
from itertools import combinations
from collections import Counter, defaultdict
import sys

FAIL = []
def check(label, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (("   " + detail) if detail else ""))
    if not ok:
        FAIL.append(label)

# ---------------------------------------------------------------- [1] the text as relations
print("[1] Alma 11:3-19 as relations; grain measure = 1")
senine = F(1)                      # vv. 3, 7: a senine of gold = a senum of silver = a measure of grain
senum = senine
seon = 2 * senine                  # v. 8
shum = 2 * seon                    # v. 9
limnah = senine + seon + shum      # v. 10: "worth all of the above" -- the sum is ours, not stated
amnor = 2 * senum                  # v. 11
ezrom = 4 * senum                  # v. 12
onti = senum + amnor + ezrom       # v. 13: "worth all of the above"
shiblon = senum / 2                # v. 15
shiblum = shiblon / 2              # v. 16
leah = shiblum / 2                 # v. 17
antion = 3 * shiblon               # v. 19
units = {"senine": senine, "seon": seon, "shum": shum, "limnah": limnah, "senum": senum, "amnor": amnor,
         "ezrom": ezrom, "onti": onti, "shiblon": shiblon, "shiblum": shiblum, "leah": leah, "antion": antion}
for k, v in units.items():
    print("        %-8s = %s" % (k, v))
check("limnah = 7 and onti = 7", limnah == 7 and onti == 7)
check("shiblon, shiblum, leah = 1/2, 1/4, 1/8", (shiblon, shiblum, leah) == (F(1, 2), F(1, 4), F(1, 8)))
check("antion = 3/2", antion == F(3, 2))
check("shiblon + shiblum + leah = 7/8", shiblon + shiblum + leah == F(7, 8))

# ---------------------------------------------------------------- [2] dyadic bases
print("[2] Doubling identity and unique representation")
check("sum_{k=0}^{n-1} 2^k = 2^n - 1 for n = 1..64", all(sum(2 ** k for k in range(n)) == 2 ** n - 1 for n in range(1, 65)))
def subset_sums(vals):
    out = defaultdict(list)
    for r in range(len(vals) + 1):
        for c in combinations(range(len(vals)), r):
            out[sum(vals[i] for i in c)].append(c)
    return out
S3 = subset_sums([F(1), F(2), F(4)])
check("{1,2,4}: 8 subsets give 8 distinct sums", len(S3) == 8 and all(len(v) == 1 for v in S3.values()))
check("{1,2,4}: the sums are exactly 0..7", sorted(S3) == [F(i) for i in range(8)])
B6 = [F(1, 8), F(1, 4), F(1, 2), F(1), F(2), F(4)]
S6 = subset_sums(B6)
check("{1/8..4}: 64 subsets give 64 distinct sums", len(S6) == 64 and all(len(v) == 1 for v in S6.values()))
check("{1/8..4}: the sums are exactly 0, 1/8, ..., 63/8", sorted(S6) == [F(i, 8) for i in range(64)])
check("sum of the six = 63/8", sum(B6) == F(63, 8))

# ---------------------------------------------------------------- [3] alternatives from 7 and 3/2
print("[3] Number of subsets (each piece at most once) with the extra denominations 7 and 3/2")
def reps(vals):
    s = subset_sums(vals)
    return {v: len(c) for v, c in s.items()}
M = B6 + [F(3, 2), F(7)]
sets = {"B6": B6, "B6+7": B6 + [F(7)], "B6+3/2": B6 + [F(3, 2)], "B6+3/2+7 (M)": M}
for name, vals in sets.items():
    r = reps(vals)
    multi = {v: n for v, n in r.items() if n > 1}
    print("        %-14s pieces=%d  distinct values=%d  values with >1 way=%d  max ways=%d" %
          (name, len(vals), len(r), len(multi), max(r.values())))
r6 = reps(B6); rM = reps(M)
check("B6: every value reachable in exactly one way", set(r6.values()) == {1})
check("M: 256 subsets, and some value has more than one way", sum(rM.values()) == 256 and max(rM.values()) > 1)
check("value 7 in M has more than one way (7 itself, and 4+2+1)", rM[F(7)] >= 2)
check("value 3/2 in M has more than one way (3/2 itself, and 1+1/2)", rM[F(3, 2)] >= 2)
check("value 3 in B6 is 2+1 only; in M it is also 3/2+1+1/2 (two ways)", rM[F(3)] == 2 and r6[F(3)] == 1,
      "ways in M=%d" % rM[F(3)])

# ---------------------------------------------------------------- [4] minimum pieces
print("[4] Minimum number of pieces, unlimited supply of each denomination, metals pooled")
print("    Assumptions: values are multiples of 1/8 of a grain measure; every denomination may be used any number of times;")
print("    gold/silver distinction ignored; objective = fewest pieces; range = every multiple of 1/8 in the stated interval.")
def min_pieces(denoms_eighths, top):
    INF = 10 ** 9
    best = [0] + [INF] * top
    for n in range(1, top + 1):
        for d in denoms_eighths:
            if d <= n and best[n - d] + 1 < best[n]:
                best[n] = best[n - d] + 1
    return best
systems = {
    "binary six {1/8..4}":       [F(1, 8), F(1, 4), F(1, 2), F(1), F(2), F(4)],
    "Alma 11 (M, eight units)":  [F(1, 8), F(1, 4), F(1, 2), F(1), F(3, 2), F(2), F(4), F(7)],
    "M without 7":               [F(1, 8), F(1, 4), F(1, 2), F(1), F(3, 2), F(2), F(4)],
    "M without 3/2":             [F(1, 8), F(1, 4), F(1, 2), F(1), F(2), F(4), F(7)],
    "1-2-5 pattern (six)":       [F(1, 8), F(2, 8), F(5, 8), F(1), F(2), F(5)],
}
results = {}
for lo_hi, top in (("1/8..63/8", 63), ("1/8..15", 120)):
    print("    range %s (%d values)" % (lo_hi, top))
    for name, den in systems.items():
        d8 = [int(x * 8) for x in den]
        b = min_pieces(d8, top)[1:]
        results[(lo_hi, name)] = (max(b), F(sum(b), len(b)))
        print("        %-26s denominations=%d  worst case=%2d pieces  mean=%s (%.3f)" %
              (name, len(den), max(b), F(sum(b), len(b)), float(F(sum(b), len(b)))))
check("range 1/8..63/8: adding 7 and 3/2 to the binary six does not raise the worst case",
      results[("1/8..63/8", "Alma 11 (M, eight units)")][0] <= results[("1/8..63/8", "binary six {1/8..4}")][0])
check("range 1/8..63/8: M's mean is below the binary six's mean",
      results[("1/8..63/8", "Alma 11 (M, eight units)")][1] < results[("1/8..63/8", "binary six {1/8..4}")][1])
print("    No optimality claim: the comparison fixes one objective, one range and four rival sets.")

# ---------------------------------------------------------------- [5] explicit time markers
print("[5] Explicit numbers in the verses (entered as data from the official text)")
# 509 years since Lehi left Jerusalem at the end of the kings (Mosiah 29:46); 600 at the end of judges year 91
# (3 Nephi 1:1); 609 and 'a hundred years since Mosiah' and 'nine years since the sign' (3 Nephi 2:5-8)
check("Mosiah 29:46 (509) + judges years passed at 3 Ne 1:1 (91) = 600 years since Lehi, as 3 Ne 1:1 states", 509 + 91 == 600)
check("509 + 100 years since the days of Mosiah (3 Ne 2:5) = 609 (3 Ne 2:6)", 509 + 100 == 609)
check("91 + 9 years since the sign (3 Ne 2:7) = 100", 91 + 9 == 100)
print("    These agree only under one reading: 'year N passed away' means N completed years of the judges, counted from")
print("    the 509th year. If the 509 were instead counted at the end of the first judges year, 3 Ne 1:1 would read 599.")
print("    (illustration, not a check: that alternative reading gives 509 + 91 - 1 = %d, not the stated 600)" % (509 + 91 - 1))
judges_years = [("Alma 1:1", 1), ("Alma 1:33", 5), ("Alma 63:1", 36), ("Alma 63:10", 39), ("Hel 1:1", 40), ("Hel 1:14", 41),
                ("Hel 2:1", 42), ("Hel 3:37", 53), ("3 Ne 1:1", 91)]
check("judges-year labels read in verse order never decrease", all(a[1] <= b[1] for a, b in zip(judges_years, judges_years[1:])))
print("    Omni 1:3 gives 276 and 282 years, Omni 1:5 gives 320 years; no verse states the epoch they count from.")
print("    So no difference between them is computed here. (Reference epochs are an open question, not a result.)")
ether = ["Ether", "Coriantor", "Moron", "Ethem", "Ahah", "Seth", "Shiblon", "Com", "Coriantum", "Amnigaddah", "Aaron",
         "Heth", "Hearthom", "Lib", "Kish", "Corom", "Levi", "Kim", "Morianton", "Riplakish", "Shez", "Heth", "Com",
         "Coriantum", "Emer", "Omer", "Shule", "Kib", "Orihah", "Jared"]
check("Ether 1:6-32 list has 30 names and so 29 links", len(ether) == 30 and len(ether) - 1 == 29)
dupes = {n: [i + 1 for i, x in enumerate(ether) if x == n] for n, c in Counter(ether).items() if c > 1}
print("    repeated names (positions in the list):", dupes)
check("exactly three names repeat: Com, Coriantum, Heth", sorted(dupes) == ["Com", "Coriantum", "Heth"])
check("26 + 3 = 29 links (26 'son of', 3 'descendant of')", 26 + 3 == 29)
print("    Ether 6:11 states 344 days on the water. No relation to any calendar length is stated, and none is claimed.")


# ---------------------------------------------------------------- [6] weighing models
print("[6] Weighing models (mathematical models only, not reconstructions of any equipment)")
from itertools import product
# one pan: n weights give at most 2^n - 1 distinct positive totals (2^n subsets minus the empty one); {1,2,4,..} attains it
check("one pan, 4 weights {1,2,4,8}: totals 1..15, each exactly once", sorted(sum(c) for r in range(1, 5) for c in combinations([1, 2, 4, 8], r)) == list(range(1, 16)))
best_one = max(len({sum(c) for r in range(1, 5) for c in combinations(ws, r)}) for ws in combinations(range(1, 41), 4))
check("one pan: no set of 4 positive integers (searched among 1..40) weighs more than 15 distinct totals", best_one == 15, "max=%d (the bound 2^4-1 holds for any weights)" % best_one)
# two pans: each weight has three states (left, off, right): at most 3^n signed totals, symmetric about 0, so at most (3^n-1)/2 positive values
tern = {}
for co in product((-1, 0, 1), repeat=4):
    tern.setdefault(sum(c * w for c, w in zip(co, (1, 3, 9, 27))), []).append(co)
check("two pans, 4 weights {1,3,9,27}: totals 1..40 each exactly once with coefficients in {-1,0,1}",
      sorted(v for v in tern if v > 0) == list(range(1, 41)) and all(len(c) == 1 for c in tern.values()) and len(tern) == 81)
check("(3^n - 1)/2 = 40 for n = 4", (3 ** 4 - 1) // 2 == 40)
# where Alma 11's eight units stand under the ONE-PAN objective (largest N with every multiple 1/8..N/8 a subset total)
Msums = {sum(c) for r in range(9) for c in combinations(M, r)}
N = 0
while F(N + 1, 8) in Msums:
    N += 1
print("    Alma 11's eight units (each piece at most once) reach every multiple of 1/8 up to %d/8 and no further; eight binary pieces reach 255/8." % N)
check("Alma 11's eight units cover 1/8..131/8 contiguously (131 values), less than the 255 eight binary pieces would", N == 131 and N < 255)
print("    So Alma 11 is not optimal under the one-pan objective. That objective is not the text's; no claim of optimality is made either way.")

# ---------------------------------------------------------------------------------------------------------
print("\n[7] Two formulas named on the page: the BBP series for pi and the Eyring rate equation (arithmetic only)")
# BBP: pi = sum_k 16^-k ( 4/(8k+1) - 2/(8k+4) - 1/(8k+5) - 1/(8k+6) ), exact rational partial sums
def bbp_partial(n):
    return sum(F(1, 16 ** k) * (F(4, 8 * k + 1) - F(2, 8 * k + 4) - F(1, 8 * k + 5) - F(1, 8 * k + 6)) for k in range(n))
PI_DEC = "3.14159265358979323846264338327950288419716939937510"      # data: first 50 decimals of pi
from decimal import Decimal, getcontext
getcontext().prec = 60
approx = bbp_partial(60)
err = abs(Decimal(approx.numerator) / Decimal(approx.denominator) - Decimal(PI_DEC))
check("BBP partial sum with 60 terms agrees with pi to 50 decimals", err < Decimal(10) ** -49, "error %.2e" % err)
# the terms shrink by about 1/16 each step, which is why the tail after 60 terms is below 16^-59
# hexadecimal digits of the fractional part from the exact partial sum, versus the spigot form (modular exponentiation)
def hex_from_sum(nd):
    x = approx - 3
    out = ""
    for _ in range(nd):
        x *= 16
        d = int(x); out += "0123456789ABCDEF"[d]; x -= d
    return out
def bbp_digit(n):          # n-th hexadecimal digit after the point, n >= 1, using only the BBP series with modular powers
    def S(j, n):
        t = F(0)
        for k in range(n):
            t += F(pow(16, n - 1 - k, 8 * k + j), 8 * k + j)
        for k in range(n, n + 30):
            t += F(1, 16 ** (k - n + 1) * (8 * k + j))
        return t
    x = 4 * S(1, n - 1 + 1) - 2 * S(4, n) - S(5, n) - S(6, n)
    x = x - (x.numerator // x.denominator)
    return "0123456789ABCDEF"[int(x * 16)]
direct = hex_from_sum(24)
spigot = "".join(bbp_digit(n) for n in range(1, 25))
print("    hex digits of pi after the point, from the exact sum: " + direct)
print("    the same digits from the digit-extraction form:       " + spigot)
check("digit-extraction form reproduces the first 24 hexadecimal digits of pi", direct == spigot)
check("the first hexadecimal digits are 243F6A88 (pi = 3.243F6A88...)", direct.startswith("243F6A88"))
# Eyring equation, standard form k = kappa (kB T / h) exp(-dG / (R T)), SI exact constants (2019 definitions)
import math
kB, h, R = 1.380649e-23, 6.62607015e-34, 8.314462618
T, dG = 298.15, 80000.0
pref = kB * T / h
k = pref * math.exp(-dG / (R * T))
print("    kB*T/h at 298.15 K = %.3e per second; with dG = 80 kJ/mol the rate k = %.3e per second (kappa = 1)" % (pref, k))
check("worked Eyring example: kB T/h at 298.15 K is about 6.2e12 per second", abs(pref - 6.21e12) / 6.21e12 < 0.01)
check("worked Eyring example: k for 80 kJ/mol at 298.15 K lies between 0.05 and 0.07 per second", 0.05 < k < 0.07)
check("each extra 5.7 kJ/mol at 298.15 K lowers k by about a factor of 10 (R T ln 10 = %.2f kJ/mol)" % (R * T * math.log(10) / 1000),
      abs(R * T * math.log(10) / 1000 - 5.71) < 0.01)

print()
print("ALL CHECKS PASSED" if not FAIL else "FAILED: " + "; ".join(FAIL))
sys.exit(1 if FAIL else 0)
