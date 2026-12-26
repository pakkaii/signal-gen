"""Scores frozen_choices.json. Reads registrations.csv (quarter, U, mazda, W, T) and revenue.csv (quarter, actual, print_date, malaysia, philippines).
quarter = last month of the three, YYYY-MM. Usage: score.py [days after quarter end, default 11]"""
import json, pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; C = json.load(open(H / 'frozen_choices.json', encoding='utf8')); LAG = int(sys.argv[1]) if len(sys.argv) > 1 else 11
G = pd.read_csv(H / 'registrations.csv', index_col='quarter'); R = pd.read_csv(H / 'revenue.csv', index_col='quarter')
SH = 0.75; mon = lambda q, k: str(pd.Period(q, 'M') - 3 * k)
rows = []
for q in [str(p) for p in pd.period_range('2015-01', '2026-10', freq='3M')]:
    fd = pd.Period(q, 'M').end_time.normalize() + pd.Timedelta(days=LAG)
    def r(k, c='actual'):
        x = mon(q, k); return float(R.loc[x, c]) if x in R.index and pd.notna(R.loc[x, c]) and pd.Timestamp(R.loc[x, 'print_date']) <= fd else np.nan
    def g(k, c='U'): return float(G.loc[mon(q, k), c])
    or_ = lambda a, b: a if pd.notna(a) else b
    avg = lambda n: np.mean([r(k) for k in range(1, n + 1)])
    ratio = lambda c, col='actual': sum(r(k, col) for k in range(1, 5)) / sum(g(k, c) for k in range(1, 5))
    main = lambda c: SH * g(0, c) * ratio(c) + (1 - SH) * r(1)
    d = dict(quarter=q, forecast_date=fd.date(), results_date=R.loc[q, 'print_date'], actual=float(R.loc[q, 'actual']), main=main('U'))
    d |= dict(B_all=g(0) * ratio('U'), B_lastratio=r(1) * (SH * g(0) / g(1) + 1 - SH), B_plain=r(1) * g(0) / g(1), B_yago=r(4) * g(0) / g(4), B_mazda=main('mazda'))
    d |= dict(S_scout=r(4) * g(0) / g(4) * (r(1) / r(5)) / (g(1) / g(5)), S_weights=main('W'), S_segment=g(0) * ratio('U', 'malaysia') + r(1, 'philippines'))
    gr = r(4) * r(1) / r(5); step2 = r(8) / r(9)
    d |= dict(A_last=r(1), A_yago=r(4), A_growth=gr, A_season2=r(1) * np.mean([r(4) / r(5), or_(step2, r(4) / r(5))]), A_avg3=avg(3), A_avg4=avg(4), A_avg6=avg(6),
              A_avg2y=(r(4) + or_(r(8), r(4))) / 2, A_half=(r(1) + r(4)) / 2, A_half_growth=(r(1) + gr) / 2, A_avg4_yago=(avg(4) + r(4)) / 2, A_mix=(r(1) + r(4) + gr + avg(4)) / 4)
    T = lambda k: g(k, 'T'); ml, my = r(1) * T(0) / T(1), r(4) * T(0) / T(4); ma = T(0) * ratio('T')
    d |= dict(M_last=ml, M_yago=my, M_growth=my * (r(1) / r(5)) / (T(1) / T(5)), M_avg4=ma, M_main=main('T'), M_half=(ml + my) / 2, M_half_last=(ma + r(1)) / 2)
    rows.append(d)
