"""Checks after the first score (nothing chosen from them): one-quarter-out, luck, direction, a second hand-worked route to one forecast."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'out' / 'periods.csv'); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)].reset_index(drop=True); rng = np.random.default_rng(1)
for f in ('form', 'F_lastpace', 'F_nosplit'):
    d = m(o, 'S_last') - m(o, f); loo = [(d.drop(i).mean(), o.quarter[i]) for i in d.index]
    bt = np.array([d.values[rng.integers(0, len(d), len(d))].mean() for _ in range(20000)])
    print(f, 'gain over last quarter, points:', round(d.mean(), 2), '| one quarter out: from', [(round(a, 2), q) for a, q in (min(loo), max(loo))], '| share of redraws with no gain', round((bt <= 0).mean(), 3),
          '| up or down right', int((np.sign(o[f] - o.S_last) == np.sign(o.actual - o.S_last)).sum()), '| miss with sign, before last 8 / last 8', round(((o[f] / o.actual - 1) * 100)[:-8].mean(), 1), round(((o[f] / o.actual - 1) * 100)[-8:].mean(), 1))
    w = m(o, f) < m(o, 'S_last'); i = m(o, 'S_last').idxmax(); print('   without', o.quarter[i], ':', int(w.drop(i).sum()), '/', len(o) - 1, round(m(o.drop(i), f).mean(), 2), 'v', round(m(o.drop(i), 'S_last').mean(), 2))
d = m(o, 'S_backlog') - m(o, 'F_nosplit'); print('what the notice adds (F_nosplit v S_backlog):', int((d > 0).sum()), 'of', len(d), 'gain', round(d.mean(), 2))
R, B, S = (pd.read_csv(H / f'{n}.csv').set_index('quarter') for n in ('revenue', 'balance', 'sales'))
# 2026Q3 by hand: net homes revenue 2025Q3-2026Q2 over (opening balance + sales)
top = 1136.4 + 1155.7 + 1124.2 + 1239.0; bot = (3398.1 + 1424.4) + (3686.2 + 1305.1) + (3822.3 + 1352.0) + (4057.9 + 1371.6)
print('2026Q3 by hand', round(top / bot * (4113.9 + 1049.3) + 1279.265 - 1239.0, 1), 'scorer', round(P.set_index('quarter').form['2026Q3'] / 1000, 1))
# 2018Q2 by hand, gross route
L = ['2017Q2', '2017Q3', '2017Q4', '2018Q1']; pr = ['2017Q1', '2017Q2', '2017Q3', '2017Q4']
print('2018Q2 by hand', round((sum(R.re[L]) / (sum(B.b[pr]) + sum(S.s[L])) * (626176 + 295000) + R.sv['2018Q1']) * sum(R.net[L]) / sum(R.gross[L])), 'scorer', round(P.set_index('quarter').form['2018Q2']))
pace = {q: ((R.re_net[q] if pd.notna(R.re_net[q]) else R.re[q] * R.net[q] / R.gross[q]) / (B.b[p] + S.s[q])) for p, q in zip(S.index[:-1], S.index[1:])}
print('share booked per quarter (net homes revenue / opening balance + sales):', {k: round(v, 3) for k, v in pace.items()})
print('services share of net revenue:', {k: round(1 - (R.re[k] / R.gross[k] if pd.notna(R.gross[k]) else R.re_net[k] / R.net[k]), 2) for k in ('2014Q4', '2015Q4', '2016Q4', '2017Q4', '2018Q4', '2019Q4', '2024Q3', '2026Q3')})
print('join of the two net lines, 2024Q3: gross route', round(916.686 * 910.598 / 942.281, 1), 'printed 885.0')
