import json, html, os, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)  # the phat/ directory of the repository
B = json.load(open(SRC + '/spec-v0.2/results/benchmark-v02.json'))
ROWS = {r['corpus']: r for r in B['rows']}
GH = 'https://github.com/TOTOGT/geometry/blob/main/phat/'
GHR = 'https://github.com/TOTOGT/geometry/actions/runs/'
E = html.escape

CSS = r"""
:root{--bg:#fbfbf9;--fg:#1d2024;--mut:#4f5863;--line:#d6d8d2;--soft:#f1f2ee;--acc:#1f4e79;--ok:#1d6b3a;--bad:#9b2226;--warn:#7a4f00;
--sA:#7a8591;--sB:#1f4e79;--sD:#b3541e;--sC:#b3541e}
@media(prefers-color-scheme:dark){:root{--bg:#14171a;--fg:#e6e8ea;--mut:#a3adb8;--line:#2f353c;--soft:#1c2024;--acc:#8dbbe8;--ok:#79cf97;--bad:#f09a9d;--warn:#e3b865;--sA:#9aa5b1;--sB:#8dbbe8;--sD:#e8905a;--sC:#e8905a}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 Georgia,"Times New Roman",serif}
.wrap{max-width:780px;margin:0 auto;padding:0 18px}
.skip{position:absolute;left:-999px;top:0;background:var(--bg);color:var(--fg);padding:8px 12px;border:1px solid var(--line)}
.skip:focus{left:8px;top:8px;z-index:9}
nav.site{border-bottom:1px solid var(--line);font:500 .86rem system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
nav.site .wrap{display:flex;flex-wrap:wrap;gap:4px 18px;padding-top:11px;padding-bottom:11px}
nav.site a{color:var(--mut);text-decoration:none;padding:3px 0}
nav.site a[aria-current=page]{color:var(--fg);border-bottom:2px solid var(--acc)}
nav.site a:hover{color:var(--acc)}
a{color:var(--acc)}
a:focus-visible,button:focus-visible,summary:focus-visible,textarea:focus-visible,input:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
h1{font:600 1.85rem/1.22 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;margin:30px 0 8px;letter-spacing:-.01em}
h2{font:600 1.22rem/1.3 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;margin:40px 0 10px;padding-top:6px}
h3{font:600 1rem/1.35 system-ui,sans-serif;margin:22px 0 6px}
p{margin:0 0 14px}
.byline{font:.92rem/1.5 system-ui,sans-serif;color:var(--mut);margin:0 0 4px}
.status{font:.9rem/1.5 system-ui,sans-serif;border-left:3px solid var(--warn);padding:6px 12px;margin:16px 0;background:var(--soft)}
.q{border-left:3px solid var(--acc);margin:20px 0;padding:2px 0 2px 16px;font-size:1.12rem}
.q p{margin:0 0 8px}
.small{font:.88rem/1.5 system-ui,sans-serif;color:var(--mut)}
table{border-collapse:collapse;width:100%;font:.88rem/1.45 system-ui,sans-serif;margin:10px 0 18px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{font-weight:600;border-bottom:2px solid var(--line)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
code,pre,.mono{font:.86rem/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
pre{background:var(--soft);border:1px solid var(--line);padding:10px 12px;overflow-x:auto;margin:10px 0 16px;white-space:pre}
code{background:var(--soft);padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}
pre code{background:none;padding:0}
.tag{display:inline-block;font:600 .72rem/1.4 system-ui,sans-serif;padding:1px 7px;border:1px solid var(--line);border-radius:3px;letter-spacing:.03em;white-space:nowrap}
.t-ok{color:var(--ok);border-color:var(--ok)}.t-bad{color:var(--bad);border-color:var(--bad)}.t-warn{color:var(--warn);border-color:var(--warn)}.t-mut{color:var(--mut)}
figure{margin:20px 0}
figure svg{width:100%;height:auto;display:block}
figcaption{font:.86rem/1.5 system-ui,sans-serif;color:var(--mut);margin-top:6px}
svg text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;fill:var(--fg)}
svg .mut{fill:var(--mut)}
svg .box{fill:var(--soft);stroke:var(--line)}
svg .ln{stroke:var(--mut);fill:none}
.eq{font-family:"Cambria Math","STIX Two Math","Latin Modern Math",Georgia,serif}
ul,ol{padding-left:22px;margin:0 0 14px}li{margin-bottom:5px}
details{margin:8px 0}summary{cursor:pointer;font:500 .92rem system-ui,sans-serif}
footer{border-top:1px solid var(--line);margin-top:48px;padding:18px 0 40px;font:.86rem/1.55 system-ui,sans-serif;color:var(--mut)}
.toc{font:.9rem/1.7 system-ui,sans-serif;margin:8px 0 0}
.toc a{margin-right:14px;white-space:nowrap}
@media(max-width:560px){body{font-size:16px}h1{font-size:1.5rem}.wrap{padding:0 16px}}
@media print{:root{--bg:#fff;--fg:#000;--mut:#333;--line:#bbb;--soft:#f3f3f3;--acc:#000}nav.site,.skip,.noprint{display:none}body{font-size:11pt}a{text-decoration:underline}
a[href^=http]::after{content:" (" attr(href) ")";font-size:.75em;word-break:break-all}h2{break-after:avoid}figure,table,pre{break-inside:avoid}.wrap{max-width:none;padding:0}}
"""

