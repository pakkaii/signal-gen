"""data/kn.csv (local only): Kuehne+Nagel's sea freight gross profit, CHF million, single quarters from year-to-date prints. Accounts where attached (segment table), else the table in the release itself."""
import csv, datetime as dt, html, pathlib, re
import pypdfium2
D = pathlib.Path(__file__).resolve().parent / 'data'; num = lambda s: float(s.replace(',', '').replace('.', ''))
date = {}
for l in open(D / 'kn_log.txt', encoding='utf-8'):
    m = re.match(r'(20\d\dQ\d) 200 (\d+) (\w+) (20\d\d)', l)
    if m: date[m[1]] = dt.datetime.strptime(f'{m[2]} {m[3]} {m[4]}', '%d %B %Y').date().isoformat()
Y = {}                                      # quarter: year to date, same a year ago
for q in date:
    if q < '2015Q4': continue
    f = D / f'kn/{q}fy.pdf'; f = f if f.exists() else D / f'kn/{q}.pdf'; got = None
    if f.exists() and q != '2020Q4':
        for p in pypdfium2.PdfDocument(f):
            t = p.get_textpage().get_text_range(); m = re.search(r'^Gross profit ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)', t, re.M)
            if m and re.search(r'Total Group\s+Sea ?(freight|\s*Logistics)', t): got = num(m[3]), num(m[4]); break
    t = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', html.unescape((D / f'kn/{q}.html').read_text('utf-8', errors='replace')), flags=re.S)))
    g = re.findall(r'(?:Seafreight|Sea Logistics)(?: \*)?(?: CHF mill?(?:ion|\.)).{0,160}?Gross profit ([\d.,]+) ([\d.,]+)', t); rel = (num(g[0][0]), num(g[0][1])) if g else None
    if got and rel and got != rel: print('release and accounts differ', q, got, rel)
    Y[q] = got or rel; print(q, date[q], Y[q], 'accounts' if got else 'release', 'both agree' if got and rel else '')
out = []; first = {q: v[0] for q, v in Y.items() if v}
for q, v in Y.items():
    y, n = int(q[:4]), int(q[5]); pq = f'{y}Q{n - 1}'; gp = None
    if v: gp = v[0] if n == 1 else v[0] - first[pq] if pq in first else None
    o = first.get(f'{y - 1}Q{n}'); r = v[1] / o if v and o else 1
    if r != 1: print('last year reprinted differently', q, v[1], o, round(r, 4))
    out.append([q, date[q], gp if gp is not None else '', '', round(r, 6) if abs(r - 1) > .01 else ''])
with open(D / 'kn.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow(['quarter', 'date', 'gp', 'bought', 'restate']); w.writerows(out)
