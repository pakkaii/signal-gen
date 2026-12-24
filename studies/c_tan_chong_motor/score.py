"""Tan Chong Motor. Forms and bars: frozen_choices.json, frozen_amendment.json. Written before any revenue table was opened.
score.py [base | late | two]   base: forecast date quarter end + 10 days; late: + 30 days; two: first two months only"""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
MODE = sys.argv[1] if len(sys.argv) > 1 else 'base'; OUT = H / f'out_{MODE}'; OUT.mkdir(exist_ok=True); S = 0.75; nan = np.nan
R = pd.read_csv(H / 'revenue.csv', parse_dates=['results_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q'); assert R.index.is_unique and R.actual.gt(0).all()
G = pd.read_csv(H / 'registrations.csv'); G.index = pd.PeriodIndex(G.quarter, freq='Q'); G = G[G.complete]
W, U = (G.W2, G.units2) if MODE == 'two' else (G.W, G.units)
def fdate(p):
    e = p.end_time.normalize(); return (e + pd.offsets.MonthEnd(-1) if MODE == 'two' else e) + pd.Timedelta(days=30 if MODE == 'late' else 10)
rows, no = [], []
for p in pd.period_range('2014Q1', '2026Q3', freq='Q'):
    fd = fdate(p); r = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else nan
    if p not in R.index: no.append(str(p)); continue
    l, y = p - 1, p - 4; s = T.simple(r, p); f = r(l) * (S * W[p] / W[l] + 1 - S)
    if any(np.isnan(v) for v in [f, *s.values()]): no.append(str(p)); continue
    rows.append(dict(quarter=str(p), results_date=R.results_date[p], forecast_date=fd, actual=float(R.actual[p]), form=f, F_plain=r(l) * W[p] / W[l],
                     F_units=r(l) * (S * U[p] / U[l] + 1 - S), F_yago=r(y) * (S * W[p] / W[y] + 1 - S), **s, S_guid=nan))
P = pd.DataFrame(rows); print('mode', MODE, '; not scored:', no)
seen = ['2024Q1', '2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3']; yr = lambda d: d.quarter.str[:4].astype(int); tax = ['2015Q1', '2015Q2', '2018Q2', '2018Q3', '2018Q4']
extra = {'before 2020': lambda d: yr(d) < 2020, '2024 on': lambda d: yr(d) >= 2024, 'outside, no tax quarters': lambda d: d.out & ~d.quarter.isin(tax), 'all, no tax or waiver': lambda d: ~d.quarter.isin(tax) & ~d.quarter.between('2020Q2', '2022Q3')}
Q, hard = T.report(P, ['F_plain', 'F_units', 'F_yago'], seen, extra, OUT)
o = Q[Q.out]; print('\nmiss on the scored quarters outside 2020-23:', {s: round(float(T.miss(o, s).mean()), 2) for s in ['form', 'F_plain', 'F_units', 'F_yago'] + T.S})
d = Q.actual > Q.S_last; print('direction against last quarter, outside 2020-23:', int(((Q.form > Q.S_last) == d)[Q.out].sum()), 'of', int(Q.out.sum()))
e = (Q.form / Q.actual - 1)[Q.out]; print('forecast too high in', int((e > 0).sum()), 'of', len(e), '; last 8 too high', int((Q.form > Q.actual).tail(8).sum()))
