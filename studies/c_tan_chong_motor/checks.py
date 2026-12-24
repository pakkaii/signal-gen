"""After the first score, for information only: share guess, one flipped win, industry counts quoted at the time, timing."""
import pathlib, re, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
P = pd.read_csv(H / 'out_base/periods.csv'); P['q'] = pd.PeriodIndex(P.quarter, freq='Q'); R = pd.read_csv(H / 'revenue.csv').set_index('quarter').actual; G = pd.read_csv(H / 'registrations.csv').set_index('quarter')
o = ~P.quarter.str[:4].astype(int).between(2020, 2023); m = lambda f: ((f / P.actual - 1).abs() * 100); L = m(P.S_last); last8 = P.index >= len(P) - 8
x = P.F_plain / P.S_last      # W ratio
print('share of revenue moved with registrations (0.75 was fixed; the rest is hindsight)')
for s in (0.3, 0.4, 0.5, 0.6, 0.75, 0.9, 1.0):
    e = m(P.S_last * (s * x + 1 - s)); print(f'  {s:.2f}: won {int((e < L)[o].sum())}/{o.sum()} miss {e[o].mean():.2f} v {L[o].mean():.2f}; last 8 {int((e < L)[last8].sum())}/8 {e[last8].mean():.2f} v {L[last8].mean():.2f}; before last 8 {int((e<L)[o&~last8].sum())}/{(o&~last8).sum()}')
e = m(P.form); w = (e < L) & o; d = (L - e)[w].sort_values(); print('wins', w.sum(), 'narrowest', d.head(4).round(2).tolist(), '; without 2018Q3 and 2018Q4: ', end='')
k = o & ~P.quarter.isin(['2018Q3', '2018Q4']); print(f'{int((e<L)[k].sum())}/{k.sum()} {e[k].mean():.2f} v {L[k].mean():.2f}')
g = np.log(P.actual / P.S_last); h = np.log(x); print('correlation of revenue change with registration change: outside %.2f, before 2020 %.2f, 2024 on %.2f' % tuple(np.corrcoef(g[z], h[z])[0, 1] for z in (o, P.quarter < '2020', P.quarter >= '2024')))
print('revenue per weighted car (RM000):', (R / G.W * 1000).round(0).groupby(lambda q: q[:4]).mean().round(0).to_dict())
print('Nissan cars, industry count quoted in the reviews against the register:')
M = {'2014Q4': 13743, '2015Q2': 10068, '2015Q3': 11465, '2015Q4': 12476, '2016Q1': 10773, '2016Q2': 10375, '2016Q3': 9250, '2016Q4': 10308, '2017Q1': 5989, '2017Q2': 7548, '2017Q3': 7222, '2017Q4': 6395, '2018Q1': 5310, '2018Q2': 6616, '2018Q3': 8807, '2018Q4': 7877, '2019Q1': 5166, '2019Q2': 5217, '2019Q3': 5293, '2020Q1': 2747, '2020Q2': 1635, '2024Q3': 1697, '2025Q2': 1584, '2025Q3': 1653}
for q, v in M.items(): print(f'  {q} {v:6} {G.Nissan[q]:7.0f} {(G.Nissan[q]/v-1)*100:6.1f}%', end='\n' if q[-1] in '24' else '')
