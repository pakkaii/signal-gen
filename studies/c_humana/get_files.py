"""Downloads CMS month pages and the zip each one links: enrolment by plan (every month from 2014-10) (they name the parent organisation).
Pages without '?' only, as cms.gov/robots.txt asks. Stops on any refusal."""
import csv, re, sys, html, pathlib
from net import fetch, DATA
rows = [r for r in csv.DictReader(open(DATA / 'month_pages.csv')) if r['month'] >= '2014-10' and r['family'] == 'plan']
rows.sort(key=lambda r: r['month'], reverse=True); bad = []
for i, r in enumerate(rows):
    base = f"{r['family']}_{r['month']}"; n = sum(1 for x in rows[:i] if (x['family'], x['month']) == (r['family'], r['month']))
    base += f'_{n}' if n else ''
    s, h, b = fetch('https://www.cms.gov' + r['page'], DATA / 'pages' / f'{base}.html')
    if s in (401, 403, 429): sys.exit(f'refused {s} {r}')
    if s != 200: bad.append((base, s)); continue
    z = [html.unescape(x) for x in re.findall(r'href="([^"?]*\.zip)"', b.decode('utf-8', 'replace'), re.I)]
    if len(z) != 1: print(base, 'zips:', z, flush=True)
    for j, u in enumerate(z):
        s, h, _ = fetch(u if u.startswith('http') else 'https://www.cms.gov' + u, DATA / 'zips' / f"{base}{f'_{j}' if j else ''}.zip")
        if s in (401, 403, 429): sys.exit(f'refused {s} {u}')
        if s != 200: bad.append((base, u, s))
print('done', len(rows), 'bad', bad)
