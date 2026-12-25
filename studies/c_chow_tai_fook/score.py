"""Chow Tai Fook: forecasts and score. Rules: frozen_choices.json. Written before any figure was put in a table.
Needs revenue.csv, company_numbers.csv, data/growth.csv (local) and data/eurofxref-hist.zip.   score.py > out_first.txt"""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan; Q = pd.Period
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']).set_index('half'); assert R.index.is_unique and np.allclose(R.mainland + R.other, R.value, atol=.25)
G = pd.read_csv(H / 'data/growth.csv', parse_dates=['notice']); G.index = pd.PeriodIndex(G.quarter, freq='Q'); assert G.index.is_unique
N = pd.read_csv(H / 'company_numbers.csv', parse_dates=['printed'])          # half, printed, scope (half|year), low, high (growth, %)
X = pd.read_csv(H / 'data/eurofxref-hist.zip', parse_dates=['Date']).set_index('Date').sort_index(); FX = (X.HKD / X.CNY).dropna(); FX = FX.groupby(FX.index.to_period('Q')).mean()
def vat(m): return .17 if m < Q('2018-05', 'M') else .16 if m < Q('2019-04', 'M') else .13
def back(h, n=1):                                                             # n halves earlier; halves are named by their last month
    y, m = int(h[:4]), int(h[5:]); k = 2 * y + (m == 9) - n; return f'{k // 2}-{"09" if k % 2 else "03"}'
def quarters(h): e = Q(h, 'M').asfreq('Q'); return [e - 1, e]
def local(q):                                                                 # yuan growth incl. VAT -> HK$ growth without VAT
    if G.kind[q] == 'revenue': return 1.
    ms = pd.period_range(q.start_time, q.end_time, freq='M'); v = np.mean([(1 + vat(m - 12)) / (1 + vat(m)) for m in ms])
    return v * (FX[q] / FX[q - 4] if G.basis[q] == 'local' else 1)
def main(h): b = back(h, 2); q = quarters(h); return R.mainland[b] * np.mean([(1 + G.ml[i] / 100) * local(i) for i in q]) + R.other[b] * np.mean([1 + G.other[i] / 100 for i in q])
def plain(h):
    b = back(h, 2); q = quarters(h); g = [G.group[i] for i in q]
    if np.isnan(g).any(): g = [(R.mainland[b] * G.ml[i] + R.other[b] * G.other[i]) / R.value[b] for i in q]
    return R.value[b] * (1 + np.mean(g) / 100)
rows, h = [], '2013-09'
while h <= '2026-09':
    q = quarters(h); fd = G.notice[q[1]]; v = lambda n: float(R.value[back(h, n)]) if back(h, n) in R.index and R.release_date[back(h, n)] <= fd else nan
    assert G.notice[q[0]] <= fd and not np.isnan(v(1)) and not np.isnan(v(2)); last = back(h); co = nan
    n = N[(N.half == h) & (N.printed <= fd)].sort_values('printed')
    if len(n): n = n.iloc[-1]; g = 1 + (n.low + n.high) / 200; co = v(2) * g if n.scope == 'half' or h[5:] == '09' else (v(2) + v(3)) * g - v(1)
    drift = v(1) / main(last) if last >= '2013-09' else nan
    rows.append(dict(half=h, update=fd.date(), results=R.release_date[h].date(), lead=(R.release_date[h] - fd).days, actual=R.value[h], form=main(h), F_plain=plain(h), F_drift=main(h) * drift, F_half=main(h) * drift ** .5,
        S_last=v(1), S_yearago=v(2), S_growth=v(2) * v(1) / v(3), S_avg2y=(v(2) + v(4)) / 2, S_company=co)); h = back(h, -1)
