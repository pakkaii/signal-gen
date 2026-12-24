"""MRV: quarterly net revenue of the Brazilian homes business from the unbooked sales balance and the net sales in the early notice. Rules: frozen_choices.json. Written before any figure was typed."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
T.S.append('S_backlog'); OUT = H / 'out'; OUT.mkdir(exist_ok=True); nan = np.nan
def table(name, dates): d = pd.read_csv(H / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique; return d
# revenue.csv: quarter, public, net. balance.csv: quarter, public, b. sales.csv: quarter, date, gross, net_notice, net_release, cancel_share (cancellations / gross sales, printed in the release). R$ million
R, B, N = table('revenue.csv', ['public']), table('balance.csv', ['public']), table('sales.csv', ['date'])
GUIDE = [('2023-02-07', 2023, 6600, 7200), ('2023-02-07', 2024, 7500, 8000), ('2024-03-15', 2024, 8000, 8500), ('2024-03-15', 2025, 9000, 9500), ('2025-02-25', 2025, 9500, 10500)]
rows = []
for p in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    fd = N.date[p]; l = p - 1
    r = lambda k: float(R.net[k]) if k in R.index and R.public[k] <= fd else nan
    b = lambda k: float(B.b[k]) if k in B.index and B.public[k] <= fd else nan
    def s(k):   # net sales: notice; else the results release once out; else notice gross less last quarter's cancelled share
        if k not in N.index or N.date[k] > fd: return nan
        if pd.notna(N.net_notice[k]): return float(N.net_notice[k])
        if R.public[k] <= fd: return float(N.net_release[k])
        return float(N.gross[k]) * (1 - float(N.cancel_share[k - 1])) if R.public[k - 1] <= fd else nan
    assert R.public[p] > fd and R.public[l] <= fd, p
    L = [p - i for i in (1, 2, 3, 4)]; base = b(l) + s(p)
    sim = T.simple(r, p); sim['S_backlog'] = r(l) / b(p - 2) * b(l)
    g = [(a + c) / 2 for d, y, a, c in GUIDE if y == p.year and pd.Timestamp(d) <= fd]
    guid = (g[-1] - sum(r(p - i) for i in range(1, p.quarter))) / (5 - p.quarter) if g else nan
    rows.append(dict(quarter=str(p), results_date=R.public[p], forecast_date=fd, actual=float(R.net[p]), form=r(l) / (b(p - 2) + s(l)) * base,
                     F_4q=sum(r(k) for k in L) / sum(b(k - 1) + s(k) for k in L) * base, F_openonly=sum(r(k) for k in L) / sum(b(k - 1) for k in L) * b(l), **sim, S_guid=guid))
P = pd.DataFrame(rows); print('not scored:', list(P[P.form.isna()].quarter))
Q = lambda d: d.quarter
extra = {'2015 to 2017': lambda d: Q(d) < '2018', '2018 and 2019': lambda d: Q(d).between('2018', '2019Q4'), '2024 on': lambda d: Q(d) >= '2024', 'outside, no 2018': lambda d: d.out & (Q(d).str[:4] != '2018'),
         'outside, no 2019Q4': lambda d: d.out & (Q(d) != '2019Q4'), 'outside, net in notice': lambda d: d.out & (Q(d) >= '2016Q2')}
F = ['F_4q', 'F_openonly']; T.report(P, F, ['2024Q1', '2025Q1', '2025Q2', '2025Q3', '2025Q4', '2026Q1'], extra, OUT)
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)].dropna(subset=['form'] + F + T.S); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
g = {c: round(float(m(o, c).mean()), 2) for c in ['form'] + F + T.S}; print(f'\naverage miss, {len(o)} quarters outside 2020-23:', g)
hard = min(T.S, key=g.get); w = m(o, 'form') < m(o, hard); l8 = P.tail(8); w8 = m(l8, 'form') < m(l8, hard)
print(f'HARDEST there: {hard}. form wins {w.sum()}/{len(o)}, miss {g["form"]} v {g[hard]}; last 8 {w8.sum()}/8, miss {m(l8, "form").mean():.2f} v {m(l8, hard).mean():.2f}')
print('form wins against each:', {c: int((m(o, 'form') < m(o, c)).sum()) for c in F + T.S})
print('right side of last quarter (up or down):', int((np.sign(o.form - o.S_last) == np.sign(o.actual - o.S_last)).sum()), 'of', len(o))
u = o.dropna(subset=['S_guid']); print(f'guided quarters counted: {len(u)}; miss form {m(u, "form").mean():.2f}, guidance {m(u, "S_guid").mean():.2f}, {hard} {m(u, hard).mean():.2f}; form beats guidance {(m(u, "form") < m(u, "S_guid")).sum()}; right side of guidance {(np.sign(u.form - u.S_guid) == np.sign(u.actual - u.S_guid)).sum()}')
