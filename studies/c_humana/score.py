"""Humana: forecasts and score. Rules: frozen_choices.json. Written before any reported figure was put in a table.
Needs members_monthly.csv, files.csv, steps.csv, revenue.csv, products.csv, annual_split.csv, guidance.csv.   score.py > out_first.txt"""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; Q = pd.Period; nan = np.nan; T = pd.Timestamp
def tab(f, dates): return pd.read_csv(H / f, parse_dates=dates)
R = tab('revenue.csv', ['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); assert R.index.is_unique and R.value.gt(0).all()
PR = tab('products.csv', ['public']); PR.index = pd.PeriodIndex(PR.period, freq='Q'); assert PR.index.is_unique
AS = tab('annual_split.csv', ['public']).sort_values('public'); G = tab('guidance.csv', ['issued']).sort_values('issued'); ST = tab('steps.csv', ['c_public', 'bid_public']).set_index('year')
M = pd.read_csv(H / 'members_monthly.csv'); M.index = pd.PeriodIndex(M.month, freq='M'); FI = pd.read_csv(H / 'files.csv').set_index('month'); K = ['ind', 'grp', 'pdp']
A = {q: M.loc[[q.asfreq('M', 'start') + i for i in range(3)]].select_dtypes('number').mean() for q in M.index.asfreq('Q').unique() if all(q.asfreq('M', 'start') + i in M.index for i in range(3))}
def fdate(q):
    m = q.asfreq('M', 'end'); s = pd.to_datetime(FI.server_date.get(str(m)), utc=True, errors='coerce')
    if pd.notna(s) and m.start_time <= s.tz_localize(None) <= m.end_time + pd.Timedelta(days=10): return s.tz_localize(None).normalize(), 'server date'
    return m.start_time + pd.Timedelta(days=14), 'timetable'
def products(b, fd):
    if b in PR.index and PR.public[b] <= fd: return PR.loc[b, K].astype(float), 'quarter'
    a = AS[AS.public <= fd]
    if len(a) and b in R.index and R.release_date[b] <= fd: return a.iloc[-1][K].astype(float) / float(a.iloc[-1].total) * float(R.value[b]), 'yearly split'
    return None, ''
rows = []
for q in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    b = q - 1
    if q not in A or b not in A or q not in R.index: print('not scored:', q); continue
    fd, how = fdate(q); v = lambda k, c='value': float(R[c][k]) if k in R.index and R.release_date[k] <= fd else nan
    y, first = q.year, q.quarter == 1; g = {k: A[q][k] / A[b][k] for k in K}; p1 = v(b); c = nan; s0 = {k: 1. for k in K}; add = {k: 0. for k in K}; sl = dict(s0)
    if first:
        if y in ST.index and ST.c_public[y] <= fd: c = float(ST.ma_change[y] + ST.coding_added[y]) / 100
        else: s0 = {k: nan for k in K}
        if y in ST.index and y - 1 in ST.index and ST.bid_public[y] <= fd:
            s0 = dict(ind=1 + c, grp=1 + c, pdp=ST.bid[y] / ST.bid[y - 1]); ds = (ST.bid[y] - ST.base_premium[y]) - (ST.bid[y - 1] - ST.base_premium[y - 1])
            add = {k: ds * 3 * A[q][k + '_d'] / 1e6 for k in ('ind', 'grp')} | {'pdp': 0.}
        else: s0 = {k: nan for k in K}
        r1, w1 = products(q - 4, fd); r0, w0 = products(q - 5, fd)
        sl = {k: (r1[k] / A[q - 4][k]) / (r0[k] / A[q - 5][k]) for k in K} if w1 == w0 == 'quarter' and q - 5 in A else {k: nan for k in K}
    r, src = products(b, fd); f = lambda gg, s, d: sum(r[k] * gg[k] * s[k] + d[k] for k in K) + p1 - r.sum() if r is not None else nan
    zero = {k: 0. for k in K}; one = {k: 1. for k in K}; cs = 1 + c if first else 1.
    gu = G[(G.year == y) & (G.issued <= fd)]; ytd = sum(v(Q(f'{y}Q{i}'), 'total_revenue') for i in range(1, q.quarter))
    guid = (gu.iloc[-1][['low', 'high']].astype(float).mean() - ytd) / (5 - q.quarter) - (v(b, 'total_revenue') - p1) if len(gu) else nan
    ma = (A[q].ind + A[q].grp) / (A[b].ind + A[b].grp)
    rows.append(dict(quarter=str(q), forecast=fd.date(), proof=how, results=R.release_date[q].date(), lead=(R.release_date[q] - fd).days, actual=R.value[q], split=src,
        form=f(g, s0, add), F_flat=f(g, {k: cs for k in K}, zero), F_laststep=f(g, sl, zero), F_total=p1 * ma * cs, control=f(one, s0, {k: x / g[k] for k, x in add.items()}),
        S_last=p1, S_yearago=v(q - 4), S_growth=v(q - 4) * p1 / v(q - 5), S_change=2 * p1 - v(q - 2), S_guid=guid))
P = pd.DataFrame(rows); S = ['S_last', 'S_yearago', 'S_growth', 'S_change', 'S_guid']; F = ['form', 'F_flat', 'F_laststep', 'F_total', 'control']
E = pd.DataFrame({c: (P[c] / P.actual - 1) * 100 for c in F + S}); X = E.abs(); yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); full = P[['form'] + S].notna().all(axis=1); cnt = out & full
last8 = P.index.isin(P.index[cnt][-8:]); fq = P.quarter.str.endswith('Q1')
views = {'COUNTED (outside 2020-23, guided)': cnt, 'last 8': last8, '2018 to 2019': cnt & (yr < 2020), '2024 on': cnt & (yr > 2023), '2020 to 2023': ~out & full, 'all guided quarters': full, '2017Q1 to 2018Q1 (no guidance)': yr.between(2017, 2018) & ~full, '2015 to 2016 (no split)': yr < 2017, 'counted, January to March only': cnt & fq, 'counted, other quarters': cnt & ~fq, 'all January to March': fq, 'counted, without 2025Q1': cnt & (P.quarter != '2025Q1'), 'counted, without 2026Q1': cnt & (P.quarter != '2026Q1')}
def rec(f, s, k, d=1.):
    e = ((P[f] * d / P.actual - 1) * 100).abs(); k = k & e.notna() & X[s].notna(); return int(((e < X[s]) & (P.lead > 0) & k).sum()), int(k.sum()), e[k].mean(), X[s][k].mean()
hm = {s: round(X[s][cnt].mean(), 2) for s in S}; HARD = min(hm, key=hm.get)
print(f'{len(P)} quarters, {P.quarter.iloc[0]} to {P.quarter.iloc[-1]}; counted: {cnt.sum()} ({", ".join(P.quarter[cnt])}). Average miss of the simple forecasts on them: {hm}; hardest: {HARD}\n')
for s in [HARD] + [x for x in S if x != HARD]:
    print(f'== against {s}\n{"":36}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items(): print(f'{n:36}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) if rec(f, s, k)[1] else f'{"-":>24}' for f in F))
    print()