NAV = [('index.html', 'Overview'), ('technical-review.html', 'Technical review'), ('demo.html', 'Demonstration'),
       ('research-record.html', 'Research record'), ('programme-overview.html', 'Earlier programme overview'),
       ('REPO', 'Source')]

def head(title, desc, cur, extra_css=''):
    nav = ''.join(
        ('<a href="https://github.com/TOTOGT/geometry/tree/main/phat">Source</a>' if h == 'REPO' else
         '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == cur else '', t)) for h, t in NAV)
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta name="color-scheme" content="light dark">\n<style>%s%s</style>\n</head>\n<body>\n'
            '<a class="skip" href="#main">Skip to content</a>\n'
            '<nav class="site" aria-label="PHAT site"><div class="wrap">%s</div></nav>\n'
            '<main id="main" class="wrap">\n') % (E(title), E(desc), CSS, extra_css, nav)

FOOT = """
</main>
<footer><div class="wrap">
<p>Pablo Nogueira Grossi, founder and independent researcher, dm3-lab (G6 LLC). Contact: <a href="mailto:g6llc@proton.me?subject=PHAT%20research">g6llc@proton.me</a>. This is independent research. It is not affiliated with, reviewed by or endorsed by the Lean FRO, Mathlib or any other organization. Text of this site and the project documents: CC BY 4.0 unless a file states otherwise.</p>
<p>Page revision: 9 December 2026. Evidence base: remediation commit <a href="https://github.com/TOTOGT/geometry/commit/c8f11877a217f0aaf05cda1e4d0e51c550b37f00"><code>c8f11877</code></a> and the files named on each page.</p>
</div></footer>
</body>
</html>
"""

# ---------------- charts -----------------
import math

def fmt(n):
    return '{:,}'.format(n)

def _scale(v, lo, hi, a, b):
    return a + (math.log10(v) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (b - a)

SQ = ['synthetic squares N=10', 'synthetic squares N=100', 'synthetic squares N=1000', 'synthetic squares N=10000',
      'synthetic squares N=100000 (sizes only, Lean not run)']
SQN = [10, 100, 1000, 10000, 100000]

def total(key, arch):
    return ROWS[key]['sizes'][arch]['total_bytes']

def linechart(series, ylo, yhi, ytitle, title, ymarks, yfmt, refline=None, w=720, h=380):
    L, R, T, Bt = 74, 150, 16, 52
    pw, ph = w - L - R, h - T - Bt
    x = lambda n: _scale(n, 10, 100000, L, L + pw)
    y = lambda v: _scale(v, ylo, yhi, T + ph, T)
    o = ['<svg viewBox="0 0 %d %d" role="img" aria-labelledby="t%s">' % (w, h, zlib.crc32(title.encode()) % 99999),
         '<title id="t%s">%s</title>' % (zlib.crc32(title.encode()) % 99999, E(title))]
    for m in ymarks:
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--line)"/>' % (L, L + pw, y(m), y(m)))
        o.append('<text x="%d" y="%.1f" text-anchor="end" font-size="11" class="mut">%s</text>' % (L - 6, y(m) + 4, yfmt(m)))
    for n in SQN:
        o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="var(--line)"/>' % (x(n), x(n), T + ph, T + ph + 4))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="11" class="mut">%s</text>' % (x(n), T + ph + 18, fmt(n)))
    o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="12">objects in corpus (log scale)</text>' % (L + pw / 2, h - 8))
    o.append('<text transform="translate(14 %.1f) rotate(-90)" text-anchor="middle" font-size="12">%s</text>' % (T + ph / 2, E(ytitle)))
    if refline is not None:
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--mut)" stroke-dasharray="2 3"/>' % (L, L + pw, y(refline), y(refline)))
    for name, col, dash, mk, vals, lab_dy in series:
        pts = ' '.join('%.1f,%.1f' % (x(n), y(v)) for n, v in zip(SQN, vals))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2" %s/>' % (pts, col, ('stroke-dasharray="%s"' % dash) if dash else ''))
        for n, v in zip(SQN, vals):
            cx, cy = x(n), y(v)
            if mk == 'c': o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"/>' % (cx, cy, col))
            elif mk == 's': o.append('<rect x="%.1f" y="%.1f" width="7" height="7" fill="%s"/>' % (cx - 3.5, cy - 3.5, col))
            else: o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (cx, cy - 4.5, cx - 4.2, cy + 3.5, cx + 4.2, cy + 3.5, col))
        o.append('<text x="%.1f" y="%.1f" font-size="12" font-weight="600" fill="%s" style="fill:%s">%s</text>' % (x(SQN[-1]) + 8, y(vals[-1]) + 4 + lab_dy, col, col, E(name)))
    o.append('</svg>')
    return ''.join(o)

