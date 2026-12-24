"""Pakistan State Oil: petroleum products sales from tonnes x pump price. Rules: frozen_choices.json (and frozen_amendment.json).
Written before any tonnes, price, tax rate or reported figure was collected. Inputs: revenue.csv, tonnes.csv, prices.csv, gst.csv, fo_prices.csv."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan; Q = pd.Period
LT = dict(ms=1351, hsd=1190, sko=1250)
R = pd.read_csv(H / 'revenue.csv', parse_dates=['results_date', 'public_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q')   # petroleum (Rs m), results_date, public_date
M = pd.read_csv(H / 'tonnes.csv', parse_dates=['news_date']); M.index = pd.PeriodIndex(M.month, freq='M')      # kt: pso, ind, ind_ms, ind_hsd, ind_fo, pso_ms, pso_hsd, pso_fo; news_date; flag
assert R.index.is_unique and M.index.is_unique
# daily prices before sales tax
D = pd.date_range('2017-01-01', '2026-12-24')
def daily(df, c): s = df.dropna(subset=[c]).set_index("date")[c]; s = s[~s.index.duplicated(keep="last")].sort_index(); return s.reindex(s.index.union(D)).sort_index().ffill().reindex(D)
P = pd.read_csv(H / 'prices.csv', parse_dates=['date']); G = pd.read_csv(H / 'gst.csv', parse_dates=['date']); F = pd.read_csv(H / 'fo_prices.csv', parse_dates=['date']).sort_values('date')
X = pd.DataFrame({k: daily(P, k) / (1 + daily(G, k) / 100) for k in ('ms', 'hsd', 'sko')}); X['sko'] = X.sko.fillna(X.hsd)
hsd_t = X.hsd * LT['hsd']; F = F[F.date.isin(D)].copy(); F['ratio'] = F.price.values / hsd_t.reindex(F.date).values
f = daily(F, 'price'); last = pd.Series(F.date.values, index=F.date).groupby(level=0).last().reindex(D).ffill()
k = pd.Series(F.groupby('date').ratio.mean().rolling(8).mean()).reindex(D).ffill()
X['fo'] = np.where((D - pd.DatetimeIndex(last)).days <= 60, f, k * hsd_t)
qx = X.groupby(D.to_period('Q')).mean()
cnt = M.groupby(M.index.asfreq('Q')).size(); U = M.groupby(M.index.asfreq('Q'))[['pso', 'ind', 'ind_ms', 'ind_hsd', 'ind_fo', 'pso_ms', 'pso_hsd', 'pso_fo']].sum(min_count=3)[cnt == 3]
def worth(q, ms, hsd, fo, tot): p = qx.loc[q]; return (ms * p.ms * LT['ms'] + hsd * p.hsd * LT['hsd'] + fo * p.fo + (tot - ms - hsd - fo) * p.sko * LT['sko']) / tot
A = pd.Series({q: worth(q, u.ind_ms, u.ind_hsd, u.ind_fo, u.ind) for q, u in U.iterrows()}).reindex(U.index); V = U.pso * A
def own(q):
    u = U.loc[q]
    if pd.isna(u.pso_ms) or pd.isna(u.pso_hsd): return nan
    rest = u.pso - u.pso_ms - u.pso_hsd; o = u.ind - u.ind_ms - u.ind_hsd
    fo = u.pso_fo if pd.notna(u.pso_fo) else rest * u.ind_fo / o
    return u.pso * worth(q, u.pso_ms, u.pso_hsd, fo, u.pso)
rows, skipped = [], []
for p in pd.period_range('2018Q3', '2026Q3', freq='Q'):
    if 2020 <= p.year <= 2023: continue
    l, y, z = p - 1, p - 4, p - 5
    if p not in R.index or l not in R.index or p not in V.index or l not in V.index or pd.isna(V[p]) or pd.isna(V[l]): skipped.append(str(p)); continue
    fd = max(M.news_date[p.asfreq('M', 'end')], R.public_date[l]); v = lambda q: float(R.petroleum[q]) if q in R.index and R.public_date[q] <= fd else nan
    r = v(l); g = lambda s, q=l: s[p] / s[q]; o = (own(p), own(l))
    rows.append(dict(quarter=str(p), forecast_date=fd, results_date=R.results_date[p], actual=float(R.petroleum[p]), form=r * g(V),
        F_tonnes=r * g(U.pso), F_ownmix=r * (o[0] / o[1] if pd.notna(o[0]) and pd.notna(o[1]) else g(V)),
        F_yago=v(y) * V[p] / V[y] * (r / v(z)) / (V[l] / V[z]) if y in V.index and z in V.index else nan,
        S_last=r, S_yearago=v(y), S_growth=v(y) * r / v(z), S_avg2y=(v(y) + v(p - 8)) / 2, S_price=r * (g(qx.ms) + g(qx.hsd)) / 2,
        X_mixprice=r * g(A), X_industry=r * g(U.ind) * g(A), flagged=bool(M[(M.index.asfreq('Q') == p) | (M.index.asfreq('Q') == l)].flag.notna().any()), own=bool(pd.notna(o[0]) and pd.notna(o[1]))))
T = pd.DataFrame(rows); T['lead'] = (T.results_date - T.forecast_date).dt.days; miss = lambda c, d=T: (d[c] / d.actual - 1).abs() * 100
S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_price']; C = T.dropna(subset=S); hm = {s: round(miss(s, C).mean(), 2) for s in S}; HARD = min(hm, key=hm.get)
print(len(T), 'quarters scored; not scored:', skipped); print(f'average miss of the simple forecasts on {len(C)} quarters:', hm, '-> hardest:', HARD)
T['last8'] = T.index >= len(T) - 8
views = {'all scored': T.quarter > '', '2024 on': T.quarter >= '2024', '2018-2019': T.quarter < '2020', 'last 8': T.last8, 'no flagged tonnes': ~T.flagged, 'own mix known': T.own}
def rec(c, s, d): d = d.dropna(subset=[c, s]); a, b = miss(c, d), miss(s, d); return int(((a < b) & (d.lead > 0)).sum()), len(d), a.mean(), b.mean()
out = []
for s in [HARD] + [x for x in S if x != HARD] + ['X_mixprice', 'X_industry']:
    print(f'\n== against {s}\n{"":20}' + ''.join(f'{c:>24}' for c in ['form', 'F_tonnes', 'F_ownmix', 'F_yago']))
    for n, m in views.items():
        line = f'{n:20}'
        for c in ['form', 'F_tonnes', 'F_ownmix', 'F_yago']:
            w, k_, a, b = rec(c, s, T[m]); out.append(dict(against=s, view=n, forecast=c, wins=w, of=k_, miss=a, rival=b)); line += f'{w:>5}/{k_:<3}{a:6.2f} v{b:6.2f} ' if k_ else f'{"-":>24}'
        print(line)
def bar(s):
    w, n, a, b = rec('form', s, T); w8, n8, a8, b8 = rec('form', s, T[T.last8]); f_ = lambda w, w8: n >= 12 and w / n >= .7 and w8 >= 5 and a < b and a8 < b8
    v = 'meets every bar' if f_(w, w8) else 'too few' if n < 12 else 'caution' if a <= .9 * b and w / n >= .5 else 'skip'
    print(f'BAR against {s}: {w}/{n} = {w/n:.0%}, last 8 {w8}/{n8} ({a8:.2f} v {b8:.2f}), miss {a:.2f} v {b:.2f} -> {v}; with one win flipped: {"holds" if f_(w-1, w8-1) else "fails"}')
print(); bar(HARD); bar('S_price') if HARD != 'S_price' else None
print('lead days: shortest', T.lead.min(), 'median', T.lead.median(), '; no lead:', list(T[T.lead <= 0].quarter))
t = T[['quarter', 'forecast_date', 'results_date', 'lead', 'actual', 'form']].copy()
for c in ['form', HARD, 'S_price', 'X_mixprice', 'F_tonnes', 'F_ownmix']: t[c + ' %'] = (T[c] / T.actual - 1) * 100
t['won'] = np.where((miss('form') < miss(HARD)) & (T.lead > 0), 'yes', ''); print('\n' + t.round(1).to_string(index=False))
name = 'periods_first.csv' if '--first' in sys.argv else 'periods.csv'; T.to_csv(H / name, index=False, float_format='%.6g'); pd.DataFrame(out).to_csv(H / name.replace('periods', 'scores'), index=False, float_format='%.4g')
print('\nprice per tonne by quarter (Rs, before sales tax):\n', (qx.assign(ms=qx.ms*1351, hsd=qx.hsd*1190, sko=qx.sko*1250).loc[[q for q in U.index]]).round(0).to_string())