P = pd.DataFrame(rows); FC = [c for c in P if c not in ('quarter', 'forecast_date', 'results_date', 'actual')]
A, M = [c for c in FC if c[:2] == 'A_'], [c for c in FC if c[:2] == 'M_']; B, S = [c for c in FC if c[:2] == 'B_'], [c for c in FC if c[:2] == 'S_']
P['lead'] = (pd.to_datetime(P.results_date) - pd.to_datetime(P.forecast_date)).dt.days
y = P.quarter.str[:4].astype(int); out = ~y.between(2020, 2023); E = P[FC].sub(P.actual, axis=0).div(P.actual, axis=0) * 100; X = E.abs()
print(f'{len(P)} quarters, counted {out.sum()}; missing cells:', {c: int(P[c].isna().sum()) for c in FC if P[c].isna().any()})
need = X[['main'] + A + M].notna().all(axis=1); assert need[out].all(), P.quarter[out & ~need].tolist()
rec = lambda f, s, mk: (int(((X[f] < X[s]) & (P.lead > 0))[mk & X[f].notna()].sum()), int((mk & X[f].notna()).sum()), X[f][mk & X[f].notna()].mean(), X[s][mk & X[f].notna()].mean())
last8 = P.index >= len(P) - 8; odd = [q for k in C['odd_quarters_kept_in_the_count'] if k != 'use' for q in k.split(', ')]
V = {'counted': out, 'last 8': pd.Series(last8), 'before 2020': y < 2020, '2024 on': y > 2023, 'counted, without 5 seen': out & ~P.quarter.isin(C['seen']['score_without']), 'counted, without 11 seen': out & ~P.quarter.isin(C['seen']['score_without_wide']),
     'counted, without all odd': out & ~P.quarter.isin(odd), **{f'counted, without {q}': out & (P.quarter != q) for q in odd}, '2020 to 2023': ~out, 'all': out | ~out}
print('\naverage miss %, counted / last 8 / before 2020 / 2024 on / 2020-23')
for c in FC: print(f'{c:15}' + ''.join(f'{X[c][V[k]].mean():9.2f}' for k in ('counted', 'last 8', 'before 2020', '2024 on', '2020 to 2023')))
hA = X[A + M][out].mean().idxmin(); hN = X[A][out].mean().idxmin(); hB = X[B][out].mean().idxmin()
def verdict(f, s, flip=0):
    w, n, a, b = rec(f, s, V['counted']); w8, n8, *_ = rec(f, s, V['last 8']); w -= flip
    if n < 12: return 'too few'
    return 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'caution' if a <= .9 * b and w / n >= .5 else 'skip'
for nm, s in (('GRADE A, hardest of all rivals', hA), ('GRADE A without whole-market rivals', hN), ('GRADE B, hardest shorter form', hB)):
    print(f'\n{nm}: {s} -> {verdict("main", s)}; one win flipped: {verdict("main", s, 1)}')
    for k, mk in V.items(): w, n, a, b = rec('main', s, mk); print(f'  {k:28}{w:3}/{n:<3} miss {a:6.2f} v {b:6.2f}')
print('\nother versions against', hA)
for f in B + S: w, n, a, b = rec(f, hA, out); w8, n8, a8, b8 = rec(f, hA, V['last 8']); print(f'  {f:12}{w:3}/{n:<3} {a:6.2f} v {b:6.2f}   last 8 {w8}/{n8} {a8:6.2f} v {b8:6.2f}   {verdict(f, hA)}')
print('\nmain against every rival, counted'); [print(f'  {s:14}{rec("main", s, out)[0]:3}/{out.sum()} last 8 {rec("main", s, V["last 8"])[0]}/8') for s in A + M]
ch = (P.actual / P.A_last - 1)[out]; cf = (P['main'] / P.A_last - 1)[out]; print(f'\ndirection from last quarter right {int((np.sign(ch) == np.sign(cf)).sum())}/{len(ch)}, correlation of changes {np.corrcoef(ch, cf)[0, 1]:.2f}')
print('lead days: shortest', P.lead.min(), 'median', P.lead.median())
t = P[['quarter', 'lead']].copy(); t['main %'] = E['main']; t[hA + ' %'] = E[hA]; t[hN + ' % '] = E[hN]; t['won'] = np.where(X['main'] < X[hA], 'yes', ''); print('\n' + t.round(1).to_string(index=False))
if LAG == 11: P.to_csv(H / 'data' / 'periods.csv', index=False)
