"""COSCO SHIPPING Holdings: forecasts and score. Rules: frozen_choices.json. Written before any revenue figure was put in a table.
Needs revenue.csv, shares.csv, ooil_quarters.csv (local, from read_ooil.py) and the ECB file in data/.   score.py > out_first.txt
Money in RMB million. Leads in calendar days between two HKEXnews dates; 0 = same evening, counted as lost."""
import io, pathlib, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; Q = pd.Period; nan = np.nan
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); assert R.index.is_unique and R.value.gt(0).all()
SH = pd.read_csv(H / 'shares.csv', parse_dates=['public']).sort_values('public')            # public, container, total (sales to outside customers, same unit)
N = pd.read_csv(H / 'ooil_quarters.csv', parse_dates=['date']); N.index = pd.PeriodIndex(N.quarter, freq='Q')
X = pd.read_csv(io.BytesIO(zipfile.ZipFile(next(H.glob('data/eurofxref-hist*.zip'))).open('eurofxref-hist.csv').read()), parse_dates=['Date']).set_index('Date').sort_index()
FX = (X.CNY / X.USD).dropna(); FX = FX.groupby(FX.index.to_period('Q')).mean()               # yuan per US dollar, average of the quarter's daily ECB fixings
O = N.rev / 1e3 * FX.reindex(N.index)                                                       # OOCL's liner revenue, RMB million
OY = N.rev_yearago / 1e3 * pd.Series([FX[q - 4] for q in N.index], N.index)
BULK, JOIN = Q('2016Q2'), Q('2018Q3')                                                       # first full quarter without bulk ships and with China Shipping's fleet; first quarter with OOIL inside
SKIP = {'2016Q1': 'bulk ships sold, China Shipping fleet hired in March', '2016Q2': 'base quarter is 2016Q1', '2018Q3': 'OOIL bought: first quarter inside the group'}
def rows(fd_of=None):
    out = []
    for q in pd.period_range('2015Q1', '2026Q3', freq='Q'):
        if str(q) in SKIP: print('not scored:', q, '-', SKIP[str(q)]); continue
        if q not in R.index or q not in N.index or q - 1 not in N.index: print('NO DATA:', q); continue
        fd = N.date[q]
        def v(k):                                                                           # parent's revenue in k on q's perimeter, if already printed on the forecast date
            if k not in R.index or R.release_date[k] > fd or (q > BULK and k < BULK): return nan
            return float(R.value[k]) + (float(O[k]) if k < JOIN <= q else 0)
        s = SH[SH.public <= fd]; a = float(s.container.iloc[-1] / s.total.iloc[-1]); g = O[q] / O[q - 1]; r1, r4, r5 = v(q - 1), v(q - 4), v(q - 5)
        yb = r4 if r4 == r4 else r1; gb = r4 * r1 / r5 if r4 == r4 and r5 == r5 else r1    # year-ago base from before the 2016 reshaping: fall back on last quarter
        out.append(dict(quarter=str(q), notice=fd.date(), results=R.release_date[q].date(), lead=(R.release_date[q] - fd).days, actual=float(R.value[q]), share=a, oocl=O[q], oocl_prev=O[q - 1],
            form=r1 * (a * g + 1 - a), F_all=r1 * g, F_addup=r1 + O[q] - O[q - 1] if q > JOIN else nan, F_yearago=r4 * O[q] / OY[q] * (r1 / O[q - 1]) / (r5 / O[q - 5]) if r5 == r5 and q - 5 in O.index else nan,
            S_last=r1, S_yearago=yb, S_growth=gb,
            x_last=r1 - O[q - 1], x_yearago=yb - (O[q - 4] if r4 == r4 else O[q - 1]), x_growth=(r4 - O[q - 4]) * (r1 - O[q - 1]) / (r5 - O[q - 5]) if r5 == r5 and q - 5 in O.index else r1 - O[q - 1]))
    return pd.DataFrame(out)
P = rows(); S = ['S_last', 'S_yearago', 'S_growth']; F = ['form', 'F_all', 'F_addup', 'F_yearago']; assert P[['form'] + S].notna().all().all(), P[P[['form'] + S].isna().any(axis=1)].to_string()
M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S}); yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); last8 = pd.Series(P.index >= len(P) - 8); pre = P.quarter < '2018Q3'
views = {'outside 2020-23': out, 'last 8': last8, 'before OOIL joined': pre, 'OOIL inside, to 2019': ~pre & (yr < 2020), '2024 on': yr > 2023, '2020-23': ~out, 'all': out | ~out,
         'outside, OOIL inside': out & ~pre, 'outside, without 2015': out & (yr > 2015), 'outside, not half-seen': out & (P.quarter != '2026Q3'), 'outside, lead above 0': out & (P.lead > 0)}