w, n, a, b = rec('form', HARD, cnt); w8, n8, a8, b8 = rec('form', HARD, last8)
print(f'BAR: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}; last 8 {w8}/{n8}, {a8:.2f} v {b8:.2f} ->', 'too few quarters' if n < 12 else 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip')
print('\nlead days: shortest', P.lead[full].min(), 'median', P.lead[full].median(), 'by quarter of year', P[full].groupby(P.quarter.str[4:]).lead.agg(['min', 'median', 'max']).to_dict('index')); print('proof of forecast date, counted quarters:', P.proof[cnt].value_counts().to_dict())
side = np.sign(P.form - P.S_guid) == np.sign(P.actual - P.S_guid); rise = np.sign(P.form - P.S_last) == np.sign(P.actual - P.S_last)
print('right side of guidance:', f'{(side & cnt).sum()}/{cnt.sum()} counted, {(side & last8).sum()}/8 last 8; rise or fall from last quarter right: {(rise & cnt).sum()}/{cnt.sum()}, {(rise & last8).sum()}/8')
print('average signed miss, counted:', E.form[cnt].mean().round(2), 'last 8:', E.form[last8].mean().round(2)); print('forecast shifted by', {f'{d:+}%': tuple(np.round(rec('form', HARD, cnt, 1 + d / 100)[:3], 2).tolist()) for d in (-2, -1, -.5, .5, 1, 2)})
g = np.random.default_rng(1)
for z in (.005, .01): print(f'{z:.1%} random error in the forecast: average wins of {n}:', round(np.mean([((((P.form * (1 + g.normal(0, z, len(P)))) / P.actual - 1).abs() * 100 < X[HARD]) & cnt).sum() for _ in range(2000)]), 1))
lo = [(rec('form', HARD, cnt & (P.index != i)), P.quarter[i]) for i in P.index[cnt]]; print('dropping one quarter: ratio of misses from', min((round(x[0][2] / x[0][3], 2), x[1]) for x in lo), 'to', max((round(x[0][2] / x[0][3], 2), x[1]) for x in lo), '; wins from', min(x[0][0] for x in lo), 'to', max(x[0][0] for x in lo), 'of', n - 1)
t = P[['quarter', 'forecast', 'proof', 'results', 'lead', 'actual', 'form', HARD]].copy()
for c in F + S: t[c + ' %'] = E[c]
t['won'] = np.where((X.form < X[HARD]) & (P.lead > 0), 'yes', ''); print('\n' + t.round(2).to_string(index=False)); P.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
