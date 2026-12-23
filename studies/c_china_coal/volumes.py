"""Year-to-date sales volumes by product from every monthly announcement -> volumes.csv.
Shenhua: by row label. China Coal: by row order (the labels are split over lines), order checked layout by layout.
Units: million tonnes, billion kWh, thousand tonnes (Shenhua polymers); 10,000 tonnes (China Coal)."""
import csv, re, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
d = pd.read_csv(H / 'data/monthly_rows.csv').sort_values(['company', 'date', 'file', 'row'])
# two announcements where the page reader took the month figure alone; read by eye from the PDF text (month, year to date)
FIX = {'20181011_ltn': dict(coal_total=(1293, 11438), own=(640, 5377), pe=(6.4, 54.5), pp=(6.4, 54.8), urea=(21.2, 154.7), methanol=(2.0, 5.1)),
       '20190715_ltn': dict(coal_total=(1931, 10323), own=(988, 5058), pe=(8.5, 38.0), pp=(6.0, 34.8), urea=(19.1, 128.6), methanol=(5.6, 37.8))}
MONTH_ONLY = {'20110419_ltn20110419763.pdf'}    # prints March 2011 and March 2010 only, no year-to-date
j = (d.n == 7) & (d.month == 10)                                                             # '10 thousand' read as a number: drop the 10
d.loc[j, ['month', 'ytd', 'month_py']] = d.loc[j, ['ytd', 'month_py', 'ytd_py']].values
O = []; warn = []
def period(date):
    t = pd.Timestamp(date); p = (t.to_period('M') - 1); return p
for (c, f, dt), g in d.groupby(['company', 'file', 'date']):
    if f in MONTH_ONLY: continue
    p = period(dt); L = [str(x).lower() for x in g.label]; R = g.to_dict('records'); out = {}
    def put(k, r):                                                      # December notices of 2009-2011 print the year first, then the month
        a, b = r['month'], r['ytd']; out[k] = (b, a) if b == b and a > b and p.month == 12 else (a, b)
    if c == 'shenhua':
        for l, r in zip(L, R):
            if r['n'] == 3: r = dict(r, ytd=float('nan'))                    # month, same month a year earlier, change: no year-to-date
            k = re.sub('[^a-z]', '', l)
            for key, pat in (('coal', r'^(coalsales|commercialcoalsales)million'), ('power', r'totalpoweroutputdispatch'), ('pe', r'^polyethylenesales'), ('pp', r'^polypropylenesales'), ('polyolefin', r'^polyolefinsales')):
                if re.search(pat, k) and key not in out: put(key, r)
    else:
        fx = next((v for k, v in FIX.items() if f.startswith(k)), None)
        if fx: out = dict(fx)
        else:
            i = next((i for i, l in enumerate(L) if 'sales' in l and 'domestic' not in l), None)
            if i is None: warn.append((f, 'no sales row')); continue
            put('coal_total', R[i]); rest = R[i + 1:]; rl = L[i + 1:]
            if dt < '2010-02-01': out['own'] = tuple(R[i + 2][k] + next(r for l, r in zip(rl, rest) if 'export' in l and 'self' in l)[k] for k in ('month', 'ytd'))
            elif dt < '2014-10-01': out['own'] = tuple(rest[0][k] + rest[1][k] for k in ('month', 'ytd'))
            else:
                put('own', rest[0]); chem = rest[1:]; cl = rl[1:]
                keep = [(l, r) for l, r in zip(cl, chem) if not re.search(r'trial|self|of which|purchas|external|equipment|production value|coal mining|rmb', l)]
                if dt < '2015-04-01': pass                                 # coke first; polymers not printed; urea and methanol labelled
                if dt < '2015-04-01':
                    for l, r in keep:
                        if 'sales' in l and 'urea' in l: put('urea', r)
                        if 'sales' in l and 'methanol' in l: put('methanol', r)
                else:
                    v = [r for l, r in keep]
                    if any('polyeth' in l for l, _ in keep) or dt >= '2018-10-01':
                        if any('polyeth' in l and 'sales' in l for l, _ in keep) or dt >= '2018-10-01': put('pe', v[1]); put('pp', v[3]); v = v[4:]
                        else: v = v[2:]                                  # August 2015: polymers have a production row only
                    put('urea', v[1]); put('methanol', v[3])
    for k, (m, y) in out.items(): O.append([c, f, dt, str(p), k, m, y])
V = pd.DataFrame(O, columns='company file date month product month_volume ytd_volume'.split())
# year to date must equal month in January, and rise from month to month
V.to_csv(H / 'volumes.csv', index=False); print(len(V)); print(V.groupby(['company', 'product']).month.agg(['count', 'min', 'max'])); print(warn)
for (c, k), g in V.groupby(['company', 'product']):
    g = g.sort_values('month'); y = g.month.str[:4]; bad = g[(y == y.shift()) & (g.ytd_volume < g.ytd_volume.shift())]
    for r in bad.itertuples(): print('FALLS', c, k, r.month, r.ytd_volume)
E = {m for y in range(2009, 2027) for m in (f'{y}-03', f'{y}-06', f'{y}-09', f'{y}-12')}
for c in ('shenhua', 'chinacoal'): print(c, 'missing quarter ends', sorted(e for e in E - set(V[V.company == c].month) if e < '2026-10'))
