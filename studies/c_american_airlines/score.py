"""American Airlines fuel price: frozen_choices.json + frozen_amendment.json. Run once; output kept in score_first_run.txt."""
import csv, pathlib, datetime as dt
import pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent
rep = pd.read_csv(H / 'reported.csv'); rep['q'] = pd.PeriodIndex(rep.quarter, freq='Q'); rep = rep.set_index('q')
A = rep.value.astype(float).to_dict(); REL = pd.to_datetime(rep.release_date).to_dict()
A17 = {q - 4: v for q, v in rep.year_ago_printed.astype(float).items() if (q - 4) not in A}      # 2017, public in 2017
def monthly(f, g, c):
    d = pd.read_csv(H / f); d.index = pd.PeriodIndex(d.month, freq='M'); return d[g].astype(float), d[c].astype(float) / d[g].astype(float)
_, I = monthly('industry_monthly.csv', 'gal_m', 'cost_m'); G, B = monthly('bts_aa_monthly.csv', 'tot_gal_m', 'tot_cost_m')
x = pd.read_excel(H.parent / 'f_refiners/data/eia/EER_EPD2DXL0_PF4_RGC_DPGd.xls', sheet_name=1, skiprows=2); x.columns = ['d', 'p']
D = x.dropna().assign(m=lambda t: pd.PeriodIndex(t.d, freq='M')).groupby('m').p.mean()
gd = pd.read_csv(H / 'guidance.csv'); gd['mid'] = (gd.low.astype(float) + gd.high.astype(float)) / 2; gd['given_on'] = pd.to_datetime(gd.given_on)
ms = lambda q: [q.asfreq('M', 'start') + i for i in range(3)]
def wavg(v, q):
    w = np.array([G[m - 12] for m in ms(q)]); return float(np.dot(w, v) / w.sum())
def qavg(S, q): return wavg([S[m] for m in ms(q)], q)
def spread(S, q, fd, n):
    p = [k for k in range(1, 5) if (q - k) in A and REL[q - k] <= fd][:n]
    return np.mean([A[q - k] - qavg(S, q - k) for k in p]) if p else np.nan
rows = []
for q in pd.period_range('2018Q2', '2026Q3', freq='Q'):
    fd = q.end_time.normalize() + pd.Timedelta(days=8); m1, m2, m3 = ms(q); L = {**A17, **{k: v for k, v in A.items() if REL[k] <= fd}}
    r = dict(q=str(q), fd=fd.date(), release=REL[q].date(), lead=(REL[q] - fd).days, actual=A[q])
    r['form'] = wavg([I[m1], I[m2], I[m2] + D[m3] - D[m2]], q) + spread(I, q, fd, 4)
    r['orig_AA_months'] = wavg([B[m1], B[m2], B[m2] + D[m3] - D[m2]], q) + spread(B, q, fd, 4)
    r['a_month1'] = wavg([I[m1], I[m1] + D[m2] - D[m1], I[m1] + D[m3] - D[m1]], q) + spread(I, q, fd, 4)
    r['b_diesel'] = L[q - 1] + D[m1:m3].mean() - np.mean([D[m] for m in ms(q - 1)])
    r['c_all3_AA'] = qavg(B, q) + spread(B, q, fd, 4)
    r['d_lastspread'] = wavg([I[m1], I[m2], I[m2] + D[m3] - D[m2]], q) + spread(I, q, fd, 1)
    r['S_last'] = L[q - 1]; r['S_yearago'] = L.get(q - 4, np.nan)
    r['S_growth'] = L.get(q - 4, np.nan) * L[q - 1] / L.get(q - 5, np.nan) ; r['S_avg2y'] = (L.get(q - 4, np.nan) + L.get(q - 8, np.nan)) / 2
    z = gd[(gd.quarter == str(q)) & (gd.given_on <= fd)].sort_values('given_on'); z0 = z
    r['S_guid'] = z.mid.iloc[-1] if len(z) else np.nan; r['guid_date'] = z.given_on.iloc[-1].date() if len(z) else ''
    u = gd[(gd.quarter == str(q)) & (gd.given_on > fd) & (gd.given_on < REL[q])]; r['lead_to_update'] = (u.given_on.min() - fd).days if len(u) else ''
    rows.append(r)
P = pd.DataFrame(rows); P['out'] = ~P.q.str[:4].astype(int).between(2020, 2023); P['last8'] = P.index >= len(P) - 8
F = ['form', 'orig_AA_months', 'a_month1', 'b_diesel', 'c_all3_AA', 'd_lastspread']; S3 = ['S_last', 'S_yearago', 'S_growth']
miss = lambda d, c: (d[c] - d.actual).abs() / d.actual * 100
pre = P[P.out & ~P.last8].dropna(subset=S3); hm = {s: round(miss(pre, s).mean(), 2) for s in S3}; HARD = min(hm, key=hm.get)
P['bar'] = P.S_guid.fillna(P[HARD]); P['bar_is'] = np.where(P.S_guid.notna(), 'guidance', HARD)
print('scored', len(P), P.q.iloc[0], P.q.iloc[-1]); print('hardest simple on', len(pre), 'quarters:', HARD, hm)
V = {'outside 2020-23': P.out, 'last 8': P.last8, 'outside, before last 8': P.out & ~P.last8, 'all': P.out | ~P.out, '2020-23': ~P.out,
     'outside, unseen': P.out & ~P.q.isin(['2026Q3', '2024Q2'])}
def line(f, s, mk):
    d = P[mk].dropna(subset=[f, s]); a, b = miss(d, f), miss(d, s); return f'{(a < b).sum():>3}/{len(d):<3} {a.mean():6.2f} v {b.mean():6.2f}'
for s in ['bar', HARD, 'S_guid', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']:
    print(f'\n== against {s}'); print(f'{"":26}' + ''.join(f'{f:>24}' for f in F))
    for n, mk in V.items(): print(f'{n:26}' + ''.join(f'{line(f, s, mk):>24}' for f in F))
o = P[P.out]; w = (miss(o, 'form') < miss(o, 'bar')) & (o.lead > 0); a, b = miss(o, 'form').mean(), miss(o, 'bar').mean()
l8 = P[P.last8]; w8 = int(((miss(l8, 'form') < miss(l8, 'bar')) & (l8.lead > 0)).sum())
v = 'pass' if w.mean() >= .7 and len(o) >= 12 and w8 >= 5 and a < b else 'caution' if a <= .9 * b and w.mean() >= .5 else 'skip'
print(f'\nBAR: outside {w.sum()}/{len(o)} = {w.mean():.0%}, last 8 {w8}/8, miss {a:.2f} v {b:.2f} -> {v}')
print('lead days min/median', P.lead.min(), P.lead.median()); print('bar source outside:', o.bar_is.value_counts().to_dict())
P.round(4).to_csv(H / 'periods.csv', index=False); print(P[['q', 'actual', 'form', 'bar', 'bar_is', 'guid_date', 'S_last', 'lead', 'lead_to_update']].round(3).to_string(index=False))
