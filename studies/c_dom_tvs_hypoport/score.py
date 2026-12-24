"""Dom Development, TVS Motor, Hypoport. Forms and bars: frozen_choices.json, frozen_amendment.json. Run: score.py dom | tvs | hypo
Written before any revenue, volume or price was opened. Needs the outside terms saved by outside_terms.py."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
co = sys.argv[1]; Q = pd.Period; nan = np.nan; OUT = H / f'out_{co}'; OUT.mkdir(exist_ok=True)
def table(name, dates):
    d = pd.read_csv(H / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique, name; return d
# revenue: quarter, actual, event_date (first document that prints it, even rounded), report_date (first document with the exact figure)
R = table(f'revenue_{co}.csv', ['event_date', 'report_date']); assert R.actual.gt(0).all() and R.event_date.notna().all() and R.report_date.notna().all() and (R.event_date <= R.report_date).all()
G = pd.read_csv(H / 'guidance.csv', parse_dates=['public']); G = G[G.company == co]
NEW = 'restated' in R.columns; BACK = '--with-basis-change' in sys.argv      # Hypoport's 2024 quarters on the basis used from 2025 (frozen_amendment.json)
if BACK: OUT = H / f'out_{co}_all'; OUT.mkdir(exist_ok=True)
def rv(k, fd):
    if k not in R.index or R.report_date[k] > fd: return nan
    return float(R.restated[k]) if NEW and fd >= pd.Timestamp('2025-03-10') and pd.notna(R.restated[k]) else float(R.actual[k])
def row(p, fd, form, **side):
    v = lambda k: rv(k, fd); g = G[(G.year == p.year) & (G.public <= fd)].sort_values('public')
    guid = float(g.value.iloc[-1]) - sum(v(p - i) for i in (1, 2, 3)) if p.quarter == 4 and len(g) else nan      # target of the calendar year less nine months
    return dict(quarter=str(p), results_date=R.event_date[p], forecast_date=fd, actual=float(R.actual[p]), form=form, **side, **T.simple(v, p), S_guid=guid)
rows = []; first = '2014Q1' if co == 'hypo' else '2015Q1'; span = [q for q in pd.period_range(first, '2026Q3', freq='Q') if q in R.index and (co != 'hypo' or BACK or str(q) not in ('2024Q4', '2025Q1'))]
if co == 'dom':
    D = table('dom_flats.csv', ['date']); n = pd.read_csv(H / 'data/hpi_pl_new.csv').dropna(subset=['OBS_VALUE']); N = pd.Series(n.OBS_VALUE.values, index=pd.PeriodIndex(n.TIME_PERIOD.str.replace('-', ''), freq='Q'))
    for p in span:
        if p not in D.index: continue
        fd = D.date[p]; h = lambda k: float(D.flats[k]) if k in D.index and D.date[k] <= fd else nan; r = lambda k: rv(k, fd); L = [p - i for i in (1, 2, 3, 4)]
        base = h(p) * sum(map(r, L)) / sum(map(h, L)); a = lambda k: r(k) / h(k)
        rows.append(row(p, fd, base * N[p - 6] / np.mean([N[p - i] for i in (7, 8, 9, 10)]), F_noprice=base, F_lastflat=h(p) * a(p - 1), F_yago=h(p) * a(p - 4) * a(p - 1) / a(p - 5)))
    sides = ['F_noprice', 'F_lastflat', 'F_yago']; extra = {'outside, no Euro Styl': lambda d: d.out & ~d.quarter.isin(['2017Q2', '2017Q3', '2017Q4', '2018Q1'])}
elif co == 'tvs':
    M = pd.read_csv(H / 'tvs_units.csv', parse_dates=['date']); M.index = pd.PeriodIndex(M.month, freq='M'); M['ev'] = M.ev.fillna(0); assert M.index.is_unique and M[['two_dom', 'two_exp', 'three', 'date']].notna().all().all()
    U = M.groupby(M.index.asfreq('Q'))[['two_dom', 'ev', 'two_exp', 'three']].sum()[M.groupby(M.index.asfreq('Q')).size() == 3]
    e = pd.read_csv(H / 'data/ecb_inr_usd.csv').dropna(subset=['OBS_VALUE']).pivot(index='TIME_PERIOD', columns='CURRENCY', values='OBS_VALUE').dropna(); X = e.INR / e.USD; X = X.groupby(pd.PeriodIndex(X.index, freq='Q')).mean()
    def W(k, fx=1.0): u = U.loc[k]; return (u.two_dom - u.ev) + 1.8 * u.ev + u.two_exp * fx + 2.2 * u.three
    for p in span:
        if p not in U.index or p - 5 not in U.index: continue
        fd = M.date[p.asfreq('M', 'end')]; l, y, z = p - 1, p - 4, p - 5; r = lambda k: rv(k, fd); c = lambda k: U.loc[k, ['two_dom', 'two_exp', 'three']].sum()
        rows.append(row(p, fd, r(l) * W(p, X[p] / X[l]) / W(l), F_units=r(l) * c(p) / c(l), F_nofx=r(l) * W(p) / W(l), F_yago=r(y) * W(p, X[p] / X[y]) / W(y) * (r(l) / r(z)) / (W(l, X[l] / X[z]) / W(z))))
    sides = ['F_units', 'F_nofx', 'F_yago']; tax = ['2017Q2', '2017Q3', '2017Q4']; extra = {'outside, no 2017 tax change': lambda d: d.out & ~d.quarter.isin(tax), 'outside, before 2025Q3': lambda d: d.out & (d.quarter < '2025Q3'), 'outside, no excise year': lambda d: d.out & ~d.quarter.isin(['2016Q3', '2016Q4', '2017Q1', '2017Q2', '2017Q3'])}
else:
    V = table('hypo_volumes.csv', ['date'])      # mort, total: volume of the quarter; mort_last, total_last: the quarter before, if the same release restates it
    for p in span:
        l, y, z = p - 1, p - 4, p - 5
        if p not in V.index or l not in V.index: continue
        fd = V.date[p]; r = lambda k: rv(k, fd); q = lambda c: V[c][p] / (V[c + '_last'][p] if pd.notna(V[c + '_last'][p]) else V[c][l]); assert R.report_date[l] <= fd, p
        g = lambda c: q(c) if pd.notna(q(c)) else q('total'); four = [k for k in (p, l, y, z) if k in V.index]; m = V.mort if V.mort[four].notna().all() else V.total      # frozen_amendment.json, hypo_missing_mortgage_volume
        rows.append(row(p, fd, r(l) + R.seg[l] * (g('mort') - 1), F_total=r(l) + R.seg[l] * (g('total') - 1), F_whole=r(l) * g('mort'), F_yago=r(y) * m[p] / m[y] * (r(l) / r(z)) / (m[l] / m[z]) if z in V.index and y in V.index else nan))
    sides = ['F_total', 'F_whole', 'F_yago']; extra = {'outside, no 2018-19': lambda d: d.out & ~d.quarter.str[:4].isin(['2018', '2019'])}
P = pd.DataFrame(rows); print('not scored:', [str(q) for q in span if str(q) not in set(P.quarter)])
need = ['form', 'actual', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']; assert P[need].notna().all().all(), P[P[need].isna().any(axis=1)].to_string()
extra |= {'before 2020': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024'}
T.report(P, sides, [], extra, OUT)
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)]; print('\nmiss on the scored quarters outside 2020-23:', {s: round(float(((o[s] / o.actual - 1).abs() * 100).mean()), 2) for s in ['form'] + T.S})
