"""After the first score: later rivals, other shares, part of the quarter only, missing-report quarters, price weights by quarter, live inputs. Nothing here changes the verdict."""
import pathlib, numpy as np, pandas as pd
import importlib.util
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'c_tan_chong_motor/data'
P = pd.read_csv(H / 'data/periods.csv'); R = pd.read_csv(H / 'revenue.csv', index_col='quarter').actual; G = pd.read_csv(H / 'registrations.csv', index_col='quarter')
m = lambda q, k: str(pd.Period(q, 'M') - 3 * k); y = P.quarter.str[:4].astype(int); out = (~y.between(2020, 2023)).values; l8 = P.index.values >= len(P) - 8; a = P.actual.values
x = lambda f: np.abs(np.asarray(f, float) / a - 1) * 100; X = {c: x(P[c]) for c in P.columns if c[:2] in ('A_', 'M_', 'B_', 'S_') or c == 'main'}
def show(n, f, riv='A_last', mk=out):
    e = x(f) if not isinstance(f, str) else X[f]; r = X[riv]; ok = ~np.isnan(e); o, l = mk & ok, l8 & ok
    print(f'  {n:44}{(e < r)[o].sum():3}/{o.sum():<3}{e[o].mean():6.2f} v {r[o].mean():6.2f}   last 8 {(e < r)[l].sum()}/8 {e[l].mean():6.2f} v {r[l].mean():6.2f}')
col = lambda c, k: np.array([G.loc[m(q, k), c] for q in P.quarter], float); rev = lambda k: np.array([R.get(m(q, k), np.nan) for q in P.quarter], float)
print('Later rivals without makes: average miss counted, last 8; quarters our formula wins')
g1 = rev(1) / rev(2); T0, T1 = col('T', 0), col('T', 1); best = {}
later = {'last + half the last change': rev(1) * (1 + (g1 - 1) / 2), 'last x (last / one before)': rev(1) * g1, 'half last, half average of 4': (rev(1) + (rev(1) + rev(2) + rev(3) + rev(4)) / 4) / 2, 'last, half moved by market': rev(1) * (.5 + .5 * T0 / T1),
         'last, quarter moved by market': rev(1) * (.75 + .25 * T0 / T1), 'last, half the usual season': (P.A_last + P.A_season2) / 2, 'median of all named rivals': P[[c for c in P if c[:2] in ('A_', 'M_')]].median(axis=1), 'average of last and median': (P.A_last + P[[c for c in P if c[:2] in ('A_', 'M_')]].median(axis=1)) / 2}
for n, f in later.items(): e = x(f); w = X['main'] < e; print(f'  {n:34}{e[out].mean():7.2f}{e[l8].mean():7.2f}   {w[out].sum()}/{out.sum()}, last 8 {w[l8].sum()}/8')
print('\nHardest rival on the last 8 only:'); s = min((c for c in X if c[:2] in ('A_', 'M_')), key=lambda c: X[c][l8].mean()); show('main against ' + s, 'main', s)
print('\nOther shares moved by cars (0.75 is the rule):'); U = [col('U', k) for k in range(5)]; av = sum(rev(k) for k in range(1, 5)) / sum(U[1:])
for sh in (.25, .5, .6, .75, .9, 1): show(f'share {sh}', sh * U[0] * av + (1 - sh) * rev(1))
print('\nWithout quarters that lean on the three reports missing from the site, or on assumed dates'); mk = out & ~P.quarter.isin(['2016-10', '2017-01', '2017-04', '2017-07', '2017-10', '2018-01', '2018-04']).values; show('main', 'main', mk=mk)
print('\nPrice weights and segment form:'); [show(n, n) for n in ('S_weights', 'S_segment', 'B_lastratio')]
# part of the quarter
spec = importlib.util.spec_from_file_location('ms', H / 'daily.py'); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d); K = d.K
def upto(days):      # cars of each quarter registered up to `days` before its end
    c = K[(K.end - K.date).dt.days >= days].groupby('q').size(); return c.reindex(G.index).fillna(0)
print('\nPart of the quarter only (this quarter scaled up by the last four quarters\' usual share reached by then):')
for dd, n in ((1, 'last day missing'), (3, 'last 3 days missing'), (5, 'last 5 days missing'), (10, 'last 10 days missing'), (31, 'about two months only'), (61, 'about one month only')):
    c = upto(dd); u = np.array([c[q] * sum(G.loc[m(q, k), 'U'] for k in range(1, 5)) / sum(c[m(q, k)] for k in range(1, 5)) for q in P.quarter]); show(n, .75 * u * av + .25 * rev(1))
print('\nPrice-weighted miss in 2026, %:', {q: round((f / b - 1) * 100, 1) for q, f, b in zip(P.quarter, P.S_weights, P.actual) if q >= '2025-10'})
print('\nRevenue per car, change on the quarter before, average size %:', round((pd.Series(R / G.U).dropna().pct_change().abs().loc['2015-01':].mean()) * 100, 1), '; index 2015 = 100 by year', ((R / G.U).groupby(lambda q: q[:4]).mean() / (R / G.U).loc['2015-01':'2015-10'].mean() * 100).round(0).to_dict())
print('\nMain form too high in', int((P['main'] > a)[out].sum()), 'of', out.sum(), 'counted quarters; last 8:', int((P['main'] > a)[l8].sum()))
big = out & (np.abs(a / P.A_last.values - 1) >= .15); print('quarters where revenue moved 15% or more:', big.sum(), 'won', (X['main'] < X['A_last'])[big].sum(), f"miss {X['main'][big].mean():.1f} v {X['A_last'][big].mean():.1f}")
n = K[(K.date >= '2026-11-01')]; print('\nNovember 2026 cars, by make:', n.groupby('maker').size().to_dict(), '; November 2025:', K[(K.date >= '2025-11-01') & (K.date < '2025-12-01')].groupby('maker').size().to_dict())
q4 = ['2026-01', '2026-04', '2026-07', '2026-10']; k = sum(R[q] for q in q4) / sum(G.U[q] for q in q4); (H / 'data/live.txt').write_text(f'forecast RM thousand for November 2026 to January 2027 = {0.75 * k:.3f} x cars + {0.25 * R["2026-10"]:.0f}\nlast-ratio form = {0.75 * R["2026-10"] / G.U["2026-10"]:.3f} x cars + {0.25 * R["2026-10"]:.0f}\n')