P = pd.DataFrame(rows); S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']; F = ['form', 'F_plain', 'F_drift', 'F_half']; assert len(P) == 27 and P.form.notna().all()
M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S + ['S_company']})
pan = P.half.between('2020-03', '2024-03'); given = P.half.isin(['2013-09', '2014-03']); out = ~pan & ~given; assert out.sum() == 16
last8c = P.index.isin(P.index[out][-8:]); last8 = P.index >= len(P) - 8
hm = {s: round(M[s][out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); M['S_mix'] = M.S_company.fillna(M[HARD]); assert M.loc[out, S].notna().all().all()
views = {'counted (outside 2020-23)': out, 'last 8 counted': last8c, 'last 8 of the calendar': last8, 'Sep 2014 to Sep 2019': out & (P.half < '2020'), 'Sep 2024 on': out & (P.half > '2024'), 'pandemic halves': pan, 'all 27': out | ~out,
    'counted, plus Mar 2024': out | (P.half == '2024-03'), 'counted, plus Sep 2013, Mar 2014': out | given, 'counted, not half-seen': out & ~P.half.isin(['2025-09', '2026-09']), 'counted, Sep 2018 on': out & (P.half >= '2018-09'), 'counted, no company number': out & P.S_company.isna(), 'counted, with company number': out & P.S_company.notna()}
def rec(f, s, k, d=1.): e = (P[f] * d / P.actual - 1).abs() * 100; k = k & e.notna() & M[s].notna(); return int(((e < M[s]) & (P.lead > 0) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
print(f'{len(P)} halves, {P.half.iloc[0]} to {P.half.iloc[-1]}; {out.sum()} counted. Average miss of the simple forecasts on the counted halves: {hm}; hardest: {HARD}\n')
for s in ['S_mix', HARD] + [x for x in S if x != HARD] + ['S_company']:
    print(f'== against {s}' + (f' (= {HARD}, or the company\'s own number where it printed one)' if s == 'S_mix' else '') + f'\n{"":34}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items(): print(f'{n:34}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    print()
def verdict(s):
    w, n, a, b = rec('form', s, out); w8, w8c = rec('form', s, last8)[0], rec('form', s, last8c)[0]
    r = 'worth building' if w / n >= .7 and min(w8, w8c) >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip'
    print(f'BAR against {s}: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}; last 8 counted {w8c}/8, last 8 calendar {w8}/8 -> {r}')
verdict(HARD); verdict('S_mix'); print('the worse of the two is the verdict')
print('\nlead days: shortest', P.lead.min(), 'median', P.lead.median(), 'longest', P.lead.max(), '| by half', P.groupby(P.half.str[5:]).lead.agg(['min', 'median', 'max']).to_dict('index'))
rise = np.sign(P.form - P.S_yearago) == np.sign(P.actual - P.S_yearago); print('rise or fall on a year ago called right:', f'{(rise & out).sum()}/{out.sum()} counted')
e = P.form / P.actual - 1; print('average signed error, counted:', f'{e[out].mean():+.2%};', 'to Mar 2018', f'{e[out & (P.half <= "2018-03")].mean():+.2%};', 'Sep 2018 on', f'{e[out & (P.half > "2018-03")].mean():+.2%}')
print('forecast shifted by', {f'{d:+d}%': rec('form', HARD, out, 1 + d / 100)[:3] for d in (-3, -2, -1, 1, 2, 3)})
g = np.random.default_rng(1); print('2% random error in the forecast, average wins of', out.sum(), ':', round(np.mean([((((P.form * (1 + g.normal(0, .02, len(P)))) / P.actual - 1).abs() * 100 < M[HARD]) & out).sum() for _ in range(2000)]), 1))
lo = [(rec('form', HARD, out & (P.index != i)), P.half[i]) for i in P.index[out]]; print('dropping one half: ratio of misses from', min((round(x[0][2] / x[0][3], 3), x[1], x[0][:2]) for x in lo), 'to', max((round(x[0][2] / x[0][3], 3), x[1], x[0][:2]) for x in lo))
t = P[['half', 'update', 'results', 'lead', 'actual', 'form', HARD, 'S_company']].copy()
for c in ('form', HARD, 'S_company'): t[c + ' %'] = (P[c] / P.actual - 1) * 100
t['counted'] = np.where(out, 'yes', ''); t['won A'] = np.where((M.form < M[HARD]) & (P.lead > 0), 'yes', ''); t['won B'] = np.where((M.form < M.S_mix) & (P.lead > 0), 'yes', '')
print('\n' + t.round(2).to_string(index=False)); P.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
