"""After the first score: how much one quarter matters, side view, what small errors do. No rule changed; reads out/periods.csv and the inputs."""
import numpy as np, pandas as pd
P = pd.read_csv('out/periods.csv'); a = P[P.out].reset_index(drop=True); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
B = 'S_last'
def line(d, n, f='form', b=B): w = m(d, f) < m(d, b); print(f'{n}: {w.sum()}/{len(d)} won, miss {m(d, f).mean():.2f} v {m(d, b).mean():.2f}')
line(a, 'all'); line(a, 'all, against S_price', b='S_price')
r = [(m(a.drop(i), 'form').mean(), m(a.drop(i), B).mean(), (m(a.drop(i), 'form') < m(a.drop(i), B)).mean(), a.quarter[i]) for i in a.index]
print('leave one out: worst own miss', max(r)[0:1], max(r)[3], '; smallest rival miss', min(r, key=lambda x: x[1])[1::2], '; lowest share won', round(min(x[2] for x in r), 3))
line(a[a.quarter != '2025Q2'], 'without 2025Q2'); line(a[~a.quarter.isin(['2025Q2', '2026Q3'])], 'without the two worst')
for n in range(4, 11): line(a.tail(n), f'last {n}')
print('misses, last 8 (forecast over actual %):', {q: round((f / x - 1) * 100, 1) for q, f, x in zip(a.quarter[-8:], a.form[-8:], a.actual[-8:])})
print('too high', (a.form > a.actual).sum(), 'too low', (a.form < a.actual).sum(), '; largest miss', round(m(a, 'form').max(), 1), '; median miss', round(m(a, 'form').median(), 2))
big = a[m(a, B) > 10]; line(big, 'quarters where revenue moved over 10%')
rng = np.random.default_rng(7)
for s in (2, 5, 10):
    w = [((a.form * (1 + rng.normal(0, s / 100, len(a))) / a.actual - 1).abs() < (a[B] / a.actual - 1).abs()).mean() for _ in range(2000)]; print(f'extra random error {s}%: share won {np.mean(w):.2f}, lowest 5% of runs {np.quantile(w, .05):.2f}')
# side view: quarters whose sold ounces were not seen in the early release, with the ounces of the results release
import runpy, sys, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): A = runpy.run_path('score.py')['A']
s = A[~A.early & A.form.notna()]; s = s[~s.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]; line(s, 'side view, sold ounces from the results release: ' + ' '.join(s.quarter))
line(pd.concat([a, s]), 'counted and side view together')
Z = pd.read_csv('ounces.csv').set_index('quarter'); print('early ounces against final:', {q: round((Z.early_ag[q] / Z.ag[q] - 1) * 100, 2) for q in a.quarter if Z.early_ag[q] != Z.ag[q]})
D = ['2015Q3', '2015Q4', '2017Q2', '2019Q1', '2019Q4', '2024Q4', '2025Q3']; line(a[~a.quarter.isin(D)], 'without the counted quarters whose early figures were pieced together or came from a repost or news summary')
print('lead over counted quarters: median', a.lead.median(), 'shortest', a.lead.min(), 'longest', a.lead.max())
line(a[a.quarter >= '2025Q2'], 'with base metals, 2025Q2 on'); line(a[a.quarter >= '2025Q2'], 'the same, no ratio', f='F_plain')
