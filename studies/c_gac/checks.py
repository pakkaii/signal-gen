"""After the first score, for information only: hand sums of cars, sign of misses, big moves, choice of rival before the last 8, October to December against January to March."""
import pathlib
import pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'periods.csv'); e = (P.form / P.actual - 1) * 100; r = (P.S_growth / P.actual - 1) * 100; o = ~P.quarter.str[:4].astype(int).between(2020, 2023)
U = pd.read_csv(H / 'data/units_rows.csv'); own = U[U.maker.isin(['GACMotor', 'Aion', 'Gonow', 'Hangzhou', 'Qijing'])]
for a, b, c in [('2013-09', '2013-12', '2013Q4'), ('2025-12', '2026-03', '2026Q1')]:
    y = own.groupby('month').ytd.sum(); prev = y['2025-09']; n = y[b] - y[a] if c[-1] != '1' else y[b]; n1 = y[a] - y['2013-06'] if c == '2013Q4' else y[a] - prev; x = P[P.quarter == c].iloc[0]; f = x.S_last * (x.share * n / n1 + 1 - x.share); print(c, 'rebuilt by hand: car growth', round(n / n1, 4), 'forecast', round(f, 2), 'file', x.form)
print('misses by quarter of the year, all years:', e.groupby(P.quarter.str[4:]).agg(['mean', lambda s: (s > 0).sum(), 'count']).round(1).values.tolist())
print('last 8 signs', e.tail(8).round(1).tolist())
mv = (P.actual / P.S_last - 1).abs(); big = o & (mv >= mv[o].quantile(2 / 3)); print('biggest third of moves:', ((e.abs() < r.abs()) & big).sum(), 'of', big.sum(), round(e.abs()[big].mean(), 1), round(r.abs()[big].mean(), 1))
pre = o & (P.index < len(P) - 8); print('rivals before the last 8, outside:', {s: round(((P[s] / P.actual - 1).abs() * 100)[pre].mean(), 1) for s in ('S_last', 'S_yearago', 'S_growth', 'S_avg2y')})
g = P.form / P.S_last - 1; h = P.actual / P.S_last - 1; print('correlation of forecast and actual change on last quarter, outside:', round(np.corrcoef(g[o], h[o])[0, 1], 2), 'last 8', round(np.corrcoef(g.tail(8), h.tail(8))[0, 1], 2))
print('outside, without the worst quarter 2013Q4:', ((e.abs() < r.abs()) & o & (P.quarter != '2013Q4')).sum(), round(e.abs()[o & (P.quarter != '2013Q4')].mean(), 2), round(r.abs()[o & (P.quarter != '2013Q4')].mean(), 2))
