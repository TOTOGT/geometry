#!/usr/bin/env python3
"""Heat chapter: the hard-cutoff error bound E_m, kept apart from the minimax recovery radius, and the six Lean declarations
as recorded in book6/heat-receipt.json.

  E_m = sqrt(eps^2 * exp(2*T*lam_m) + 1/lam_{m+1}),  lam_j = (j*pi)^2,  T = 0.01, eps = 1e-5, m = 0..12   (lam_0 = 0)

E_m is the bound for the decoder that keeps modes 0..m-1 or so and discards the rest (a hard cutoff). The minimax radius is the
best worst-case error over ALL decoders; the receipt's certificate prints it for N modes. They are different quantities and are
never compared as if one were the other. Nothing here runs Lean: the Lean facts are read from the stored receipt.

  python3 heat_cutoff.py --repo . --out book6/verify/data/heat-cutoff.json"""
import argparse, hashlib, json, os, re, sys
from mpmath import mp, mpf, sqrt, exp, pi
mp.dps = 40
T, EPS, MAXM = mpf("0.01"), mpf("1e-5"), 12
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

def table():
    lam = lambda j: (j * pi) ** 2
    rows = []
    for m in range(0, MAXM + 1):
        e = sqrt(EPS ** 2 * exp(2 * T * lam(m)) + 1 / lam(m + 1)); rows.append({"m": m, "E_m": mp.nstr(e, 12), "E_m_value": float(e)})
    best = min(rows, key=lambda r: r["E_m_value"]); return rows, best

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--out", required=True); a = ap.parse_args()
    b6 = os.path.join(a.repo, "book6"); rc = json.load(open(os.path.join(b6, "heat-receipt.json"), encoding="utf-8"))
    rows, best = table()
    cert = next(x for x in rc if x["command"][-1] == "heat-certificate.py")["output"]
    mm = [{"N": int(m.group(1)), "lo": m.group(4), "hi": m.group(5)} for m in re.finditer(r"^(\d+) (\d+) (\d+) radius between ([\d.]+) and ([\d.]+)$", cert, re.M)]
    assert mm, "no minimax lines in the certificate output"
    sat = max(mm, key=lambda r: r["N"])  # saturated value: the last row, equal to the rows for 10 and 11
    sat_val = mpf(sat["lo"]); ratio = mpf(best["E_m_value"]) / sat_val
    mm8 = next(r for r in mm if r["N"] == 8)
    decls = []
    ver = next(x for x in rc if x["command"][-1] == "--version")["output"].strip()
    axl = {}
    for x in rc:
        for m in re.finditer(r"'([\w.]+)' depends on axioms: \[([^\]]*)\]", x["output"]): axl[m.group(1)] = [s.strip() for s in m.group(2).split(",")]
    for name, f in (("HeatLoss.completion", "HeatLoss.lean"), ("HeatLoss.coordinate", "HeatLoss.lean"), ("HeatLoss.pair", "HeatLoss.lean"), ("HeatLoss.obstruction", "HeatLoss.lean"), ("HeatLoss.aggregate", "HeatLoss.lean"), ("HeatLoss.infiniteRecovery", "HeatLimit.lean")):
        src = open(os.path.join(b6, f), encoding="utf-8").read().split("\n"); short = name.split(".")[1]
        line = next(i + 1 for i, l in enumerate(src) if re.match(r"\s*theorem %s\b" % short, l))
        decls.append({"name": name, "file": "book6/" + f, "line": line, "axioms": axl.get(name), "status": "AUTHOR_VERIFIED_INDEPENDENT_REPLAY_PENDING"})
    chk = [x["exit"] for x in rc if x["command"][0] == "leanchecker"]
    out = {"note": "Computed here with mpmath at 40 digits from the formula in the module docstring. The Lean facts are read from the stored receipt and were not re-run.",
           "parameters": {"T": "0.01", "eps": "1e-5", "K": 12, "lam_j": "(j*pi)^2"},
           "hard_cutoff": rows, "best_hard_cutoff": {"m": best["m"], "E_m": best["E_m"]},
           "minimax_from_receipt": mm, "minimax_saturated": sat["lo"], "minimax_at_8_modes": mm8["lo"],
           "ratio_best_cutoff_to_saturated_minimax": mp.nstr(ratio, 8), "excess_percent": mp.nstr((ratio - 1) * 100, 4),
           "ratio_8_mode_minimax_to_saturated_minimax": mp.nstr(mpf(mm8["lo"]) / sat_val, 8),
           "lean": {"version_line": ver, "declarations": decls, "leanchecker_exit_codes": chk, "receipt_sha256": sha(os.path.join(b6, "heat-receipt.json")),
                    "HeatLoss.lean_sha256": sha(os.path.join(b6, "HeatLoss.lean")), "HeatLimit.lean_sha256": sha(os.path.join(b6, "HeatLimit.lean")),
                    "status": "Author-run compile and leanchecker, recorded in a stored receipt. Independent replay pending."}}
    os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("best hard cutoff m=%d E=%s; minimax saturated %s; excess %s%%" % (best["m"], best["E_m"], sat["lo"], out["excess_percent"]))
if __name__ == "__main__": main()
