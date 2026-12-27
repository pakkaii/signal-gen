"""Luk Fook half-year revenue: forecasts and score. Rules: frozen_choices.json. Written before any figure was read.
Needs revenue.csv, company_numbers.csv, data/growth.csv (local), data/gold.csv, data/ctf_growth.csv, data/eurofxref-hist.zip.   score.py > out_first.txt"""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan; Q = pd.Period
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']).set_index('half')        # value, rh, rm, wh, wm, lic: HK$ m
assert R.index.is_unique; seg = R.dropna(subset=['rh']); assert np.allclose(seg[['rh', 'rm', 'wh', 'wm', 'lic']].sum(axis=1), seg.value, atol=1)
G = pd.read_csv(H / 'data/growth.csv', parse_dates=['notice']); G.index = pd.PeriodIndex(G.quarter, freq='Q'); assert G.index.is_unique
C = pd.read_csv(H / 'data/ctf_growth.csv', parse_dates=['notice']); C.index = pd.PeriodIndex(C.quarter, freq='Q')
N = pd.read_csv(H / 'company_numbers.csv', parse_dates=['printed'])                         # half, printed, scope (half|year), low, high: growth in %
g0 = pd.read_csv(H / 'data/gold.csv'); g0.index = pd.PeriodIndex(g0.month, freq='M'); GOLD = g0.hkd
X = pd.read_csv(H / 'data/eurofxref-hist.zip', parse_dates=['Date']).set_index('Date').sort_index(); FX = (X.HKD / X.CNY).dropna(); FX = FX.groupby(FX.index.to_period('Q')).mean()
def back(h, n=1): y, m = int(h[:4]), int(h[5:]); k = 2 * y + (m == 9) - n; return f'{k // 2}-{"09" if k % 2 else "03"}'
def quarters(h): e = Q(h, 'M').asfreq('Q'); return [e - 1, e]
def price(h): e = Q(h, 'M'); return GOLD[pd.period_range(e - 5, e)].mean()
f = lambda q, c: 1 + G.at[q, c] / 100
def shops(q, c): return G.at[q, c] / G.at[q - 4, c]
def first(*x): return next((v for v in x if not np.isnan(v)), nan)
def growth(q, way='main'):                                                                    # (hk, own, licensed) factors for one quarter
    s = (lambda c: shops(q, c)) if way != 'noshops' else (lambda c: 1.)
    if way == 'sss': return f(q, 'sss_hk'), f(q, 'sss_ml'), f(q, 'sss_ml')
    hk = first(f(q, 'rev_hk'), f(q, 'sss_hk') * s('shops_hk')); own = first(f(q, 'rev_ml'), f(q, 'sss_ml') * s('shops_ml'))
    lic = first(f(q, 'rsv_ml'), first(f(q, 'sss_lic'), f(q, 'sss_ml')) * s('shops_lic'))
    if way == 'ownlic': lic = own
    if way == 'two': own = lic = first(f(q, 'rsv_ml'), f(q, 'sss_ml') * (G.shops_ml[q] + G.shops_lic[q]) / (G.shops_ml[q - 4] + G.shops_lic[q - 4]))
    if way == 'fx': own, lic = own * FX[q] / FX[q - 4], lic * FX[q] / FX[q - 4]
    return hk, own, lic
def blocks(b): r = R.loc[b]; return np.array([r.rh + r.wh, r.rm, r.wm + r.lic])
def form(h, way='main', use=(0, 1)): return float(blocks(back(h, 2)) @ np.mean([growth(quarters(h)[i], way) for i in use], axis=0))
def plain(h): return R.value[back(h, 2)] * np.mean([first(f(q, 'rsv_all'), f(q, 'rev_all'), f(q, 'sss_all')) for q in quarters(h)])
def peer(h, cut):
    q = quarters(h)
    if not all(i in C.index and C.notice[i] <= cut for i in q): return nan
    m = np.mean([1 + C.ml[i] / 100 for i in q]); o = np.mean([1 + C.other[i] / 100 for i in q]); return float(blocks(back(h, 2)) @ np.array([o, m, m]))
rows, h = [], '2013-09'
while h <= '2026-09':
    q = quarters(h); fd = G.notice[q[1]]; res = R.release_date[h]; cut = res - pd.Timedelta(days=5)
    r = lambda n: (float(R.value[back(h, n)]), price(back(h, n))); assert R.release_date[back(h)] <= fd and G.notice[q[0]] <= fd
    v = {n: r(n) for n in range(1, 7)}; p0 = price(h); d = {}
    for tag, e in (('', 0), ('_gold', 1), ('_halfgold', .5)):
        a = {n: x * (p0 / p) ** e for n, (x, p) in v.items()}                                 # each past half at this half's gold price
        d |= {'last' + tag: a[1], 'yearago' + tag: a[2], 'mix' + tag: (a[1] + a[2]) / 2, 'growth' + tag: a[2] * a[1] / a[3], 'season2' + tag: a[1] * (a[2] / a[3] + a[4] / a[5]) / 2,
              'avg2y' + tag: (a[2] + a[4]) / 2, 'avg3' + tag: np.mean([a[i] for i in (1, 2, 3)]), 'avg4' + tag: np.mean([a[i] for i in (1, 2, 3, 4)]), 'avg6' + tag: np.mean(list(a.values()))}
    co, n = nan, N[(N.half == h) & (N.printed <= cut)].sort_values('printed')
    if len(n): n = n.iloc[-1]; k = 1 + (n.low + n.high) / 200; co = v[2][0] * k if n.scope == 'half' or h[5:] == '09' else (v[2][0] + v[3][0]) * k - v[1][0]
    m = form(h); drift = v[1][0] / form(back(h)) if h > '2013-09' else nan
    rows.append(dict(half=h, update=fd.date(), results=res.date(), lead=(res - fd).days, actual=R.value[h], main=m, F_two=form(h, 'two'), F_plain=plain(h), F_drift=m * drift, B_noshops=form(h, 'noshops'), B_sss=form(h, 'sss'),
        B_ownlic=form(h, 'ownlic'), B_q1=form(h, use=(0,)), B_q2=form(h, use=(1,)), x_fx=form(h, 'fx'), **d, peer=peer(h, cut), company=co)); h = back(h, -1)
