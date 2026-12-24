"""Fragility checks, written after the first score (out_first.txt). Nothing here changes the named form or the verdict."""
import pathlib, sys, contextlib, io
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
with contextlib.redirect_stdout(io.StringIO()): import score as S
P = S.P.copy(); P['yr'] = P.quarter.str[:4].astype(int); o = ~P.yr.between(2020, 2023); l8 = P.index >= len(P) - 8; R, L = S.R.actual, S.L; hn = S.hn
X = S.X; M = S.M; V = {v: g.set_index('month') for v, g in X.groupby('vintage')}
e = lambda s: (s / P.actual - 1) * 100
def line(n, s, rival=P.S_last, mask=None):
    m = (o if mask is None else mask) & s.notna(); a, b = e(s).abs(), e(rival).abs(); w = lambda k: f'{int((a[k] < b[k]).sum())}/{int(k.sum())}'
    print(f'{n:62} {w(m):>6} {a[m].mean():5.2f} v {b[m].mean():5.2f} | before 2020 {w(m & (P.yr < 2020))} {a[m & (P.yr < 2020)].mean():5.2f} v {b[m & (P.yr < 2020)].mean():5.2f} | 2024 on {w(m & (P.yr > 2023))} {a[m & (P.yr > 2023)].mean():5.2f} | last 8 {w(l8 & s.notna())} {a[l8].mean():5.2f}')
print('Halves outside 2020-23 against "same as last half": won, our miss v its miss'); line('named form', P.form)
def build(w=None, col='parts', months=None, ratio=2):
    out = []
    for q in P.quarter:
        p = hn(q); m = M.loc[p]; v = V[m.vintage]; k = int(m.last_month[4:]) - 6 * (p % 2) if months is None else (months if p % 2 == 0 else months + 1)
        s = v[col] if w is None else w(v); t = lambda n, k=6: s.reindex(S.months(n, k)).sum(); r = lambda n: R[n]
        hat = t(p, k) * t(p - 2) / t(p - 2, k); out.append(hat * sum(r(p - i) for i in range(1, ratio + 1)) / sum(t(p - i) for i in range(1, ratio + 1)))
    return pd.Series(out)
assert np.allclose(build(), P.form)
line('one month less of tests (to April; to November)', build(months=4)); line('two months less (to March; to October)', build(months=3))
# parts = car-like + 0.4 x motorcycle; units = every test once: rebuild other weights from today's file
d = pd.read_csv(H / 'data/csv/table52.csv', dtype={'YR_MTH': str}, encoding='utf-8-sig'); d = d[d.TEST_CENTRE_CODE.isin(['HKSM', 'NKTDS']) & d.NO_TEST_CONDUCT.notna()]
g = lambda q: d[q(d.TEST_TYPE)].groupby('YR_MTH').NO_TEST_CONDUCT.sum()
mc = g(lambda t: t.str.startswith('Motor')); one = g(lambda t: t.str.contains('Partial|Gradual')); two = g(lambda t: t.str.endswith('Combined Tests') | t.str.contains('Bus|Articulated|Medium')); wr = g(lambda t: t.str.contains('Written')); hk = d[(d.TEST_CENTRE_CODE == 'HKSM') & ~d.TEST_TYPE.str.contains('Written')].groupby('YR_MTH').NO_TEST_CONDUCT.sum()
assert np.allclose((one + 2 * two + .4 * mc), V['today'].parts)
for w in (0, .2, .6, .8, 1): line(f'motorcycle weight {w} (today\'s file)', build(lambda v, w=w: one + 2 * two + w * mc))
line('cars and larger only, combined test counts 1, motorcycle 0.4', build(lambda v: one + two + .4 * mc)); line('Hong Kong School of Motoring only, without New Kwun Tong', build(lambda v: hk)); line('computer written tests only', build(lambda v: wr))
line('newest half\'s ratio only', build(ratio=1)); line('last four halves\' ratio (from 2015)', build(ratio=4).where(P.quarter >= '2015'))
av = pd.Series([(R[hn(q) - 1] + R[hn(q) - 2]) / 2 for q in P.quarter]); line('no tests at all: average of the last two halves', av)
line('halfway between the named form and last half', (P.form + P.S_last) / 2)
line('named form, but only against last half x usual June/December step', P.form, pd.Series([R[hn(q) - 1] * np.mean([R[hn(q) - 2 * j] / R[hn(q) - 2 * j - 1] for j in (1, 2) if hn(q) - 2 * j - 1 in R.index]) for q in P.quarter]))
print('\nDirection against last half (outside 2020-23):', int((np.sign(P.form - P.S_last) == np.sign(P.actual - P.S_last))[o].sum()), 'of', int(o.sum()), '| against a year ago:', int((np.sign(P.form - P.S_yearago) == np.sign(P.actual - P.S_yearago))[o].sum()))
c = (P.actual / P.S_last - 1).abs(); top = o & (c >= c[o].nlargest(6).min()); line('six biggest moves', P.form, mask=top)
print('forecast below actual in', int((P.form < P.actual)[o].sum()), 'of', int(o.sum()), '| average signed miss', round(e(P.form)[o].mean(), 2))
T = pd.Series({n: V['today'].parts.reindex(S.months(n)).sum() for n in range(hn('2013H1'), hn('2026H1') + 1)}); r = R.reindex(T.index) / T * 1000
print('revenue per test part, HK$:', {S.hs(n): int(round(x)) for n, x in r.items()}); print('its change on the half before, average size', round((r.pct_change().abs() * 100).mean(), 1), '%')
y = pd.DataFrame({'tests': T / T.shift(2) - 1, 'revenue': R / R.shift(2) - 1}).dropna(); y['yr'] = [n // 2 for n in y.index]; q = y[~y.yr.between(2020, 2023)]
print('yearly growth of tests v revenue, correlation: all', round(y.tests.corr(y.revenue), 2), len(y), '| outside 2020-23', round(q.tests.corr(q.revenue), 2), len(q)); print((y[['tests', 'revenue']] * 100).round(1).rename(index=S.hs).T.to_string())
near = P[o & ((e(P.form).abs() - e(P.S_last).abs()).abs() < 1)]; print('decided by under 1 point:', [(a, round(x, 2), round(z, 2)) for a, x, z in zip(near.quarter, e(P.form)[near.index], e(P.S_last)[near.index])])
