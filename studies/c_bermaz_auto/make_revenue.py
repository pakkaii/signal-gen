"""Group revenue by quarter (RM thousand) as first printed in the company's reports, read from data/reports. Writes revenue.csv.
how: own = the quarter's own report; next = the year-ago column a year later; derived = by subtraction. Checks: own quarters add up to the year to date."""
import pathlib, re, subprocess, pandas as pd
H = pathlib.Path(__file__).resolve().parent; NUM = r'\d{1,3}(?:,\d{3})+'; MON = {'mar': 3, 'jun': 6, 'sep': 9, 'dec': 12}
def text(f, m): return subprocess.run(['pdftotext', m, '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf8', 'replace')
n = lambda s: int(s.replace(',', ''))
REP, SEG = {}, {}
for f in sorted((H / 'data/reports').glob('*.pdf')):
    if 'Amended' in f.stem: continue
    if f.stem == 'BAuto31jan2014': fy, k = 2014, 3
    else: k, fy = map(int, re.search(r'Qtr(\d)_(\d{4})', f.stem).groups())
    q = str(pd.Period(f'{fy}-04', 'M') - 3 * (4 - k)); L = text(f, '-layout').splitlines()
    end = pd.Period(q, 'M').end_time; i = next(i for i, l in enumerate(L) if re.match(r'\s*GROUP REVENUE', l)); hd = re.search(r'(\d\d)/0?(\d{1,2})/(\d{4})', ' '.join(L[max(0, i - 16):i])); ok = hd and tuple(map(int, hd.groups())) == (end.day, end.month, end.year)
    if not ok: print('CHECK column head', f.stem, q, hd and hd[0])
    v = [n(x) for x in re.findall(NUM, L[i])]
    if k == 1: cur, yago, ytd = v[0], v[1], v[0]
    elif len(v) == 4: cur, yago, ytd = v[0], v[1], v[2]
    else:      # April reports whose single-quarter figures stand on a line of their own above
        w = next(x for x in ([n(y) for y in re.findall(NUM, l)] for l in reversed(L[i - 8:i])) if len(x) == 2); cur, yago, ytd = w[0], w[1], v[0]
    d = re.search(r'(\d{1,2})\s+(March|June|September|December)\s+(20\d\d)', '\n'.join(L[:16])); pd_ = pd.Timestamp(int(d[3]), MON[d[2][:3].lower()], int(d[1])); assert 30 < (pd_ - end).days < 62, (f.stem, pd_)
    REP[q] = dict(cur=cur, yago=yago, ytd=ytd, date=pd_, src=f.name, k=k)
    s = re.search(r'Segment information for the financial.*?Malaysia\s+(' + NUM + r')\s+Philippines\s+(' + NUM + r')\s+(?:Total revenue\s+)?(' + NUM + ')', text(f, '-raw'), re.S)
    if s and n(s[1]) + n(s[2]) == ytd == n(s[3]): SEG[q] = (n(s[1]), n(s[2]))
    else: print('no segment split read:', f.stem, s and s.groups())
Q = [str(p) for p in pd.period_range('2013-01', '2026-10', freq='3M')]; Q = [q[:7] for q in Q]; R = []
prev = lambda q, k=1: str(pd.Period(q, 'M') - 3 * k)
usual = {1: (3, 16), 4: (6, 18), 7: (9, 13), 10: (12, 13)}      # latest day seen in each season, for reports no longer on the site
for q in Q:
    p = pd.Period(q, 'M'); nx = prev(q, -4)
    if q in REP: r = dict(actual=REP[q]['cur'], print_date=REP[q]['date'].date(), how='own', source=REP[q]['src'])
    elif nx in REP:
        r = dict(actual=REP[nx]['yago'], print_date=REP[nx]['date'].date(), how='next', source=REP[nx]['src'])
        if q >= '2016-01': r.update(print_date=pd.Timestamp(p.year + 0, *usual[p.month]).date(), how='next, date assumed (own report 404)')
    r['quarter'] = q; k = {7: 1, 10: 2, 1: 3, 4: 4}[p.month]
    if q in SEG and (k == 1 or prev(q) in SEG):
        a = SEG[q]; b = (0, 0) if k == 1 else SEG[prev(q)]; r.update(malaysia=a[0] - b[0], philippines=a[1] - b[1])
        if abs(r['malaysia'] + r['philippines'] - r['actual']) > 5: print('segments do not add up', q, r)
    if q in REP and k > 1 and all(prev(q, j) in REP for j in range(1, k)): s = sum(REP[prev(q, j)]['cur'] for j in range(k)); print(q, 'year to date', REP[q]['ytd'], 'sum of quarters', s, '' if s == REP[q]['ytd'] else 'DIFFERS')
    R.append(r)
R = pd.DataFrame(R)[['quarter', 'actual', 'print_date', 'malaysia', 'philippines', 'how', 'source']]; R.to_csv(H / 'revenue.csv', index=False)
print(R.to_string()); D = pd.Series({q: REP[prev(q, -4)]['yago'] - REP[q]['cur'] for q in REP if prev(q, -4) in REP}); print('later restated year-ago figures (difference):', D[D != 0].to_dict())
print('days to print:', sorted(set((r['date'] - pd.Period(q, 'M').end_time).days for q, r in REP.items())))
