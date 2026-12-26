"""Checks made AFTER the first score (score.py is unchanged). They cannot move the verdict."""
import numpy as np, pandas as pd, score as S
d = S.build(); R = [c for c in d if c.startswith('R_')]; print('rivals:', len(R))
F = d.dropna(subset=['MAIN']); out = F[~F.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])].copy(); l8 = out.tail(8)
print('1. What each form would have been graded, had it been the main one (after the fact):')
for f in ('MAIN', 'V_class', 'V_ratnagiri_held'):
    a = S.grade(out, f, R)[0]; h = min(a, key=lambda c: a[c][2]); b = S.grade(l8, f, R)[0]
    print(f"   {f:17} {a[h][0]}/{a[h][1]}, last 8 {b[h][0]}/8, miss {a[h][3]:.2f} v {a[h][2]:.2f}: {S.verdict(a[h][0], a[h][1], b[h][0], a[h][3], a[h][2])}; fewest wins v any rival {min(v[0]/v[1] for v in a.values()):.0%}")
    x = out[out.quarter != '2025Q2']; c = S.grade(x, f, R)[0]; hx = min(c, key=lambda k: c[k][2]); print(f"      without the partly seen quarter 2025Q2: {c[hx][0]}/{c[hx][1]}, {c[hx][3]:.2f} v {c[hx][2]:.2f}")
s = S.signal(); s.index = s.index.astype(str); x = d.set_index('quarter')
print('2. Reported / station sum, by class (why one joint ratio fails):')
q = [k for k in x.index if k in s.index]; t = pd.DataFrame({'thermal': x.thermal[q]/s['T'][q], 'hydro': x.hydro[q]/s.Hy[q], 'joint': x.actual[q]/s.S[q]}).round(3); t.index.name = 'quarter'
t.to_csv(S.H/'data/ratios.csv')          # stays local: with the station file it would give the reported figures back
for a, b in (('2018Q2', '2021Q3'), ('2021Q4', '2024Q4'), ('2025Q1', '2026Q3')): print('  ', a, b, 'lowest', t.loc[a:b].min().round(2).to_dict(), 'highest', t.loc[a:b].max().round(2).to_dict())
print('3. Quarter-to-quarter change in the ratio (average size, %), counted quarters:')
for a, b in (('2018Q3', '2019Q4'), ('2024Q1', '2026Q3')): print('  ', a, b, (t.pct_change().abs()*100).loc[a:b].mean().round(1).to_dict())
print('4. Direction against a year ago (counted):')
r = pd.read_csv(S.H/'data/revenue.csv').set_index('quarter'); A = r.thermal+r.hydro
ya = np.array([A[str(S.P(k)-4)] for k in out.quarter])
for f in ('MAIN', 'V_class', 'V_ratnagiri_held', 'R_mix_avg4_cap+avg2y_cap'): print(f'   {f}: right in', int((np.sign(out[f]-ya) == np.sign(out.actual-ya)).sum()), 'of', len(out))
pm = lambda f, z: ((z[f]/z.actual-1).abs()*100).mean()
print('5. Average miss 2024 to 2026 (11 quarters):', {f: round(pm(f, out[out.quarter > '2023Q4']), 2) for f in ('MAIN', 'V_class', 'V_ratnagiri_held', 'R_mix_avg4_cap+avg2y_cap')})
