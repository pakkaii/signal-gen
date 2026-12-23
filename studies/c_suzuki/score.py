"""Suzuki group revenue. Form, side forms and bars: frozen_choices.json."""
import io, json, pathlib, re, sys, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
Q = pd.Period; q0 = lambda fy, k: Q(f'{fy}Q2', 'Q') + (k - 1)
OLD = 'as_first_run' in sys.argv      # the first runs started at 2018Q2, because the split for 2015 to 2017 had been missed
S = pd.read_csv(H / 'data/split_ytd.csv'); S = S[S.fy >= (2017 if OLD else 2014)]; S = S[S.side == 'now']; C = ['japan', 'asia', 'europe', 'other_overseas', 'cars_total', 'group_total']
D = pd.read_csv(H / 'results_dates.csv').set_index('quarter').date; rows = {}
for fy, g in S.groupby('fy'):
    g = g.set_index('q')[C]
    for k in range(1, 5):
        if k in g.index and (k == 1 or k - 1 in g.index): rows[q0(fy, k)] = g.loc[k] - (0 if k == 1 else g.loc[k - 1])
R = pd.DataFrame(rows).T.sort_index(); R['actual'] = R.group_total.round(1); R['rest'] = R.group_total - R.cars_total; R['results_date'] = pd.to_datetime([D[str(q)] for q in R.index])
U = pd.read_csv(H / 'data/units.csv', index_col=0); U.index = pd.PeriodIndex(U.index, freq='M'); U = U.dropna(); g = U.groupby(U.index.asfreq('Q')); U = g.sum()[g.size() == 3]; U['world'] = U.overseas_prod + U.export_Total
E = pd.read_csv(io.BytesIO(zipfile.ZipFile(H / 'data/eurofxref-hist.zip').read('eurofxref-hist.csv')), na_values='N/A'); E.index = pd.to_datetime(E.Date)
X = pd.DataFrame(dict(inr=E.JPY / E.INR, eur=E.JPY, usd=E.JPY / E.USD)).dropna(); X = X.groupby(X.index.to_period('Q')).mean()
N = {}
for n in json.load(open(H / 'data/notices.json', encoding='utf-8')):
    d = pd.Timestamp(n['notice'])
    if d.month in (1, 4, 7, 10): N[(d.to_period('M') - 1).asfreq('Q')] = min(d, N.get((d.to_period('M') - 1).asfreq('Q'), d))
GU = pd.read_csv(H / 'data/guidance.csv').set_index('fy').full_year_forecast; Y9 = S[S.q == 3].set_index('fy').group_total; Y3 = S[S.q == 1].set_index('fy').group_total
HALF = {} if OLD else {2016: 1500., 2017: 1600.}                           # first-half forecasts, printed in May 2016 and May 2017 (none printed from 2018 on)
P = []
for q in R.index:
    fd = N.get(q); p, y = q - 1, q - 4
    if fd is None or p not in U.index or p not in R.index or y not in R.index or pd.isna(R.japan[p]) or pd.isna(R.rest[y]) or R.results_date[p] > fd or R.results_date[y] > fd: continue
    val = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else np.nan
    a, u, u1, x = R.loc[p], U.loc[q], U.loc[p], X.loc[q] / X.loc[p]; w = u.world / u1.world; j = a.japan * u.sales_Japan / u1.sales_Japan; r = R.rest[y]
    ov = lambda ua, fx: a.asia * ua * (x.inr if fx else 1) + a.europe * w * (x.eur if fx else 1) + a.other_overseas * w * (x.usd if fx else 1)
    fy = q.year - 1
    P.append(dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.actual[q], form=j + ov(w, 1) + r, no_currency=j + ov(w, 0) + r, india_only=j + ov(u.prod_India / u1.prod_India, 1) + r if u1.prod_India else np.nan,
                  no_split=a.group_total * (u.sales_Japan + u.world) / (u1.sales_Japan + u1.world), rest_last_quarter=j + ov(w, 1) + a.rest, S_guid=GU[fy] - Y9[fy] if q.quarter == 1 and fy in GU.index and fy in Y9.index else HALF[q.year] - Y3[q.year] if q.quarter == 3 and q.year in HALF else np.nan, **T.simple(val, q)))
P = pd.DataFrame(P); seen = [str(k) for k in pd.period_range('2024Q2', '2026Q3', freq='Q')]; out = lambda P: ~P.quarter.str[:4].astype(int).between(2020, 2023)
IF = '2024Q2'
T.report(P, ['no_currency', 'india_only', 'no_split', 'rest_last_quarter'], seen, {f'outside, without {IF} (IFRS)': lambda P: out(P) & (P.quarter != IF), '2016Q2-2019Q4': lambda P: P.quarter < '2020', '2024 on': lambda P: P.quarter >= '2024'}, H / 'data' if OLD else H)
