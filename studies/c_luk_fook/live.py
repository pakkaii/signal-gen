"""Next live forecasts with stand-ins, and the main formula against the best simple fixed-lag rule.   live.py > out_live.txt"""
import io, contextlib, pathlib, types
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; m = types.ModuleType('s'); m.__file__ = str(H / 'score.py'); src = (H / 'score.py').read_text(encoding='utf-8').split("for c in ('lf', 'css'):\n    P = run(c)")[0]; exec(compile(src, 'score.py', 'exec'), m.__dict__)
def lag(c, h, L):
    f = lambda x: m.G.usd[m.months(x)].mean() / m.G.usd[m.months(x) - L].mean() - 1; X, Y, i = [], [], m.back(h)
    while pd.notna(m.gm(c, m.back(i))): X.append(f(i) - f(m.back(i))); Y.append(m.gm(c, i) - m.gm(c, m.back(i))); i = m.back(i)
    X, Y = np.array(X), np.array(Y); return m.gm(c, m.back(h)) + X @ Y / (X @ X) * (f(h) - f(m.back(h)))
P = pd.read_csv(H / 'periods.csv')
for c in ('lf', 'css'):
    p = P[P.company == c].reset_index(drop=True); out = p.counted == 'yes'; l8 = p.index.isin(p.index[out][-8:])
    for L in (3, 4, 5): x = p.half.map(lambda h: lag(c, h, L)); a, b = (p.form - p.actual).abs(), (x - p.actual).abs(); print(f'{c}: main formula against the fitted {L}-month price rule (picked after the score): {(a < b)[out].sum()}/{out.sum()}, miss {a[out].mean():.2f} v {b[out].mean():.2f}, last 8 {(a < b)[l8].sum()}/8')
G0 = m.G.copy(); last = G0.index[-1]
for c, h in (('css', '2026-12'), ('lf', '2027-03')):
    print(f'\n{c}, half to {h}. Last half {m.gm(c, m.back(h)):.1f}, a year ago {m.gm(c, m.back(h, 2)):.1f}')
    for ch in (-.1, 0, .1):
        G = G0.copy()
        for i in range(1, 7): G.loc[last + i] = [str(last + i)] + [G0[k][last] * (1 + ch) for k in G0.columns[1:]]
        m.G = G; r = dict(no_mix=m.formula(c, h, pd.Timestamp('2027-05-01'), mix=False)[0], O1=m.obvious(c, h, 0), O2=m.obvious(c, h, 1), lag4=lag(c, h, 4))
        if c == 'lf':
            for q in ('2026-12', '2027-03'): m.U.loc[q] = m.U.loc['2026-09']
            r['mix as in the September quarter'] = m.formula(c, h, pd.Timestamp('2027-05-01'))[0]
        else: h0, m.hedge = m.hedge, lambda *a: 0.; r['without the hedge piece'] = m.formula(c, h, pd.Timestamp('2027-05-01'))[0]; m.hedge = h0
        print(f'  gold from December at {1 + ch:.0%} of November (US$ {G0.usd[last] * (1 + ch):.0f}):', {k: round(float(v), 1) for k, v in r.items()})
