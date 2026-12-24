"""GAC: forecasts and score. Rules: frozen_choices.json. Written before any revenue figure was put in a table.
Needs data/units_rows.csv (local, from read_units.py), revenue.csv and shares.csv.   score.py > out_first.txt"""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; Q = pd.Period; nan = np.nan
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); assert R.index.is_unique and R.value.gt(0).all()
SH = pd.read_csv(H / 'shares.csv', parse_dates=['public']).sort_values('public')            # public, passenger, total (same unit)
U = pd.read_csv(H / 'data/units_rows.csv', dtype={'notice': str}); U['m'] = pd.PeriodIndex(U.month, freq='M'); U = U[U.m.dt.month % 3 == 0].copy(); U['q'] = U.m.dt.asfreq('Q')
OWN = ['GACMotor', 'Aion', 'Gonow', 'Hangzhou', 'Qijing']; JV = ['Honda', 'Toyota']; DT = pd.to_datetime(U.groupby('q').notice.max())
def ytd(names, c): return U[U.maker.isin(names)].groupby('q')[c].sum()
Y, YP, V = ytd(OWN, 'ytd'), ytd(OWN, 'ytd_py'), ytd(JV, 'ytd')
def step(X, k):
    if k not in X.index or (k.quarter > 1 and k - 1 not in X.index): return nan
    return float(X[k] - (X[k - 1] if k.quarter > 1 else 0))
def val(k, fd): return float(R.value[k]) if k in R.index and R.release_date[k] <= fd else nan
rows = []
for q in pd.period_range('2013Q2', '2026Q3', freq='Q'):
    if q not in DT.index or np.isnan(step(Y, q)) or q not in R.index: print('not scored:', q); continue
    fd = DT[q]; v = lambda k: val(k, fd); n, j = step(Y, q), step(V, q); r1, n1, j1 = v(q - 1), step(Y, q - 1), step(V, q - 1); half = False
    if np.isnan(n1) and q.quarter == 1 and q - 3 in Y.index: r1 = (v(q - 1) + v(q - 2)) / 2; n1, j1 = [(X[q - 1] - X[q - 3]) / 2 for X in (Y, V)]; half = True       # 2015: only the half-year's cars are known
    s = SH[SH.public <= fd]; a = float(s.passenger.iloc[-1] / s.total.iloc[-1]) if len(s) else 1.
    rows.append(dict(quarter=str(q), notice=fd.date(), results=R.release_date[q].date(), lead=(R.release_date[q] - fd).days, actual=R.value[q], share=a, half_base=half,
        form=r1 * (a * n / n1 + 1 - a), F_all=r1 * n / n1, F_venture=r1 * (a * n / n1 + (1 - a) * j / j1),
        F_yearago=v(q - 4) * n / step(YP, q) * (v(q - 1) / step(Y, q - 1)) / (v(q - 5) / step(YP, q - 1)),
        S_last=v(q - 1), S_yearago=v(q - 4), S_growth=v(q - 4) * v(q - 1) / v(q - 5), S_avg2y=(v(q - 4) + v(q - 8)) / 2))
P = pd.DataFrame(rows); S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']; F = ['form', 'F_all', 'F_venture', 'F_yearago']; assert P[['form'] + S].notna().all().all(), P[P[['form'] + S].isna().any(axis=1)].to_string()
M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S}); yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); last8 = pd.Series(P.index >= len(P) - 8)
SEEN = ['2026Q1', '2026Q2']; views = {'outside 2020-23': out, 'last 8': last8, '2013 to 2019': yr < 2020, '2024 on': yr > 2023, '2020-23': ~out, 'all': out | ~out, 'outside, share known (2016Q1 on)': out & (P.quarter >= '2016Q1'), 'outside, not half-seen': out & ~P.quarter.isin(SEEN), 'outside, without 2025Q1': out & (P.quarter != '2025Q1'), 'outside, without 2016Q1': out & (P.quarter != '2016Q1')}
def rec(f, s, k, d=1.): e = (P[f] * d / P.actual - 1).abs() * 100; k = k & e.notna(); return int(((e < M[s]) & (P.lead > 0) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
hm = {s: round(M[s][out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); print(f'{len(P)} quarters, {P.quarter.iloc[0]} to {P.quarter.iloc[-1]}; {out.sum()} outside 2020-23. Average miss of the simple forecasts outside 2020-23: {hm}; hardest: {HARD}\n')
for s in [HARD] + [x for x in S if x != HARD]:
    print(f'== against {s}\n{"":34}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items(): print(f'{n:34}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    print()
w, n, a, b = rec('form', HARD, out); w8, _, a8, b8 = rec('form', HARD, last8)
print(f'BAR: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}; last 8 {w8}/8, {a8:.2f} v {b8:.2f} ->', 'too few quarters' if n < 12 else 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip')
print('\nlead days: shortest', P.lead.min(), 'median', P.lead.median(), 'by quarter of year', P.groupby(P.quarter.str[4:]).lead.agg(['min', 'median', 'max']).to_dict('index'))
rise = np.sign(P.form - P.S_last) == np.sign(P.actual - P.S_last); print('rise or fall from last quarter called right:', f'{(rise & out).sum()}/{out.sum()} outside, {(rise & last8).sum()}/8 last 8')
print('forecast shifted by', {f'{d:+d}%': rec('form', HARD, out, 1 + d / 100)[:3] for d in (-3, -2, -1, 1, 2, 3)})
g = np.random.default_rng(1); print('2% random error in the forecast, average wins of', n, ':', round(np.mean([((((P.form * (1 + g.normal(0, .02, len(P)))) / P.actual - 1).abs() * 100 < M[HARD]) & out).sum() for _ in range(2000)]), 1))
lo = [(rec('form', HARD, out & (P.index != i)), P.quarter[i]) for i in P.index[out]]; print('dropping one quarter: miss from', min((x[0][2] / x[0][3], x[1]) for x in lo), 'to', max((x[0][2] / x[0][3], x[1]) for x in lo), '(ratio of misses)')
t = P[['quarter', 'notice', 'results', 'lead', 'actual', 'share', 'form', HARD]].copy()
for c in ('form', HARD): t[c + ' %'] = (P[c] / P.actual - 1) * 100
t['won'] = np.where((M.form < M[HARD]) & (P.lead > 0), 'yes', ''); print('\n' + t.round(2).to_string(index=False)); P.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
