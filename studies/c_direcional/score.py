"""Direcional: quarterly net revenue from its unbooked sales balance and the sales in its early notice. Rules: frozen_choices.json. Written before any figure was typed."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
T.S.append('S_backlog'); OUT = H / 'out'; OUT.mkdir(exist_ok=True); nan = np.nan
def table(name, dates): d = pd.read_csv(H / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique; return d
# revenue.csv: quarter, public, re, sv, gross, net (R$ thousand, first printed). balance.csv: quarter, public, b (R$ thousand). sales.csv: quarter, date, s (R$ thousand, company's share)
R, B, N = table('revenue.csv', ['public']), table('balance.csv', ['public']), table('sales.csv', ['date'])
assert not ((R.re + R.sv - R.gross).abs() > 1500).any()
# frozen_amendment.json: net terms wherever gross is no longer printed
R['ren'] = R.re_net.where(R.re_net.notna(), R.re * R.net / R.gross); R['svn'] = R.net - R.ren
rows = []
for p in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    fd = N.date[p]
    r = lambda c, k: float(R[c][k]) if k in R.index and R.public[k] <= fd else nan
    b = lambda k: float(B.b[k]) if k in B.index and B.public[k] <= fd else nan
    s = lambda k: float(N.s[k]) if k in N.index and N.date[k] <= fd else nan
    assert R.public[p] > fd and R.public[p - 1] <= fd, p
    L = [p - i for i in (1, 2, 3, 4)]
    G = all(pd.notna(r('gross', k)) for k in L); re_, sv_ = ('re', 'sv') if G else ('ren', 'svn')
    pace = sum(r(re_, k) for k in L) / sum(b(k - 1) + s(k) for k in L); ng = sum(r('net', k) for k in L) / sum(r('gross', k) for k in L) if G else 1.0
    pace0 = sum(r(re_, k) for k in L) / sum(b(k - 1) for k in L); l = p - 1; ng1 = r('net', l) / r('gross', l) if G else 1.0; base = b(l) + s(p); last = b(p - 2) + s(l)
    sim = T.simple(lambda k: r('net', k), p); sim['S_backlog'] = r('net', l) / b(p - 2) * b(l)
    rows.append(dict(quarter=str(p), results_date=R.public[p], forecast_date=fd, actual=float(R.net[p]), form=(pace * base + r(sv_, l)) * ng,
                     F_lastpace=(r(re_, l) / last * base + r(sv_, l)) * ng1, F_nosplit=r('net', l) * base / last,
                     F_openonly=(pace0 * b(l) + r(sv_, l)) * ng, **sim, S_guid=nan))
P = pd.DataFrame(rows); print('not scored:', list(P[P.form.isna()].quarter))
Q = lambda d: d.quarter
extra = {'2015 to 2017': lambda d: Q(d) < '2018', '2018 and 2019': lambda d: Q(d).between('2018', '2019Q4'), '2024 on': lambda d: Q(d) >= '2024', 'outside, no 2018': lambda d: d.out & (Q(d).str[:4] != '2018'),
         'outside, no 2018Q3-Q4': lambda d: d.out & ~Q(d).isin(['2018Q3', '2018Q4'])}
F = ['F_lastpace', 'F_nosplit', 'F_openonly']; T.report(P, F, ['2016Q1', '2016Q4', '2017Q1', '2025Q3', '2026Q2', '2026Q3'], extra, OUT)
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)].dropna(subset=['form'] + F + T.S); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
g = {c: round(float(m(o, c).mean()), 2) for c in ['form'] + F + T.S}; print(f'\naverage miss, {len(o)} quarters outside 2020-23:', g)
hard = min(T.S, key=g.get); w = m(o, 'form') < m(o, hard); l8 = P.tail(8); w8 = m(l8, 'form') < m(l8, hard)
print(f'HARDEST there: {hard}. form wins {w.sum()}/{len(o)}, miss {g["form"]} v {g[hard]}; last 8 {w8.sum()}/8, miss {m(l8, "form").mean():.2f} v {m(l8, hard).mean():.2f}')
print('form wins against each:', {c: int((m(o, 'form') < m(o, c)).sum()) for c in F + T.S})
print('right side of last quarter (up or down):', int((np.sign(o.form - o.S_last) == np.sign(o.actual - o.S_last)).sum()), 'of', len(o))
