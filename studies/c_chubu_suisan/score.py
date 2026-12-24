"""Chubu Suisan net sales from the City of Nagoya's fish sales by wholesaler. Forms and bars: frozen_choices.json.
Written before any company figure or city count was read. Run: score.py [--day35]
Needs printed.csv (every printed company figure with its date), dates.csv (forecast and results dates) and data/city_yen.csv (local only)."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
T.S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_shape']
nan = np.nan; Q = pd.Period; D35 = '--day35' in sys.argv; OUT = H / ('out_day35' if D35 else 'out'); OUT.mkdir(exist_ok=True)
NEW = Q('2021Q2', 'Q')      # first quarter on the new sales rule
# printed.csv: fy (year in which the financial year ends), span (3, 6, 9, 12 months), item, date, value, source
#   item: sales (year to date), old_basis (year to date on the old rule), forecast (company's sales forecast for that span), forecast_growth (% printed beside it)
D = pd.read_csv(H / 'printed.csv', parse_dates=['date']); assert D.item.isin(['sales', 'old_basis', 'forecast', 'forecast_growth']).all() and D.span.isin([3, 6, 9, 12]).all()
def newest(fy, span, fd, item='sales'):
    d = D[(D.fy == fy) & (D.span == span) & (D['item'] == item) & (D.date <= fd)]
    return float(d.sort_values('date', kind='stable').value.iloc[-1]) if len(d) else nan
def place(q): return (q.year, 12) if q.quarter == 1 else (q.year + 1, 3 * (q.quarter - 1))      # calendar quarter -> financial year, months to date
def raw(q, fd):
    fy, s = place(q); a = newest(fy, s, fd); return a if s == 3 else a - newest(fy, s - 3, fd)
def first(q):
    """First printed value and its date."""
    fy, s = place(q); d = D[(D.fy == fy) & (D.span == s) & (D['item'] == 'sales')].sort_values('date', kind='stable').iloc[0]
    return float(d.value) - (0 if s == 3 else newest(fy, s - 3, d.date)), d.date
def basis(fd):
    """New-basis sales per yen of old-basis sales, as public on fd."""
    d = D[(D.fy == 2022) & (D['item'] == 'old_basis') & (D.date <= fd)].sort_values('date')
    if len(d): r = d.iloc[-1]; return newest(2022, r.span, r.date) / float(r.value)
    f, g, y = newest(2022, 12, fd, 'forecast'), newest(2022, 12, fd, 'forecast_growth'), newest(2021, 12, fd)
    b = f / (1 + g / 100) / y; return b if np.isfinite(b) else 1.0
C = pd.read_csv(H / 'data/city_yen.csv'); C.index = pd.PeriodIndex(C.month, freq='M'); assert C.index.is_unique and C.yen.gt(0).all()
g = C.groupby(C.index.asfreq('Q')).yen; V = g.sum()[g.size() == 3] / 1e6
X = pd.read_csv(H / 'dates.csv', parse_dates=['forecast_date', 'results_date']).set_index('quarter')      # results_date: first document that gives the figure (frozen_choices.json)
rows = []; ratio = {}
for p in pd.period_range('2015Q4', '2026Q3', freq='Q'):
    end = p.end_time.normalize(); fd = end + pd.Timedelta(days=35) if D35 else X.forecast_date[str(p)]; act, day = first(p); assert X.results_date[str(p)] <= day, p
    b = basis(fd) if p >= NEW else 1.0
    r = lambda k: raw(k, fd) * (b if p >= NEW and k < NEW else 1.0)
    a = lambda k: r(k) / V[k]
    fy, s = place(p); year = newest(fy, 12, fd, 'forecast'); half = newest(fy, 6, fd, 'forecast'); done = newest(fy, s - 3, fd) if s > 3 else nan
    last4 = [p - i for i in (1, 2, 3, 4)]; lastyear = [p - 4 - (s // 3 - 1) + i for i in range(4)]      # the four quarters of last financial year
    rows.append(dict(quarter=str(p), results_date=X.results_date[str(p)], forecast_date=fd, actual=act, form=V[p] * a(p - 4), F_last=V[p] * a(p - 1),
                     F_four=V[p] * sum(map(r, last4)) / sum(V[k] for k in last4), F_drift=V[p] * a(p - 4) * a(p - 1) / a(p - 5), **T.simple(r, p),
                     S_shape=year * r(p - 4) / sum(map(r, lastyear)), S_guid=year - done if s == 12 else half - done if s == 6 else nan))
    ratio[str(p)] = act / V[p]
P = pd.DataFrame(rows); need = ['form', 'F_last', 'F_four', 'F_drift', 'actual'] + T.S; bad = P[P[need].isna().any(axis=1)]
print('quarters with a missing forecast:', bad.quarter.tolist()); assert P[['form', 'actual']].notna().all().all()
inv = ['2023Q4', '2024Q1']
P, HARD = T.report(P, ['F_last', 'F_four', 'F_drift'], ['2023Q2', '2024Q2', '2025Q1', '2026Q2'],
                   {'before 2020': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024', 'outside, no 2024 inquiry': lambda d: d.out & ~d.quarter.isin(inv)}, OUT)
o = P[P.out]; allm = {s: round(float(T.miss(o, s).mean()), 2) for s in ['form', 'F_last', 'F_four', 'F_drift'] + T.S}
print('\naverage miss on all scored quarters outside 2020-23:', allm); print('median miss there:', {s: round(float(T.miss(o, s).median()), 2) for s in ['form', HARD]})
h = min(T.S, key=allm.get)
if h != HARD: print('hindsight hardest there:', h, 'form won', int((T.miss(o, 'form') < T.miss(o, h)).sum()), 'of', len(o), '; last 8:', int((T.miss(P[P.last8], 'form') < T.miss(P[P.last8], h)).sum()))
ch = (P.actual / P.S_yearago - 1) * 100; print('usual size of the yearly change, outside 2020-23: mean', round(ch[P.out].abs().mean(), 2), 'median', round(ch[P.out].abs().median(), 2))
fc = (P.form / P.S_yearago - 1) * 100; print('right direction against a year ago, outside:', int((np.sign(ch) == np.sign(fc))[P.out].sum()), 'of', int(P.out.sum()))
e = (P.form / P.actual - 1) * 100; print('forecast too high, outside:', int((e[P.out] > 0).sum()), 'of', int(P.out.sum()), '; last 8:', int((e[P.last8] > 0).sum()))
R = pd.Series(ratio); print('\ncompany sales per yen of city count:'); print(R.groupby(R.index.str[:4]).mean().round(3).to_string())
yr = (R / R.shift(4) - 1).abs() * 100; print('usual yearly move of that ratio (%), by year:'); print(yr.groupby(yr.index.str[:4]).mean().round(2).to_string())
