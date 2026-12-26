"""Looks made AFTER the first score. None of them counts for the verdict."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; pi = lambda d: d.set_axis(pd.PeriodIndex(d.quarter, freq='Q'))
R = pi(pd.read_csv(H / 'revenue.csv')).motor; G = pi(pd.read_csv(H / 'registrations.csv')); P = pd.period_range('2014Q1', '2026Q3', freq='Q')
out = np.array([not 2020 <= p.year <= 2023 for p in P]); act = R[P].values; a4 = lambda x: np.array([x[p - 4:p - 1].mean() for p in P]); riv = np.abs(a4(R) / act - 1) * 100
def show(n, f):
    m = np.abs(f / act - 1) * 100; w = m < riv; new = np.array([p.year >= 2024 for p in P])
    print(f'{n:46}{w[out].sum():3} of {out.sum()}  miss {m[out].mean():.2f}; last 8 {w[-8:].sum()}, {m[-8:].mean():.2f}; 2024 on {w[new].sum()} of {new.sum()}, {m[new].mean():.2f}')
print('against the average of the last four quarters, miss', round(riv[out].mean(), 2))
W = lambda v, k: G.Perodua + v * G.Volvo + k * G.Volkswagen
f4 = lambda X: X[P].values * a4(R) / a4(X)
show('main form (Volvo 20, Volkswagen 4)', f4(W(20, 4)))
for v, k in [(5, 3), (10, 4), (10, 2), (30, 4), (20, 8), (20, 0)]: show(f'weights Volvo {v}, Volkswagen {k}', f4(W(v, k)))
for s in (.8, .6, .4): show(f'{s:.0%} of revenue moves with registrations', a4(R) * (s * W(20, 4)[P].values / a4(W(20, 4)) + 1 - s))
o = G.all_makes - G.Perodua - G.Volvo - G.Volkswagen; show('makes the group does not sell', f4(o.astype(float)))
x = np.log(W(20, 4)[P].values / a4(W(20, 4))); z = np.log(o[P].values / a4(o)); y = np.log(act / a4(R)); k = out
print('correlation with revenue against its last four, counted: brands sold', round(np.corrcoef(x[k], y[k])[0, 1], 2), '; other makes', round(np.corrcoef(z[k], y[k])[0, 1], 2))
e = f4(W(20, 4)) / act - 1; q4 = np.array([p.quarter for p in P]); print('forecast minus reported, average % by quarter of the year, counted:', {q: round(e[out & (q4 == q)].mean() * 100, 1) for q in (1, 2, 3, 4)}); print('forecast too high in', int((e[out] > 0).sum()), 'of', out.sum())
