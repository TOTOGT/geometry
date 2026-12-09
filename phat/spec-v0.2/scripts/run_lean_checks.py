#!/usr/bin/env python3
"""Fail-closed Lean gate for PHAT CI.

Exit status is 0 only if EVERY condition holds; any missing, empty, extra or unparsable item fails.
  * the generated manifest equals the committed inventory (ci/lean-inventory.json): exactly the expected files, expectations match;
  * every expected file exists and `lean` ran on it;
  * positive files: rc 0, no error lines, no 'sorry', and exactly one axiom report for EVERY expected theorem, each within the allowed axiom set;
  * negative files: rc != 0, at least one error, every error located after the PHAT-NEGATIVE-BEGIN marker (so prelude/compile faults cannot
    count), and the intended reason (inventory `error_regex`) appears inside an error diagnostic located after the marker (not in a warning or elsewhere).
  * Lean version equals the pinned toolchain (4.32.0, or inventory `lean_version`, or env PHAT_LEAN_VERSION).
  * positive files: every `theorem`/`lemma` declared in the file is in the inventory, and `axiom`, `opaque`, `unsafe`, `native_decide`,
    `implemented_by`, `extern`, `admit` do not occur. Scope note: this is a textual check of the generated file plus per-theorem `#print axioms`
    reports; it does not enumerate the Lean environment, so it is not a proof that no other declaration exists.
Writes results/lean-ci.json and results/logs/* (with SHA-256 digests) even on failure.
"""
import argparse, hashlib, json, os, re, subprocess, sys
MARK = '-- PHAT-NEGATIVE-BEGIN'
REPORT = re.compile(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|(does not depend on any axioms))")
ERRLINE = re.compile(r"^(?:.*?):(\d+):(\d+): error", re.M)
DIAG = re.compile(r"^(?:.*?):(\d+):(\d+): (error|warning|info)", re.M)
PIN = '4.32.0'   # pinned toolchain; overridable per inventory key `lean_version` or env PHAT_LEAN_VERSION
FORBIDDEN = re.compile(r"^\s*(?:private\s+|protected\s+)?(?:axiom|opaque|unsafe)\b|\b(?:native_decide|implemented_by|extern|admit)\b", re.M)
THM = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+)?(?:theorem|lemma)\s+([^\s:({\[]+)", re.M)

def error_blocks(text):
    ms = list(DIAG.finditer(text)); out = []
    for i, m in enumerate(ms):
        if m.group(3) == 'error': out.append((int(m.group(1)), text[m.start():(ms[i + 1].start() if i + 1 < len(ms) else len(text))]))
    return out
sha = lambda b: hashlib.sha256(b).hexdigest()

def run(out, inventory, results='results', lean=None):
    lean = lean or os.environ.get('PHAT_LEAN', 'lean')
    reasons, rows = [], []
    inv = json.load(open(inventory, encoding='utf8'))
    allowed = set(inv['allowed_axioms']); want = inv['files']
    os.makedirs(os.path.join(results, 'logs'), exist_ok=True)
    try:
        ver = subprocess.run([lean, '--version'], capture_output=True, text=True, timeout=60)
        version = (ver.stdout + ver.stderr).strip()
        if ver.returncode != 0 or not version: reasons.append(f"lean --version failed (rc {ver.returncode})")
        pin = os.environ.get('PHAT_LEAN_VERSION') or inv.get('lean_version') or PIN
        if version and not re.search(r"\(version " + re.escape(pin) + r"[,)]", version): reasons.append(f"lean version is not the pinned {pin}: {version!r}")
    except (OSError, subprocess.SubprocessError) as e:
        version = ''; reasons.append(f"lean unavailable: {e}")
    try: man = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf8'))
    except (OSError, ValueError) as e: man = []; reasons.append(f"manifest unreadable: {e}")
    got = {m.get('file'): m.get('expect') for m in man if isinstance(m, dict)}
    if not man: reasons.append("manifest is empty")
    if len(got) != len(man): reasons.append("manifest has duplicate or malformed entries")
    if set(got) != set(want): reasons.append(f"manifest files differ from inventory: missing {sorted(set(want) - set(got))}, extra {sorted(set(got) - set(want))}")
    for f, spec in want.items():
        if f in got and got[f] != spec['expect']: reasons.append(f"{f}: manifest expectation {got[f]!r} != inventory {spec['expect']!r}")
    if len(want) == 0: reasons.append("inventory is empty")
    for f, spec in sorted(want.items()):
        row = {'file': f, 'expect': spec['expect'], 'problems': []}; rows.append(row); P = row['problems']
        path = os.path.join(out, f)
        if not os.path.isfile(path): reasons.append(f"{f}: file missing"); continue
        src = open(path, encoding='utf8').read(); row['sha256'] = sha(src.encode('utf8'))
        try: p = subprocess.run([lean, path], capture_output=True, text=True, timeout=900); text = p.stdout + p.stderr; rc = p.returncode
        except (OSError, subprocess.SubprocessError) as e: reasons.append(f"{f}: lean did not run: {e}"); continue
        row['rc'] = rc
        lp = os.path.join(results, 'logs', f + '.log'); open(lp, 'w', encoding='utf8').write(text); row['log_sha256'] = sha(text.encode('utf8'))
        errs = [int(m.group(1)) for m in ERRLINE.finditer(text)]
        if spec['expect'] == 'pass':
            if rc != 0: P.append(f"rc {rc}")
            if errs: P.append(f"error lines {errs}")
            if re.search(r"\bsorry\b", text): P.append("output mentions sorry")
            names = THM.findall(src)
            for m in FORBIDDEN.finditer(src): P.append(f"forbidden construct {m.group(0).strip()!r} in positive file")
            if sorted(names) != sorted(spec['theorems']): P.append(f"theorems in file differ from inventory: {sorted(set(names) ^ set(spec['theorems']))[:5]}")
            reps = {}
            for m in REPORT.finditer(text):
                if m.group(1) in reps: P.append(f"duplicate axiom report for {m.group(1)}")
                reps[m.group(1)] = set() if m.group(3) else {a.strip() for a in m.group(2).split(',') if a.strip()}
            for t in spec['theorems']:
                if t not in reps: P.append(f"no axiom report for {t}")
                elif not reps[t] <= allowed: P.append(f"{t}: disallowed axioms {sorted(reps[t] - allowed)}")
            extra = sorted(set(reps) - set(spec['theorems']))
            if extra: P.append(f"axiom reports for unexpected declarations {extra}")
            row['axiom_reports'] = {k: sorted(v) for k, v in reps.items()}
        else:
            if rc == 0: P.append("expected failure but Lean accepted the file")
            ml = [i + 1 for i, l in enumerate(src.splitlines()) if l.strip() == MARK]
            if len(ml) != 1: P.append(f"needs exactly one {MARK} marker (found {len(ml)})")
            elif not errs: P.append("no error lines in Lean output")
            elif min(errs) <= ml[0]: P.append(f"error at line {min(errs)} is not after the negative marker (line {ml[0]}): unrelated failure")
            rel = [b for ln, b in error_blocks(text) if len(ml) == 1 and ln > ml[0]]
            if not any(re.search(spec['error_regex'], b, re.S | re.I) for b in rel): P.append(f"no error after the marker matches intended reason /{spec['error_regex']}/")
        if P: reasons.append(f"{f}: " + "; ".join(P))
    ok = not reasons
    report = {'ok': ok, 'positive_ok': ok, 'reasons': reasons, 'summary': f"{sum(not r['problems'] for r in rows)}/{len(rows)} Lean files met expectation",
              'lean_version': version, 'commit': os.environ.get('GITHUB_SHA') or _git(), 'github_run': os.environ.get('GITHUB_RUN_ID'),
              'inventory_sha256': sha(open(inventory, 'rb').read()), 'files': rows}
    json.dump(report, open(os.path.join(results, 'lean-ci.json'), 'w', encoding='utf8'), indent=1)
    return ok, report

def _git():
    try: return subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() or None
    except OSError: return None

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('out', nargs='?', default='out')
    ap.add_argument('--inventory', default='ci/lean-inventory.json'); ap.add_argument('--results', default='results')
    a = ap.parse_args(); ok, rep = run(a.out, a.inventory, a.results)
    print(rep['summary'], '| lean:', rep['lean_version'] or 'UNAVAILABLE')
    for r in rep['reasons']: print('FAIL:', r)
    sys.exit(0 if ok else 1)
