#!/usr/bin/env python3
"""Regression rule: a page may not show VERIFIED (or machine-verified, kernel-verified, zero sorry) for a result whose
named evidence is missing, contains sorry/admit, or declares an axiom.

  python3 verified_claims.py --repo . [--dm3-facts book7/verify/data/dm3-facts.json] [--baseline translation/book7/verified-claims-baseline.json]
         [--write-baseline PATH] [--out report.json]

Exit 1 when a finding is not in the baseline. The baseline lists findings that existed when the rule was introduced; it only
ever shrinks (a baseline entry that no longer fires is reported as stale). A tag containing "withdrawn" or "corrected" is exempt.
Static reading only: no Lean is run, and a pass is not a verification."""
import argparse, glob, hashlib, html, json, os, re, sys

TAG = re.compile(r"(\[[^\]\n]{0,160}?(?:VERIFIED|machine[- ]verified|kernel[- ]verified)[^\]\n]{0,160}\]|machine[- ]verified[^.\n]{0,90}|kernel[- ]verified[^.\n]{0,90}|zero\s+sorry[^.\n]{0,60})", re.I)
EXEMPT = re.compile(r"withdrawn|corrected|not confirmed|not verified|unverified|not kernel|never verified|is not|was not|no longer", re.I)
LEAN = re.compile(r"[A-Za-z0-9_\-]+\.lean\b")
PY = re.compile(r"[A-Za-z0-9_\-]+\.py\b")
SKIP_DIRS = ("book7/verify/", "book6/verify/", "_archive/", "_to_delete/", "docs/", "translation/", ".git/")

def strip_lean(src):
    src = re.sub(r"/-.*?-/", " ", src, flags=re.S)
    return re.sub(r"--[^\n]*", " ", src)

def lean_facts(path):
    try: code = strip_lean(open(path, encoding="utf-8", errors="replace").read())
    except OSError: return None
    return {"sorry": len(re.findall(r"\bsorry\b", code)), "admit": len(re.findall(r"\badmit\b", code)),
            "axiom_decls": len(re.findall(r"^\s*(?:private\s+|protected\s+)?axiom\b", code, flags=re.M))}

def text_of(h):
    h = re.sub(r"(?s)<(script|style).*?</\1>", " ", h)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).replace("\\_", "_")

def build_index(repo, dm3):
    idx = {}
    for p in glob.glob(os.path.join(repo, "**", "*.lean"), recursive=True):
        rel = os.path.relpath(p, repo)
        if rel.startswith((".git/", ".lake/")) or "/.lake/" in rel: continue
        f = lean_facts(p)
        if f: idx.setdefault(os.path.basename(p), []).append(dict(f, path=rel, where="repo"))
    for name, lst in (dm3 or {}).get("lean_index", {}).items():
        for e in lst: idx.setdefault(name, []).append({"sorry": e["code_sorry"], "admit": e.get("code_admit", 0), "axiom_decls": e.get("axiom_decls", 0), "path": e["path"], "where": "DM3-lab@" + dm3.get("commit", "")[:8]})
    return idx

def scan(repo, dm3_facts=None):
    dm3 = json.load(open(dm3_facts, encoding="utf-8")) if dm3_facts and os.path.exists(dm3_facts) else None
    idx = build_index(repo, dm3)
    pyfiles = {os.path.basename(p) for p in glob.glob(os.path.join(repo, "**", "*.py"), recursive=True)}
    findings = []; unevidenced = []; tags = 0
    for p in sorted(glob.glob(os.path.join(repo, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(p, repo)
        if rel.startswith(SKIP_DIRS): continue
        text = text_of(open(p, encoding="utf-8", errors="replace").read())
        seen = set()
        for m in TAG.finditer(text):
            tag = m.group(0).strip(); ctx = text[max(0, m.start() - 160): m.end() + 40]
            if EXEMPT.search(tag) or tag in seen: continue
            seen.add(tag); tags += 1
            leans = LEAN.findall(tag + " " + ctx[-200:]) if not LEAN.findall(tag) else LEAN.findall(tag)
            pys = PY.findall(tag)
            for ln in dict.fromkeys(leans):
                base = os.path.basename(ln); c = idx.get(base)
                if not c: findings.append({"page": rel, "kind": "lean_file_missing", "file": base, "tag": tag[:140]})
                else:
                    for e in c:
                        bad = [k for k in ("sorry", "admit", "axiom_decls") if e[k]]
                        if bad: findings.append({"page": rel, "kind": "lean_" + "_".join(bad), "file": e["path"], "where": e["where"], "tag": tag[:140]})
            for pn in dict.fromkeys(pys):
                if os.path.basename(pn) not in pyfiles: findings.append({"page": rel, "kind": "script_missing", "file": pn, "tag": tag[:140]})
            if not leans and not pys and re.search(r"zero\s+sorry|machine|kernel", tag, re.I):
                unevidenced.append({"page": rel, "tag": tag[:140]})
    for f in findings: f["key"] = "%s|%s|%s" % (f["page"], f["kind"], f["file"] or hashlib.sha1(f["tag"].encode()).hexdigest()[:10])
    return {"tags_examined": tags, "unevidenced_claims": len(unevidenced), "unevidenced": [{"page": u["page"], "tag": u["tag"]} for u in unevidenced], "findings": findings, "lean_files_indexed": len(idx)}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--dm3-facts"); ap.add_argument("--baseline")
    ap.add_argument("--write-baseline"); ap.add_argument("--out"); a = ap.parse_args()
    r = scan(a.repo, a.dm3_facts); keys = sorted({f["key"] for f in r["findings"]})
    if a.write_baseline:
        json.dump({"note": "Findings present when the rule was introduced. This list may only shrink.", "keys": keys}, open(a.write_baseline, "w"), indent=1, ensure_ascii=False)
    base = set(json.load(open(a.baseline))["keys"]) if a.baseline and os.path.exists(a.baseline) else set()
    new = [f for f in r["findings"] if f["key"] not in base]; stale = sorted(base - set(keys))
    r.update({"baseline": len(base), "new": new, "stale_baseline": stale})
    if a.out: json.dump(r, open(a.out, "w"), indent=1, ensure_ascii=False)
    print("tags examined %d (%d name no evidence file, informational), findings %d (baseline %d), new %d, stale baseline entries %d" % (r["tags_examined"], r["unevidenced_claims"], len(r["findings"]), len(base), len(new), len(stale)))
    for f in new: print("NEW", f["page"], f["kind"], f["file"], "|", f["tag"][:90])
    for k in stale: print("STALE", k)
    sys.exit(1 if new else 0)
if __name__ == "__main__": main()
