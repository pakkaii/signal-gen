"""Thought of AFTER the first score; none of it counts for the verdict. Plain rivals that use the same peaks, single quarters left out, chance."""
import sys, contextlib, io, math
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import score as s
from score import T, U, base, R, P, months, C, PQ
D = s.X.copy(); q = [s.Q(x, freq='Q') for x in D.quarter]; fd = pd.to_datetime(D.forecast_date)
def norm(k, n): return [np.mean([P[m - 12 * i] for i in range(1, n + 1)]) for m in months(k)]
b = lambda k, f: base(k - 4, f) / U(k - 4, R.results_date[k - 4])
D['R_normal3'] = [b(k, f) * U(k, f, norm(k, 3)) for k, f in zip(q, fd)]      # last year's own peak corrected to a 3-year average; nothing of the new quarter
D['R_peakonly'] = [float(R.actual[k - 4]) * PQ(k) / PQ(k - 4) for k in q]     # year ago x change in peak, no rates
D['R_run_normal3'] = [U(k, f, norm(k, 3)) * np.mean([base(j, f) / U(j, R.results_date[j]) for j in (k - 4, k - 3, k - 2, k - 1)]) for k, f in zip(q, fd)]
def line(d, a, r): x, y = T.miss(d, a), T.miss(d, r); return f'{int((x < y).sum())}/{len(d)} {x.mean():.2f} v {y.mean():.2f}'
o, l = D[D.out], D[D.last8]
for r in ['R_normal3', 'R_peakonly', 'R_run_normal3', 'F_run', 'F_half']: print(f'form against {r:14} outside {line(o, "form", r):24} last 8 {line(l, "form", r)}')
for r in ['R_normal3', 'R_peakonly', 'R_run_normal3']: print(f'{r:14} against S_rate: outside {line(o, r, "S_rate"):24} last 8 {line(l, r, "S_rate")}')
print('F_run against R_run_normal3: outside', line(o, 'F_run', 'R_run_normal3'), 'last 8', line(l, 'F_run', 'R_run_normal3'))
for x in ['2018Q1', '2025Q4', '2017Q3', '2019Q2']: print('without', x, line(o[o.quarter != x], 'form', 'S_rate'), '| last 8', line(l[l.quarter != x], 'form', 'S_rate'))
g = T.miss(o, 'S_rate') - T.miss(o, 'form'); print('gain per quarter, points of miss, largest first:', dict(zip(o.quarter, g.round(2))) if len(g) < 30 else '')
top = g.sort_values(ascending=False).index[:3]; print('three best quarters out:', line(o.drop(top), 'form', 'S_rate'), list(o.quarter[top]))
n = len(o); w = int((g > 0).sum()); print(f'chance of {w} or more of {n} by coin toss: {sum(math.comb(n, i) for i in range(w, n + 1)) / 2 ** n:.2f}; one win flipped: {(w - 1) / n:.0%}')
print('median miss outside: form', round(T.miss(o, 'form').median(), 2), 'S_rate', round(T.miss(o, 'S_rate').median(), 2))
x = (o.peak_growth); y = (o.actual / o.S_rate - 1) * 100; print('slope of revenue on peak growth, outside:', round(np.polyfit(x, y, 1)[0], 2), 'corr', round(np.corrcoef(x, y)[0, 1], 2)); r = D[D.quarter >= '2024']; print('2024 on: slope', round(np.polyfit(r.peak_growth, (r.actual / r.S_rate - 1) * 100, 1)[0], 2), 'corr', round(np.corrcoef(r.peak_growth, (r.actual / r.S_rate - 1) * 100)[0, 1], 2))
print('last 8 signed miss %:', dict(zip(l.quarter, ((l.form / l.actual - 1) * 100).round(1))))
