#!/usr/bin/env python3
"""Insert (or refresh) the verification block on book7/index.html, between markers so that it is idempotent.
  python3 patch_index.py --index book7/index.html --inventory book7/verify/data/inventory.json --out PATH"""
import argparse, json, re
ap = argparse.ArgumentParser(); ap.add_argument("--index", required=True); ap.add_argument("--inventory", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
inv = json.load(open(a.inventory, encoding="utf-8")); c = inv["counts"]; ok = "Ǝ"; fa = "∀"
block = ('<!--pa-verify-7:begin-->\n  <div class="box" style="border:1px solid #c4bba8;background:#ebe6da;padding:1rem 1.2rem;margin:1.4rem 0">\n'
 '    <span style="display:block;font-family:ui-monospace,Menlo,monospace;font-size:.6rem;letter-spacing:.11em;text-transform:uppercase;color:#7a3410;margin-bottom:.5rem">Verification · PHAT L%s%sN SLU</span>\n'
 '    <p style="margin:0"><a href="verify/index.html"><strong>What each chapter\'s script reports</strong></a> &mdash; %d chapters inspected: %d scripts pass, %d fail, %d chapters have no script yet. '
 '<a href="verify/euler.html"><strong>Euler 1747</strong></a> is taken statement by statement, with script reproduction, Lean and independent review kept apart. No chapter has been independently reviewed.</p>\n  </div>\n<!--pa-verify-7:end-->\n') % (ok, fa, len(inv["records"]), c.get("PASS", 0), c.get("FAIL", 0) + c.get("TIMEOUT", 0), c.get("NO_SCRIPT", 0))
s = open(a.index, encoding="utf-8").read()
if "<!--pa-verify-7:begin-->" in s: s = re.sub(r"<!--pa-verify-7:begin-->.*?<!--pa-verify-7:end-->\n", lambda m: block, s, flags=re.S)
else:
    anchor = '<div class="page">\n'
    assert s.count(anchor) == 1, "anchor not found exactly once"
    s = s.replace(anchor, anchor + "\n" + block, 1)
open(a.out, "w", encoding="utf-8").write(s)
