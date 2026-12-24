"""Run after the first score; changes no form. How much of the company's sales the city count covers, and tests of how fragile the result is."""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
C = pd.read_csv(H / 'data/city_yen.csv'); C.index = pd.PeriodIndex(C.month, freq='M')
D = pd.read_csv(H / 'printed.csv'); s = D[(D.span == 12) & (D['item'] == 'sales')].groupby('fy').value.first()      # as first printed
# yearly results documents, segment note and income statement, million yen: wholesale sales to outside customers; goods sold on consignment (gross to March 2021, fees only after)
W = {2015: (39310, 10487), 2016: (39044, 9950), 2018: (39520, 8891), 2019: (39486, 8449), 2020: (38892, 7789), 2021: (39327, 7125), 2022: (34246, 376), 2023: (35283, 413), 2024: (35443, 420), 2025: (36041, 416), 2026: (36620, 426)}
print('year to March | wholesale share of sales | consignment share | wholesale sales / city count without tax')
for fy, (w, c) in W.items():
    v = C.yen[f'{fy - 1}-04':f'{fy}-03']; assert len(v) == 12; print(fy, f'{w / s[fy]:.1%}', f'{c / s[fy]:.1%}', f'{w / (v.sum() / 1e6 / 1.08):.3f}')
P = pd.read_csv(H / 'out/periods.csv'); P['out'] = ~P.quarter.str[:4].astype(int).between(2020, 2023); o = P[P.out]
m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
print('\nyearly change of sales and of the city count, outside 2020-23: correlation', round(np.corrcoef(o.actual / o.S_yearago, o.form / o.S_yearago)[0, 1], 2),
      '; to 2019', round(np.corrcoef(*(lambda d: (d.actual / d.S_yearago, d.form / d.S_yearago))(o[o.quarter < '2020']))[0, 1], 2), '; 2024 on', round(np.corrcoef(*(lambda d: (d.actual / d.S_yearago, d.form / d.S_yearago))(o[o.quarter > '2024']))[0, 1], 2))
o = o.assign(half=(o.form + o.S_yearago) / 2, move=(o.actual / o.S_yearago - 1).abs() * 100)
for n, d in {'all 28': o, 'to 2019': o[o.quarter < '2020'], '2024 on': o[o.quarter > '2024']}.items():
    print(n, 'average miss: form', round(m(d, 'form').mean(), 2), 'year ago', round(m(d, 'S_yearago').mean(), 2), 'two-year average', round(m(d, 'S_avg2y').mean(), 2), 'halfway between form and year ago (seen after scoring)', round(m(d, 'half').mean(), 2))
b = o.sort_values('move').tail(9); print('nine biggest yearly moves:', b.quarter.tolist(), 'form won', int((m(b, 'form') < m(b, 'S_avg2y')).sum()), ', miss', round(m(b, 'form').mean(), 2), 'against', round(m(b, 'S_avg2y').mean(), 2), 'and year ago', round(m(b, 'S_yearago').mean(), 2))
seven = o[o.quarter.str.endswith('Q1')]; print('January to March, outside 2020-23: form', round(m(seven, 'form').mean(), 2), 'company forecast less nine months', round(m(seven, 'S_guid').mean(), 2), 'of', len(seven))
g = o[o.S_guid.notna() & ~o.quarter.str.endswith('Q1')]; print('July to September with a half-year forecast: form', round(m(g, 'form').mean(), 2), 'company', round(m(g, 'S_guid').mean(), 2), 'two-year average', round(m(g, 'S_avg2y').mean(), 2), 'of', len(g))
print('two-year average on January to March', round(m(seven, 'S_avg2y').mean(), 2))
