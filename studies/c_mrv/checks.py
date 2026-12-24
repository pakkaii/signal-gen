"""Checks after the first score (nothing chosen from them): one quarter out, redraws, two forecasts worked by hand, a second scoring route from the csv files, restated-later figures."""
import csv, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'out' / 'periods.csv'); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)].reset_index(drop=True); rng = np.random.default_rng(1)
for h in ('S_last', 'S_growth'):
    a, b = m(o, 'form'), m(o, h); d = b - a; idx = rng.integers(0, len(d), (20000, len(d))); ra = a.values[idx].mean(1); rb = b.values[idx].mean(1)
    loo = [(a.drop(i).mean() / b.drop(i).mean(), o.quarter[i], int((d.drop(i) > 0).sum()), round(a.drop(i).mean(), 2), round(b.drop(i).mean(), 2)) for i in d.index]
    print(h, 'wins', int((d > 0).sum()), 'of', len(d), '| gain', round(d.mean(), 2), 'points | redraws with no gain', round((rb <= ra).mean(), 3), '| redraws where the miss is not 10% smaller', round((ra > .9 * rb).mean(), 3)); print('   one quarter out, form miss / rival miss: lowest', min(loo), 'highest', max(loo))
    top = d.sort_values(ascending=False); print('   largest gains', [(o.quarter[i], round(top[i], 1)) for i in top.index[:4]], 'largest losses', [(o.quarter[i], round(top[i], 1)) for i in top.index[-4:]]); two = d.drop(top.index[:2]); print('   without the two best quarters:', round(a[two.index].mean(), 2), 'v', round(b[two.index].mean(), 2), int((two > 0).sum()), 'of', len(two))
s = (o.form / o.actual - 1) * 100; print('average miss with its sign: before the last 8', round(s[:-8].mean(), 1), 'last 8', round(s[-8:].mean(), 1), '| too low in', int((s < 0).sum()), 'of', len(s))
g = P.dropna(subset=['S_guid']); g = g[g.quarter >= '2024']; print('guided counted quarters, form v S_growth:', int((m(g, 'form') < m(g, 'S_growth')).sum()), 'of', len(g), round(m(g, 'form').mean(), 2), round(m(g, 'S_growth').mean(), 2))
Z = P.set_index('quarter'); print('2026Q3 by hand', round(2751 / (4289 + 2748) * (4323 + 3037), 2), 'scorer', round(Z.form['2026Q3'], 2)); print('2015Q3 by hand', round(1307 / (3603 + 1006.462) * (3243 + 1308 * (1 - 427.201 / 1433.663)), 2), 'scorer', round(Z.form['2015Q3'], 2))
rd = lambda f: {r['quarter']: r for r in csv.DictReader(open(H / f, encoding='utf-8'))}; R, B, N = rd('revenue.csv'), rd('balance.csv'), rd('sales.csv')
def back(q, n): i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f'{i // 4}Q{i % 4 + 1}'
bad = 0
for q in Z.index:
    a, b, day = back(q, 1), back(q, 2), N[q]['date']; assert R[a]['public'] <= day < R[q]['public'] and B[a]['public'] <= day and N[a]['date'] <= day
    now = float(N[q]['net_notice'] or float(N[q]['gross']) * (1 - float(N[a]['cancel_share'] or 0))); was = float(N[a]['net_notice'] or N[a]['net_release'])
    f = float(R[a]['net']) / (float(B[b]['b']) + was) * (float(B[a]['b']) + now); g_ = float(R[back(q, 4)]['net']) * float(R[a]['net']) / float(R[back(q, 5)]['net']); k = [abs(f - Z.form[q]) > .006, abs(g_ - Z.S_growth[q]) > .006]; bad += sum(k); any(k) and print('  ', q, k, round(f, 2), Z.form[q], round(g_, 2), Z.S_growth[q])
print('second route: forecasts that differ', bad, 'of', 2 * len(Z))
sh = {q: float(R[q]['net']) / (float(B[back(q, 1)]['b']) + float(N[q]['net_notice'] or N[q]['net_release'])) for q in Z.index}; print('share booked per quarter:', {k: round(v, 3) for k, v in sh.items()})
later = pd.Series({'2025Q2': 2657.0, '2025Q3': 2343.7}); r = 2525 / (4252 + 2657.0) * (4458 + 2445); print('2025Q3 with the 2025Q2 sales as later restated:', round(r), 'v', round(Z.form['2025Q3'])); r = 2649 / (4458 + 2343.7) * (4314 + 2760); print('2025Q4 with the 2025Q3 sales as restated in that same notice:', round(r), 'v', round(Z.form['2025Q4']), 'actual 2791')