def rec(f, s, k, d=1., strict=True): e = (P[f] * d / P.actual - 1).abs() * 100; k = k & e.notna(); return int(((e < M[s]) & ((P.lead > 0) | (not strict)) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
hm = {s: round(M[s][out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); print(f'{len(P)} quarters, {P.quarter.iloc[0]} to {P.quarter.iloc[-1]}; {out.sum()} outside 2020-23. Average miss of the simple forecasts outside 2020-23: {hm}; hardest: {HARD}\n')
for s in [HARD] + [x for x in S if x != HARD]:
    print(f'== against {s} (a quarter without lead counts as lost)\n{"":26}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items(): print(f'{n:26}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    w = rec('form', s, out, strict=False); print(f'main form, quarters without lead scored on the miss alone: {w[0]}/{w[1]} outside 2020-23\n')
w, n, a, b = rec('form', HARD, out); w8, _, a8, b8 = rec('form', HARD, last8)
print(f'BAR: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}; last 8 {w8}/8, {a8:.2f} v {b8:.2f} ->', 'too few quarters' if n < 12 else 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip')
L = P.groupby(P.quarter.str[4:]).lead; print('\nlead days: shortest', P.lead.min(), 'median', P.lead.median(), '; counted quarters with none:', list(P.quarter[out & (P.lead <= 0)])); print(L.agg(['min', 'median', 'max']).to_string()); print('since 2021Q2:'); print(P[P.quarter >= '2021Q2'].groupby(P.quarter.str[4:]).lead.agg(['min', 'median', 'max']).to_string())
rise = np.sign(P.form - P.S_last) == np.sign(P.actual - P.S_last); print('rise or fall from last quarter called right:', f'{(rise & out).sum()}/{out.sum()} outside, {(rise & last8).sum()}/8 last 8')
print('forecast shifted by', {f'{d:+d}%': rec('form', HARD, out, 1 + d / 100)[:3] for d in (-3, -2, -1, 1, 2, 3)})
lo = [(rec('form', HARD, out & (P.index != i)), P.quarter[i]) for i in P.index[out]]; print('dropping one quarter: ratio of misses from', min((x[0][2] / x[0][3], x[1], x[0][:2]) for x in lo), 'to', max((x[0][2] / x[0][3], x[1], x[0][:2]) for x in lo))
print('\n== how much is adding up (OOIL inside the group, 2018Q4 on)')
I = ~pre; print('OOCL revenue / group revenue: %.1f%% on average, %.1f to %.1f%%' % ((P.oocl / P.actual * 100)[I].mean(), (P.oocl / P.actual * 100)[I].min(), (P.oocl / P.actual * 100)[I].max()))
XA = P.actual - P.oocl; print('Parent without OOCL (group revenue less OOCL revenue in yuan): the main form\'s miss in yuan is the same, as a share of the smaller figure:')
for n, k in {'outside 2020-23': out & I, 'last 8': last8, 'all': I}.items():
    e = ((P.form - P.oocl) / XA - 1).abs() * 100
    print(f'  {n:18} n={k.sum()}  main form {e[k].mean():.2f}; ' + '; '.join(f'{c} {((P[c] / XA - 1).abs() * 100)[k].mean():.2f} (won {int((e < (P[c] / XA - 1).abs() * 100)[k].sum())})' for c in ('x_last', 'x_yearago', 'x_growth')))
ch = pd.DataFrame({'rest': XA / P.x_last - 1, 'oocl': P.oocl / P.oocl_prev - 1})
for n, k in {'outside 2020-23': out & I, 'all': I}.items(): print(f'  change on the quarter, rest of the group against OOCL, {n}: correlation {ch[k].corr().iloc[0, 1]:.2f}')
t = P[['quarter', 'notice', 'results', 'lead', 'actual', 'share', 'form', HARD]].copy()
for c in ('form', HARD): t[c + ' %'] = (P[c] / P.actual - 1) * 100
t['won'] = np.where((M.form < M[HARD]) & (P.lead > 0), 'yes', np.where(M.form < M[HARD], 'closer, no lead', '')); print('\n' + t.round(2).to_string(index=False)); P.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