def barchart(groups, title, ytitle, ymax, yfmt, w=720, h=300):
    # groups: [(label, [(name,color,val)])]
    L, R, T, Bt = 74, 14, 14, 66
    pw, ph = w - L - R, h - T - Bt
    y = lambda v: T + ph - v / ymax * ph
    o = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, E(title)), '<title>%s</title>' % E(title)]
    step = ymax / 4
    for i in range(5):
        v = step * i
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--line)"/>' % (L, L + pw, y(v), y(v)))
        o.append('<text x="%d" y="%.1f" text-anchor="end" font-size="11" class="mut">%s</text>' % (L - 6, y(v) + 4, yfmt(v)))
    o.append('<text transform="translate(14 %.1f) rotate(-90)" text-anchor="middle" font-size="12">%s</text>' % (T + ph / 2, E(ytitle)))
    gw = pw / len(groups)
    for gi, (lab, bars) in enumerate(groups):
        bw = min(46, gw / (len(bars) + 1))
        x0 = L + gi * gw + (gw - bw * len(bars)) / 2
        for bi, (nm, col, val, pat) in enumerate(bars):
            bx = x0 + bi * bw
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"%s/>' % (bx + 2, y(val), bw - 4, T + ph - y(val), col, (' fill-opacity="%s"' % pat) if pat else ''))
            o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="11" font-weight="600">%s</text>' % (bx + bw / 2, y(val) - 4, yfmt(val)))
            o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="11" class="mut">%s</text>' % (bx + bw / 2, T + ph + 14, E(nm)))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="12">%s</text>' % (L + gi * gw + gw / 2, T + ph + 40, E(lab)))
    o.append('</svg>')
    return ''.join(o)

def chart_bytes():
    A = [total(k, 'A_explicit_lean') for k in SQ]; Bv = [total(k, 'B_optimized_lean') for k in SQ]
    C = [total(k, 'C_manual_phat') for k in SQ]; D = [total(k, 'D_auto_phat') for k in SQ]
    return linechart([('A explicit Lean', 'var(--sA)', '', 'c', A, -8), ('B optimized Lean', 'var(--sB)', '', 's', Bv, 10),
                      ('D automatic PHAT', 'var(--sD)', '6 3', 't', D, -8)],
                     1000, 20000000, 'total bytes, infrastructure counted',
                     'Total bytes against corpus size, four-architecture benchmark, synthetic squares',
                     [1000, 10000, 100000, 1000000, 10000000], lambda v: fmt(int(v)))

def chart_ratio():
    A = [total(k, 'A_explicit_lean') for k in SQ]; Bv = [total(k, 'B_optimized_lean') for k in SQ]; D = [total(k, 'D_auto_phat') for k in SQ]
    return linechart([('PHAT / B', 'var(--sB)', '', 's', [d / b for d, b in zip(D, Bv)], 0),
                      ('PHAT / A', 'var(--sA)', '6 3', 'c', [d / a for d, a in zip(D, A)], 0)],
                     0.1, 100, 'ratio (D automatic PHAT over comparator)',
                     'Size ratio of automatic PHAT to each Lean baseline against corpus size; 1 means equal',
                     [0.1, 1, 10, 100], lambda v: ('%g' % v), refline=1)

def chart_lean():
    r = ROWS['synthetic squares N=10000']['verification']
    t = [r['A_explicit_lean']['wall_s_median'], r['B_optimized_lean']['wall_s_median'], r['C_D_phat_emitted_lean']['wall_s_median']]
    m = [r['A_explicit_lean']['peak_rss_mb'], r['B_optimized_lean']['peak_rss_mb'], r['C_D_phat_emitted_lean']['peak_rss_mb']]
    cols = ['var(--sA)', 'var(--sB)', 'var(--sD)']; nm = ['A', 'B', 'PHAT']
    g1 = barchart([('Lean wall time, seconds (median of 3)', [(n, c, v, '') for n, c, v in zip(nm, cols, t)])], 'Lean elaboration time at 10,000 objects', 'seconds', 60, lambda v: '%g' % round(v, 1), w=350, h=300)
    g2 = barchart([('Peak memory, MB', [(n, c, v, '') for n, c, v in zip(nm, cols, m)])], 'Lean peak memory at 10,000 objects', 'MB', 2400, lambda v: '%d' % round(v), w=350, h=300)
    return g1, g2, t, m

def L(path, text):
    return '<a href="%s%s">%s</a>' % (GH, path, text)
def R(run, text=None):
    return '<a href="%s%s">%s</a>' % (GHR, run, text or ('run ' + run))
