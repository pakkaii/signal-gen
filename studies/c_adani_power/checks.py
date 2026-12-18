"""Extra checks the protocol asks of a result that meets the bars (score.py is left as first run; its output is score_first_run.txt).
1. Simple forecasts that know the capacity changes (year-ago and last-quarter figure scaled by installed capacity).
2. The record outside 2020-23 before the last 8 quarters, on its own.
3. Noise: random errors added to each quarter's station sum, 1,000 draws per size.
4. Sign of the recent misses, and the quarters the pass hangs on."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd, score
H = pathlib.Path(__file__).resolve().parent; P = score.P
ADD = [('2018Q1', 10440), ('2019Q4', 1370), ('2020Q4', 600), ('2022Q2', 1200), ('2023Q2', 800), ('2023Q3', 800), ('2024Q4', 600), ('2024Q4', 500), ('2025Q2', 600)]
# Mundra, Tiroda, Kawai, Udupi; Raipur; Raigarh; Mahan; Godda unit 1 and 2 (commissioned in Apr-Jun 2023 per Adani; unit split unverified);
# Pathadi; Dahanu (operated by Adani by Oct 2024, start date unverified); Butibori. Muthiara (49% held) left out.
cap = lambda q: sum(mw for s, mw in ADD if P(s) <= q)
d = score.build(); A = dict(zip(d.quarter.map(P), d.actual))
d['S_cap_yearago'] = [A[P(q)-4]*cap(P(q))/cap(P(q)-4) if P(q)-4 in A else np.nan for q in d.quarter]
d['S_cap_last'] = [A[P(q)-1]*cap(P(q))/cap(P(q)-1) if P(q)-1 in A else np.nan for q in d.quarter]
score.SIMPLE += ['S_cap_yearago', 'S_cap_last']
outside = d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
last8 = d.dropna(subset=['last_ratio']).tail(8)
print('1. With the capacity-aware simple forecasts added (wins, of, average miss %):')
for v, x in {'all': d, 'outside 2020-23': outside, 'last 8': last8}.items():
    s = score.score(x, 'last_ratio'); print(f"   {v:16} hardest {s['hardest']}: {s['wins_v_hardest']}/{s['of']}, miss {s['miss_pct']}% v {s['hardest_miss_pct']}%; fewest wins v any {s['min_wins']}")
    print('     ', {k: v_ for k, v_ in s['all'].items()})
pre = outside[~outside.quarter.isin(last8.quarter)]
s = score.score(pre, 'last_ratio', 'S_avg4'); print(f"2. Outside 2020-23, before the last 8: {s['wins_v_hardest']}/{s['of']} v S_avg4, miss {s['miss_pct']}% v {s['hardest_miss_pct']}%; fewest wins v any simple {s['min_wins']} of {s['n']}")
rng = np.random.default_rng(1)
print('3. Noise in the station sum (each quarter scaled by 1 + e, e normal with this spread; the ratio quarter gets its own draw):')
for sd in (0.01, 0.02, 0.03, 0.05):
    res = []
    for _ in range(1000):
        e = 1+rng.normal(0, sd, len(d)); x = d.copy(); x['last_ratio'] = d.last_ratio*e/np.r_[1, e[:-1]]
        o = x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]; l8 = x.dropna(subset=['last_ratio']).tail(8)
        so, sl = score.score(o, 'last_ratio', 'S_avg4'), score.score(l8, 'last_ratio', 'S_avg4')
        res.append(so['wins_v_hardest']/so['of'] >= 0.7 and sl['wins_v_hardest'] >= 5 and so['miss_pct'] < so['hardest_miss_pct'])
    print(f'   spread {sd:.0%}: bars still met in {np.mean(res):.0%} of draws')
m = (d.last_ratio-d.actual)/d.actual*100
print('4. Misses of the last 8 quarters (%):', ', '.join(f'{q} {v:+.1f}' for q, v in zip(d.quarter[-8:], m[-8:])))
pm = lambda c, x: (x[c]-x.actual).abs()/x.actual*100
close = outside[(pm('last_ratio', outside)-pm('S_avg4', outside)).abs() < 2].quarter.tolist()
print('   quarters outside 2020-23 where the margin over S_avg4 is under 2 points:', close)