P = pd.DataFrame(rows); F = ['main', 'F_two', 'F_plain', 'F_drift', 'B_noshops', 'B_sss', 'B_ownlic', 'B_q1', 'B_q2', 'x_fx']; SH = ['F_two', 'F_plain'] + [x for x in F if x[0] == 'B']
A = list(d) + ['peer']; M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + A + ['company']})
out = ~P.half.between('2020-01', '2023-12'); assert len(P) == 27 and out.sum() == 19; assert (P.lead[out] >= 5).all() and M.loc[out, 'main'].notna().all()
full = M.loc[out, A].notna().all(); print('rivals without a number in some counted half (cannot be the hardest):', [a for a in A if not full[a]])
hm = M.loc[out, [a for a in A if full[a]]].mean().sort_values(); HARD = hm.index[0]; M['hard/company'] = M.company.fillna(M[HARD])
print('average miss, % of revenue, 19 counted halves, rivals:', hm.round(2).to_dict()); print('hardest:', HARD, '\nour forms:', M.loc[out, F].mean().round(2).to_dict(), '\n')
idx = P.index[out]; last8 = P.index.isin(idx[-8:]); late = P.half >= '2023-03'
views = {'counted, 19 halves': out, 'last 8 counted': last8, 'last 8 of the calendar': P.index >= 19, 'all 27': out | True, 'halves in 2020 to 2023': ~out, 'Sep 2013 to Sep 2019 (old wording)': out & ~late, 'Mar 2024 on (fuller wording)': out & late,
    'without Mar and Sep 2024': out & ~P.half.isin(['2024-03', '2024-09']), 'without Sep 2025': out & (P.half != '2025-09'), 'September halves only': out & (P.half.str[5:] == '09'), 'Mar and Sep 2026 only': P.half >= '2026-03', 'no company number': out & P.company.isna()}
def rec(a, s, k): e = M[a]; k = k & e.notna() & M[s].notna(); return int((e < M[s])[k].sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
for s in ['hard/company', HARD] + [x for x in ('yearago', 'mix', 'mix_gold', 'peer', 'company') if x != HARD]:
    print(f'== against {s}\n{"":36}' + ''.join(f'{a:>23}' for a in F[:4]))
    for n, k in views.items(): print(f'{n:36}' + ''.join('{:>5}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(a, s, k)) for a in F[:4]))
    print()
def label(w, n, w8, a, b): return 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip'
def grade(a, s, name):
    w, n, x, y = rec(a, s, out); w8 = rec(a, s, last8)[0]; g = label(w, n, w8, x, y); flip = [label(w - 1, n, w8 - 1, x, y), label(w - 1, n, w8, x, y)]
    if g == 'worth building' and flip != [g, g]: g = 'build with caution (worth building by the bars, but one flipped win ends it)'
    print(f'{name}: {a} v {s}: {w}/{n} = {w / n:.0%}, last 8 {w8}, miss {x:.2f} v {y:.2f} -> {g}')
grade('main', HARD, 'GRADE A, tally 1'); grade('main', 'hard/company', 'GRADE A, tally 2'); print('the worse of the two is the verdict')
sb = M.loc[out, SH].mean().sort_values(); grade('main', sb.index[0], 'GRADE B, our steps'); print('shorter forms:', sb.round(2).to_dict())
for a in SH + ['x_fx']: grade(a, 'hard/company', '  for information')
print('\nlead in days from update to results, counted:', P[out].groupby(P.half.str[5:]).lead.agg(['min', 'median', 'max']).to_dict('index'))
e = P.main / P.actual - 1; print('signed error, main: counted', f'{e[out].mean():+.2%}, to Sep 2019 {e[out & ~late].mean():+.2%}, Mar 2024 on {e[out & late].mean():+.2%}')
rise = np.sign(P.main - P.yearago) == np.sign(P.actual - P.yearago); print('up or down on a year ago called right:', f'{(rise & out).sum()}/19')
one = [(rec('main', 'hard/company', out & (P.index != i)), P.half[i]) for i in idx]; k = sorted((x[2] / x[3], h, x[0]) for x, h in one); print('dropping one half, our miss / rival miss: from', k[0], 'to', k[-1])
t = P[['half', 'update', 'results', 'lead', 'actual']].copy()
for c in ('main', 'F_drift', HARD, 'company'): t[c + ' miss %'] = ((P[c] / P.actual - 1) * 100).round(1)
t['counted'] = np.where(out, 'yes', ''); t['won'] = np.where(M.main < M['hard/company'], 'yes', ''); print('\n' + t.to_string(index=False)); P.to_csv(H / 'data/periods.csv', index=False, float_format='%.6g')
