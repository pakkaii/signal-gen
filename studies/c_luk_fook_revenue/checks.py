"""Later checks, all thought of AFTER the first score. They cannot change the verdict.   checks.py > out_checks.txt"""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'data/periods.csv', parse_dates=['update', 'results']); C = pd.read_csv(H / 'data/ctf_growth.csv', parse_dates=['notice']); C.index = pd.PeriodIndex(C.quarter, freq='Q')
out = ~P.half.between('2020-01', '2023-12'); last8 = P.index.isin(P.index[out][-8:]); miss = lambda s: (s / P.actual - 1).abs() * 100
def show(name, a, b, k=out): x, y = miss(a), miss(b); w = (x < y); print(f'{name:78} {int((w & k).sum())}/{int(k.sum())}, last 8 {int((w & last8 & k).sum())}, miss {x[k].mean():.2f} v {y[k].mean():.2f}')
peerday = P.half.map(lambda h: C.notice[pd.Period(h, 'M').asfreq('Q')]); d = (P['update'] - peerday).dt.days
print('Chow Tai Fook update before ours (days, + = earlier), counted halves:', d[out].describe()[['min', '50%', 'max']].to_dict(), '| earlier or same day in', int((d[out] >= 0).sum()), 'of 19')
R = [c for c in P if c.split('_')[0] in ('last', 'yearago', 'mix', 'growth', 'season2', 'avg2y', 'avg3', 'avg4', 'avg6')]; best = min(R, key=lambda c: miss(P[c])[out].mean())
print('hardest rival if Chow Tai Fook is left out:', best); show('main v it', P.main, P[best]); show('main v it, company number where printed', P.main, P.company.fillna(P[best]))
only = P.peer.where(peerday <= P['update'], P[best]); show('main v Chow Tai Fook only where its update was out by OUR forecast day', P.main, only); show('the same with company numbers', P.main, P.company.fillna(only))
show('Chow Tai Fook growth v ' + best, P.peer, P[best]); show('mean of main and Chow Tai Fook v Chow Tai Fook', (P.main + P.peer) / 2, P.peer); show('mean of both v Chow Tai Fook, company number where printed', (P.main + P.peer) / 2, P.company.fillna(P.peer)); show('mean of both v main', (P.main + P.peer) / 2, P.main)
s = P.company.fillna(P.peer); g = (miss(P.main) - miss(s))[out]; print('closest halves, our miss less rival miss in points:', {P.half[i]: round(v, 2) for i, v in g[g.abs() < 1.6].items()})
for a in (0, 1, 2, 3): show(f'main v rival, wins only if at least {a} point(s) nearer', P.main * 0 + P.actual * (1 + (miss(P.main) + a) / 100), s)
R2 = pd.read_csv(H / 'revenue.csv').set_index('half'); b = lambda h: f'{int(h[:4]) - 1}{h[4:]}'; w = R2.loc[[h for h in P.half if h >= '2024']]
print('licensed part (wholesale Mainland + licensing) of the year-ago base, counted halves:', {h: f'{(R2.wm[b(h)] + R2.lic[b(h)]) / R2.value[b(h)]:.0%}' for h in P.half[out]})
G = pd.read_csv(H / 'data/growth.csv'); G.index = pd.PeriodIndex(G.quarter, freq='Q')                 # which block goes wrong since 2024
print('miss by block, % of group revenue, forecast less actual')
for h in w.index:
    q = [pd.Period(h, 'M').asfreq('Q') - 1, pd.Period(h, 'M').asfreq('Q')]; o = R2.loc[b(h)]; n = R2.loc[h]; m = lambda c: 1 + G.loc[q, c].mean() / 100
    print(' ', h, 'Hong Kong %+.1f' % (((o.rh + o.wh) * m('rev_hk') - n.rh - n.wh) / n.value * 100), 'own Mainland %+.1f' % ((o.rm * m('rev_ml') - n.rm) / n.value * 100), 'licensed %+.1f' % (((o.wm + o.lic) * m('rsv_ml') - n.wm - n.lic) / n.value * 100))
