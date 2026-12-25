"""Downloads results presentations, commentaries and announcements for each half-year. Before the rules are fixed they are only read with the digits hidden (to_text.py). Local only."""
import re, html, sys
from net import fetch, DATA
rows = []
for k, page in (('H1', 'interim-results-and-reports'), ('H2', 'annual-results-and-reports')):
    t = open(DATA / (page + '.html'), encoding='utf-8').read()
    for u in dict.fromkeys(html.unescape(x) for x in re.findall(r'<a[^>]*href="([^"]+\.pdf)[^"]*"', t)):
        if u.startswith('/'): u = 'https://www.meridianenergy.co.nz' + u
        y = re.search(r'/(20\d\d)/', u); f = u.split('/')[-1].lower()
        if not y or 'roadshow' in f or 'transcript' in f: continue
        kind = ('pres' if 'presentation' in f else 'comm' if 'commentary' in f else 'media' if re.search(r'media|nzx-release|half-yearly-results-announcement|annual-results-announcement|full-year-financial|^1\.', f)
                else 'further' if 'further-nzx' in f else 'rep12' if y[1] <= '2018' and re.search(r'interim-results?-report|interim-report|half-yearly-report|annual-results-financial', f) else
                'fs' if k == 'H1' and 'financial-statements' in f else None)
        n = f'{k}_{y[1]}_{kind}'
        if kind: rows.append((n + ('b' if n in dict(rows) else ''), u))
if '--list' in sys.argv: print(len(rows)); print('\n'.join(n + '  ' + u.split('/')[-1] for n, u in rows)); raise SystemExit
only = [a for a in sys.argv[1:] if a[0] == 'H']      # a few names: just those
for n, u in sorted(rows, key=lambda r: ('pres' not in r[0], 'comm' not in r[0], r[0])):
    if only and n not in only: continue
    s, h, b = fetch(u, DATA / 'results' / (n + '.pdf')); print(n, s, len(b), flush=True)
    if s in (401, 403, 418, 429): raise SystemExit('refused: stopping')
