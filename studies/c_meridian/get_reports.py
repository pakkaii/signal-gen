"""Downloads the monthly (and older quarterly) operating reports listed on the company's reports page, December and June first.
One request at a time, 10 seconds apart (net.py). Files stay local: the site's terms allow one copy for private use."""
import re, html, pathlib, csv
from net import fetch, DATA
t = open(DATA / 'operating-reports.html', encoding='utf-8').read()
L = list(dict.fromkeys(html.unescape(x) for x in re.findall(r'<a[^>]*href="([^"]+\.pdf[^"]*)"', t)))
L = [('https://www.meridianenergy.co.nz' + x if x.startswith('/') else x) for x in L]
M = 'january february march april may june july august september october november december'.split()
def name(u):
    f = u.split('/')[-1].lower(); fy = re.search(r'/(?:FY)?(\d{2,4})/', u); fy = fy and int(fy[1][-2:])
    m = next(i for i, x in enumerate(M, 1) if x in f)
    y = re.search(r'20(\d\d)', f); y = int(y[1]) if y else None
    if 'Quarterly-reports' in u: return f'q_{y:02d}{m:02d}'
    if y is None:
        y = (fy if m <= 6 else fy - 1) if '/FY' in u else fy
        if f.startswith('april-17'): y = 17
    if 'January-2018' in u and '/2018/' in u: y = 18
    return f'm_{y:02d}{m:02d}' + ('_amended' if 'amended' in f else '')
rows = [(name(u), u) for u in L]
with open(DATA / 'reports_list.csv', 'w', newline='', encoding='utf-8') as h: csv.writer(h).writerows(rows)
if __name__ == '__main__':
    import sys
    if '--list' in sys.argv: print(len(rows), sorted(n for n, _ in rows)); raise SystemExit
    for n, u in sorted(rows, key=lambda r: (r[0][4:6] not in ('12', '06'), r[0])):
        s, h, b = fetch(u, DATA / 'mor' / (n + '.pdf'))
        print(n, s, len(b), flush=True)
        if s in (401, 403, 418, 429): raise SystemExit('refused: stopping')
