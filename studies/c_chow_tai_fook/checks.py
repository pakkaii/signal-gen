"""After the first score: how fragile is it? Nothing here changes the frozen verdict.   python checks.py > out_checks.txt"""
import contextlib, io, pathlib, runpy
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(str(H / 'score.py'))
P, M, R, G, out, l8c, l8 = (g[k] for k in ('P', 'M', 'R', 'G', 'out', 'last8c', 'last8')); back, quarters, local, vat = (g[k] for k in ('back', 'quarters', 'local', 'vat'))
def tally(f, r):
    e = (f / P.actual - 1).abs() * 100; w = e < r; return f'{int((w & out).sum())}/16, {e[out].mean():.2f} v {r[out].mean():.2f}; last 8 counted {int((w & l8c).sum())}, calendar {int((w & l8).sum())}'
def form(w1=.5, fx=True, tax=True):
    def one(h):
        b = back(h, 2); q = quarters(h); a = []
        for i in q:
            m = local(i); ms = pd.period_range(i.start_time, i.end_time, freq='M'); v = np.mean([(1 + vat(x - 12)) / (1 + vat(x)) for x in ms]) if G.kind[i] == 'rsv' else 1
            a.append((1 + G.ml[i] / 100) * (1 if not fx and not tax else m / v if not tax else v if not fx else m))
        return R.mainland[b] * np.dot([w1, 1 - w1], a) + R.other[b] * np.dot([w1, 1 - w1], [1 + G.other[i] / 100 for i in q])
    return P.half.map(one)
assert np.allclose(form(), P.form); mix = {s: M.S_company.fillna(M[s]) for s in ('S_avg2y', 'S_yearago', 'S_growth', 'S_last')}
print('Main form against each simple forecast, company number put in where printed:'); [print(f'  {s:10}', tally(P.form, m)) for s, m in mix.items()]
print('Against the plain one-line version (year ago x group till growth):', tally(P.form, M.F_plain))
print('Changes to the main form, scored against S_avg2y with company numbers (after the fact, for information):')
for n, a in {'first quarter weighs 40%': dict(w1=.4), 'first quarter weighs 60%': dict(w1=.6), 'no currency step': dict(fx=False), 'no VAT step': dict(tax=False), 'neither': dict(fx=False, tax=False)}.items(): print(f'  {n:26}', tally(form(**a), mix['S_avg2y']))
d = (M.S_mix - M.form)[out]; print('Margin of each counted half, points (company numbers in):', dict(zip(P.half[out], d.round(2))))
r = np.random.default_rng(1); W = [(((P.form * (1 + r.normal(0, s, 27)) / P.actual - 1).abs() * 100 < M.S_mix)) for s in [.01] * 4000]
print('With 1% random error in the forecast the count bar (12 of 16) holds in', f'{np.mean([(w & out).sum() >= 12 for w in W]):.0%}', 'and both last-8 bars in', f'{np.mean([(w & l8c).sum() >= 5 and (w & l8).sum() >= 5 for w in W]):.0%}', 'of 4,000 trials')
gap = {}
for h in R.index[4:]:
    b = back(h, 2); q = quarters(h)
    if h >= '2013-09': gap[h] = ((R.mainland[h] / R.mainland[b]) / np.mean([(1 + G.ml[i] / 100) * local(i) for i in q]) - 1, (R.other[h] / R.other[b]) / np.mean([1 + G.other[i] / 100 for i in q]) - 1)
T = pd.DataFrame(gap, index=['mainland', 'other']).T * 100; print('Revenue growth less what the till growth implies, points of level, by region:\n' + T.round(1).T.to_string())
c = T[T.index.isin(P.half[out])]; print('average size, counted halves:', c.abs().mean().round(2).to_dict())
