"""Checks after the first score. Nothing here changes the verdict.   checks.py > out_checks.txt"""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import score as s
import numpy as np, pandas as pd
P, R, K = s.P, s.R, s.K; Y = P.half.str[:4].astype(int); out = ~P.excluded & ~Y.between(2020, 2023); miss = lambda c, p=P: (p[c] / p.actual - 1) * 100
FYT = {2015: 46295.593, 2016: 44912.097, 2017: 43034.731, 2018: 45349.943, 2019: 51037.943, 2020: 50716.349, 2021: 60742.312, 2022: 71618.216, 2023: 61946.854, 2024: 56863.784, 2025: 69076.968, 2026: 83074.555}
print('1. Lenovo: four quarters less the year as printed (Quartr, years to March), US$ m:', {y: round(float(sum(K.revenue_usd_m[q] for q in (f'{y-1}Q2', f'{y-1}Q3', f'{y-1}Q4', f'{y}Q1')) - t), 1) for y, t in FYT.items()})
print('2. Year-ago column against first print, % (total, Lenovo line):', {p: (round(float(R.total_prior[p] / R.total[q] - 1) * 100, 2), round(float(R.lenovo_prior[p] / R.lenovo[q] - 1) * 100, 3)) for p in R.index for q in [f'FY{int(p[2:])-1}' if p[:2] == 'FY' else f'{int(p[:4])-1}H1'] if q in R.index and (abs(R.total_prior[p] / R.total[q] - 1) > 1e-6 or abs(R.lenovo_prior[p] / R.lenovo[q] - 1) > 1e-6)}, '; all others identical')
m = miss('form'); print('3. Sign of the misses: too low in', int((m[out] < 0).sum()), 'of', int(out.sum()), 'counted halves,', int((m < 0)[~P.excluded].sum()), 'of 21 in all; average signed miss', round(m[out].mean(), 2), '; hardest rival', round(miss('S_ratio')[out].mean(), 2))
def redo(half, **new):
    Q = P.copy(); i = Q.index[Q.half == half][0]
    for k, v in new.items(): Q.loc[i, k] = v
    a, b = miss('form', Q).abs()[out], miss('S_ratio', Q).abs()[out]; return f'main form {miss("form", Q)[i]:+.2f}% that half; {int((a < b).sum())}/{len(a)} won, {a.mean():.2f} v {b.mean():.2f}'
l = P.lenovo_part[P.half == '2017H1'].iloc[0]; true = R.total_prior['2017H1'] - R.lenovo_prior['2017H1']; raw = R.total['2016H1'] - R.lenovo['2016H1']
print('4. January to June 2017, rest of the group a year ago: used', round(P.rest_part[P.half == '2017H1'].iloc[0]), ', as restated in the paper itself (not in print in time)', round(true), ', as first printed', round(raw)); print('   with the restated one:', redo('2017H1', form=l + true)); print('   with the first print, no shrinking:', redo('2017H1', form=l + raw))
old = R.total['FY2016'] + 12207.136 - R.total['2016H1']; q = P[P.half == '2016H2'].iloc[0]; print('5. Excluded half, July to December 2016, with the property business left in both numbers (12,207.1 as printed):', round(old), '; main form', round((q.form / old - 1) * 100, 2), '%, hardest rival', round((q.S_ratio / old - 1) * 100, 2), '%')
nine = 2 * (221094.367 - R.total['2015H1']); print('6. July to December 2015 from the nine-month paper of 18 November 2015: twice (nine months less six) =', round(nine), ', miss', round((nine / P.actual[0] - 1) * 100, 2), '% ; main form', round(m[0], 2), '%')
N = ['S_yearago', 'S_last', 'S_growth', 'S_fx', 'S_early']; b = min(N, key=lambda c: miss(c).abs()[out].mean()); last8 = ~P.excluded & (P.index >= 14)
for k, t in ((out, 'counted'), (last8, 'last 8')): print(f'7. Against the best simple forecast that does not use Lenovo\'s report of the half ({b}), {t}: won {int((m.abs() < miss(b).abs())[k].sum())}/{int(k.sum())}, {m.abs()[k].mean():.2f} v {miss(b).abs()[k].mean():.2f}')
for f in ('form', 'F_restlast', 'S_ratio', 'S_lcny', 'S_lusd'): print(f'8. {f}: average miss counted {miss(f).abs()[out].mean():.2f}, last 8 {miss(f).abs()[last8].mean():.2f}, largest {miss(f).abs()[out].max():.2f} ({P.half[miss(f).abs()[out].idxmax()]})')
e, h = miss('form').abs(), miss('S_ratio').abs(); drops = {P.half[i]: (int((e < h)[out & (P.index != i)].sum()), round(float(e[out & (P.index != i)].mean() / h[out & (P.index != i)].mean()), 2)) for i in P.index[out]}; print('9. Without any one half (won of 12, ratio of misses):', drops)
print('10. Rest of the group, RMB bn, by half:', {a: round(b / 1000, 1) for a, b in zip(P.half, P.actual_rest)})
r = s.ratio('2026H1'); lb, rb = R.lenovo['FY2025'] - R.lenovo_prior['2026H1'], (R.total['FY2025'] - R.lenovo['FY2025']) - (R.total_prior['2026H1'] - R.lenovo_prior['2026H1'])
fx3 = s.fxq('2026Q3'); fx4 = s.fxq('2026Q4'); a = r * K.revenue_usd_m['2026Q3'] * fx3
print(f'11. Next half, July to December 2026: ratio {r:.4f}; July to September US$ {K.revenue_usd_m["2026Q3"]:.0f}m x {fx3:.4f} x ratio = RMB {a / 1000:.1f}bn; rest a year ago {rb / 1000:.1f}bn; each US$1bn of October to December adds RMB {r * fx4:.2f}bn (average rate to {s.USDCNY.index[-1].date()} {fx4:.4f}); a year ago {(lb + rb) / 1000:.1f}bn')
