#!/usr/bin/env python3
"""
euler_companion.py -- links between the opus and the review volume "Euler 1747, Illustrated".
Set 2026-12-02 on Pablo's request ("cross ref the euler illustrated book into the book7 euler
book and chapters that it connects to in the opus; living mathematics").

Reads docs/euler-companion.tsv (opus page, companion pages, one-sentence note) and writes, idempotently:

  1. on each listed opus page, a box between <!--po-companion--> and <!--/po-companion-->,
     placed just before the generated "Across the series" box (<!--po-related-->), or before
     <footer> / </body> when the page has neither;
  2. euler-illustrated/opus_links.html, the reverse table.

Generated, never hand-edited (R8, R25): change the TSV and re-run. This is separate from
tools/crossref.py on purpose: that tool rewrites every chapter's box and was already stale on 111
pages when this was written, so running it would have changed pages this request did not touch.

    python3 tools/euler_companion.py            check; exit 1 if any box or the hub page is stale
    python3 tools/euler_companion.py --write    write them

Standard library only.
"""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, 'docs', 'euler-companion.tsv')
VOL = 'euler-illustrated'
BEGIN, END = '<!--po-companion-->', '<!--/po-companion-->'
BLOCK = re.compile(re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n?', re.S)
STYLE = ('max-width:860px;margin:2.2rem auto 1.4rem;padding:1rem 1.25rem;border:1px solid rgba(128,128,128,.35);'
         'border-left:3px solid rgba(10,186,181,.8);border-radius:0 6px 6px 0;background:rgba(128,128,128,.06);'
         'font-family:ui-monospace,Menlo,monospace;font-size:.8rem;line-height:1.6')
LINK = 'color:inherit;text-decoration:underline;text-underline-offset:2px'

def rows():
    out = []
    for line in open(TSV, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        page, comp, note = (line.split('\t') + ['', ''])[:3]
        pairs = [tuple(x.strip().split('|', 1)) for x in comp.split(' ; ') if x.strip()]
        out.append((page.strip(), pairs, note.strip()))
    return out

def title_of(rel):
    s = open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read()
    m = re.search(r'<title[^>]*>(.*?)</title>', s, re.S | re.I)
    t = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else rel
    t = re.sub(r'\s*[·|—–-]+\s*(Principia Orthogona|Book \w+|Vol \w+|G7|Scientist Gallery|Book 7: Scientist Gallery).*$', '', t)
    return re.sub(r'\s+', ' ', t).strip() or rel

def box(page, pairs, note):
    up = '../' * page.count('/')
    lis = ''.join('<li style="margin:.2rem 0"><a href="%s%s/%s" style="%s">%s</a></li>'
                  % (up, VOL, f, LINK, html.escape(l)) for f, l in pairs)
    return (BEGIN + '<aside class="po-companion" style="' + STYLE + '"><div style="font-size:.72em;letter-spacing:.16em;'
            'text-transform:uppercase;opacity:.85">Companion volume &middot; Euler 1747, Illustrated</div>'
            '<p style="margin:.5rem 0">' + html.escape(note) + '</p><ul style="margin:0 0 0 1.1rem;padding:0">' + lis +
            '</ul><div style="margin-top:.5rem;font-size:.85em;opacity:.8">A review draft, candidate, not peer reviewed; '
            'formal certification pending. <a href="' + up + VOL + '/opus_links.html" style="' + LINK +
            '">All opus links</a></div></aside>' + END + '\n')

def place(src, b):
    src = BLOCK.sub('', src)
    for anchor in ('<!--po-related-->', '<footer', '</body>'):
        i = src.find(anchor)
        if i >= 0:
            return src[:i] + b + src[i:]
    raise SystemExit('no anchor')

def hub():
    head_src = open(os.path.join(ROOT, VOL, 'appA.html'), encoding='utf-8').read()
    head = head_src[:head_src.find('<main')]
    head = re.sub(r'<title>.*?</title>', '<title>Opus links</title>', head, flags=re.S)
    foot = head_src[head_src.find('<footer>'):head_src.find('</footer>') + 9]
    body = ('<div class="kick">Principia Orthogona · Book VII · Euler edition · opus links</div>\n<h1>Opus Links</h1>\n'
            '<p>Where this review volume meets the rest of the opus, and what each meeting does and does not mean. Each opus page listed '
            'carries a matching box pointing back here. <b>The Living Mathematics track</b> (Book IV, chapters 29 and 30, labelled GS-2 and GS-3) '
            'is marked below. A connection means shared subject matter and, where stated, a shared object; it never means that a result in one '
            'transfers to the other, and nothing here upgrades the status of the classical manuscript or of the Lean chain.</p>'
            '<table><thead><tr><th>Opus page</th><th>Companion pages</th><th>What connects</th></tr></thead><tbody>')
    for page, pairs, note in rows():
        lk = '; '.join('<a href="%s">%s</a>' % (f, html.escape(l)) for f, l in pairs)
        body += '<tr><td><a href="../%s">%s</a><br><span class="small">%s</span></td><td>%s</td><td>%s</td></tr>' % (
            page, html.escape(title_of(page)), page, lk, html.escape(note))
    body += '</tbody></table>\n' + foot
    return head + '<main>' + body + '\n</main></body></html>\n'

def main(write):
    stale = []
    for page, pairs, note in rows():
        p = os.path.join(ROOT, page)
        src = open(p, encoding='utf-8').read()
        new = place(src, box(page, pairs, note))
        if new != src:
            stale.append(page)
            if write:
                open(p, 'w', encoding='utf-8').write(new)
    hp = os.path.join(ROOT, VOL, 'opus_links.html')
    h = hub()
    if not os.path.exists(hp) or open(hp, encoding='utf-8').read() != h:
        stale.append(VOL + '/opus_links.html')
        if write:
            open(hp, 'w', encoding='utf-8').write(h)
    print(('wrote' if write else 'stale') + ': ' + (', '.join(stale) if stale else 'none'))
    return 0 if (write or not stale) else 1

if __name__ == '__main__':
    sys.exit(main('--write' in sys.argv))
