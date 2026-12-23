"""After review: (1) each company against each simple forecast; which is hardest on the scored periods; (2) how much error the wins survive. Changes no score."""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']; rng = np.random.default_rng(1)
for c in ('geely', 'eastern', 'airchina', 'cathay'):
    P = pd.read_csv(H / f'out_{c}/periods.csv'); O, L = P[P.out].reset_index(drop=True), P.tail(8); m = lambda d, x: ((d[x] / d.actual - 1).abs() * 100)
    print(f'\n{c}: hardest on the {len(O)} scored periods outside 2020-23:', min(S, key=lambda s: m(O, s).mean()), '| on the last 8:', min(S, key=lambda s: m(L, s).mean()))
    for s in S: print(f'  {s:10} outside {(m(O, "form") < m(O, s)).sum():2}/{len(O)}  {m(O, "form").mean():5.2f} v {m(O, s).mean():5.2f} | last 8 {(m(L, "form") < m(L, s)).sum()}/8  {m(L, "form").mean():5.2f} v {m(L, s).mean():5.2f}')
    f = lambda k: [int(((k * d.form / d.actual - 1).abs() * 100 < m(d, 'bar')).sum()) for d in (O, L)]
    print('  all forecasts shifted (outside, last 8):', {f'{x:+d}%': f(1 + x / 100) for x in (-3, -2, -1, 1, 2, 3)})
    for sd in (1, 2, 3):
        ok = 0
        for _ in range(2000):
            e = pd.Series(1 + rng.normal(0, sd / 100, len(P)), index=P.index); w = (e * P.form / P.actual - 1).abs() * 100 < m(P, 'bar'); ok += (w[P.out].mean() >= .7) and w.tail(8).sum() >= 5
        print(f'  random error of {sd}% (one standard deviation) added: both win bars still met in {ok / 20:.0f}% of 2,000 runs')
