"""Cross-Harbour, half-year course fees. Rules: frozen_choices.json. Written before any figure was read.
Inputs: revenue.csv (half, results_date, actual), tests.csv (vintage, month, parts, units), licences.csv (month, new), months_used.csv (half, vintage, last_month, public)."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T                      # its report() only needs a label starting with the year; the simple forecasts for half-years are below
nan = np.nan; OUT = H / 'out'; OUT.mkdir(exist_ok=True)
hn = lambda s: int(s[:4]) * 2 + int(s[5]) - 1; hs = lambda n: f'{n // 2}H{n % 2 + 1}'
R = pd.read_csv(H / 'revenue.csv', parse_dates=['results_date']); R.index = R.half.map(hn); assert R.index.is_unique and (R.actual > 0).all()
X = pd.read_csv(H / 'tests.csv', dtype={'vintage': str, 'month': str}); M = pd.read_csv(H / 'months_used.csv', dtype={'vintage': str, 'last_month': str}, parse_dates=['public']); M.index = M.half.map(hn)
L = pd.read_csv(H / 'licences.csv', dtype={'month': str}).set_index('month')['new']
months = lambda n, k=6: [f'{n // 2}{m:02}' for m in range(1 + 6 * (n % 2), 1 + 6 * (n % 2) + k)]
rows = []
for p in range(hn('2014H1'), hn('2026H1') + 1):
    m = M.loc[p]; rd = R.results_date[p]; assert m.public < rd, hs(p)
    v = X[X.vintage == m.vintage].set_index('month'); assert v.index.is_unique
    k = int(m.last_month[4:]) - 6 * (p % 2); assert 1 <= k <= 6 and (p % 2 or k <= 5)
    r = lambda n: float(R.actual[n]) if n in R.index and R.results_date[n] <= m.public else nan
    def t(c, n, k=6): s = v[c].reindex(months(n, k)); return s.sum() if s.notna().all() else nan
    def hat(c): return t(c, p, k) * t(c, p - 2) / t(c, p - 2, k)
    lv = lambda n: r(n) / t('parts', n)
    lic = lambda n: L.reindex([str(q).replace('-', '') for q in pd.period_range(end=pd.Period(f'{n // 2}-{(3, 9)[n % 2]:02}', 'M'), periods=6, freq='M')]).sum(min_count=6)
    form = lambda c: hat(c) * (r(p - 1) + r(p - 2)) / (t(c, p - 1) + t(c, p - 2))
    rows.append(dict(quarter=hs(p), results_date=rd, forecast_date=m.public, actual=float(R.actual[p]), form=form('parts'),
        F_units=form('units'), F_yago=r(p - 2) * hat('parts') / t('parts', p - 2) * lv(p - 1) / lv(p - 3), F_lic=r(p - 2) * lic(p) / lic(p - 2),
        F_lastratio=hat('parts') * lv(p - 1), F_yagoratio=hat('parts') * lv(p - 2),          # shown for fragility only
        S_last=r(p - 1), S_yearago=r(p - 2), S_growth=r(p - 2) * r(p - 1) / r(p - 3), S_avg2y=(r(p - 2) + r(p - 4)) / 2, S_guid=nan))
P = pd.DataFrame(rows); need = ['form', 'actual'] + T.S; assert P[need].notna().all().all(), P[P[need].isna().any(axis=1)].to_string()
print('Half-years, not quarters. Revenue in HK$ thousand.')
o8 = lambda d: d.out & (d.index >= d.index[d.out][-8])
T.report(P, ['F_units', 'F_yago', 'F_lic', 'F_lastratio', 'F_yagoratio'], ['2026H1'], {'last 8 outside 2020-23': o8, 'before 2020': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024',
    'outside, no 2019H2': lambda d: d.out & (d.quarter != '2019H2'), 'June halves outside': lambda d: d.out & d.quarter.str.endswith('H1'), 'December halves outside': lambda d: d.out & d.quarter.str.endswith('H2')}, OUT)
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)]; print('\nmiss on the scored halves outside 2020-23:', {s: round(float(((o[s] / o.actual - 1).abs() * 100).mean()), 2) for s in ['form'] + T.S})
