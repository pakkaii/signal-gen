"""Checks after the score (no choice depends on them). Writes timing.csv.   checks.py > out_checks.txt"""
import csv, pathlib, re
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H / 'data/txt'; num = lambda s: [float(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?', s)]
C = {r['total']: r for r in csv.DictReader(open(H / 'cumulative.csv', encoding='utf-8'))}; P = pd.read_csv(H / 'periods_amended.csv'); yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); miss = lambda c: (P[c] / P.actual - 1).abs() * 100
print('1. First printing against the year-ago column of the same paper one year later (change, %):')
for f in sorted(T.glob('quarterly_*.txt')) + sorted(T.glob('results_*.txt')):
    t = f.read_text(encoding='utf-8'); y, m = int(f.name.split('_')[1][:4]), int(f.name.split('_')[1][4:6])
    if f.name.startswith('quarterly'):
        L = [num(l) for l in t.split('\n') if re.search(r'total *(operating *revenue|revenue *from *operations)', l, re.I) and len(num(l)) >= 2]
        if not L: continue
        k = f'{y - 1}Q1' if m < 7 else f'{y - 1}9M'; v = (L[0][1] if len(L[0]) == 2 else L[0][3]) / 1e6
    else: k = f'{y - 2}FY' if m < 7 else f'{y - 1}H1'; L = [num(l) for l in t.split('\n') if re.match(r'\s*revenues?\b', l, re.I) and len(num(l)) >= 2]; v = L[0][1] / 1e3
    if k in C and int(k[:4]) >= 2015: print(f'   {k} {(v / float(C[k]["value"]) - 1) * 100:+.2f}', end='')
print('\n\n2. Main form against pure adding up (last quarter + change in OOCL revenue), OOIL inside the group:')
for n, k in {'outside 2020-23': out, 'last 8': P.index >= len(P) - 8, 'all': out | ~out}.items():
    k = k & P.F_addup.notna(); print(f'   {n}: main {miss("form")[k].mean():.2f}, adding up {miss("F_addup")[k].mean():.2f}, last quarter {miss("S_last")[k].mean():.2f}; main closer than adding up in {(miss("form") < miss("F_addup"))[k].sum()} of {k.sum()}; share of the gain over last quarter that adding up explains {(miss("S_last")[k].mean() - miss("F_addup")[k].mean()) / (miss("S_last")[k].mean() - miss("form")[k].mean()):.0%}')
print('\n3. October to December 2016 lowered by 282m (Chinese rules):'); Q = P.copy(); Q.loc[Q.quarter == '2016Q4', 'actual'] -= 282; e = lambda c: (Q[c] / Q.actual - 1).abs() * 100
print(f'   wins {((e("form") < e("S_last")) & (Q.lead > 0) & out).sum()}/{out.sum()}, miss {e("form")[out].mean():.2f} v {e("S_last")[out].mean():.2f}')
print('\n4. Without lead-0 quarters:', f'{((miss("form") < miss("S_last")) & out & (P.lead > 0)).sum()}/{(out & (P.lead > 0)).sum()}', '; lead of 7 days or more only:', f'{((miss("form") < miss("S_last")) & out & (P.lead >= 7)).sum()}/{(out & (P.lead >= 7)).sum()}, miss {miss("form")[out & (P.lead >= 7)].mean():.2f} v {miss("S_last")[out & (P.lead >= 7)].mean():.2f}')
print('5. If the quarters with lead 1 to 5 days counted as lost too:', f'{((miss("form") < miss("S_last")) & out & (P.lead > 5)).sum()}/{out.sum()}')
b = (P.form / P.actual - 1) * 100; print(f'6. Bias: average signed miss {b[out].mean():+.2f}% outside 2020-23; largest {b[out].abs().max():.1f}% in {P.quarter[b[out].abs().idxmax()]}; misses of 5% or more outside 2020-23: {list(P.quarter[out & (b.abs() >= 5)])}')
big = (P.actual / P.S_last - 1).abs(); k = out & (big >= big[out].quantile(2 / 3)); print(f'7. The third of quarters that moved most: won {((miss("form") < miss("S_last")) & (P.lead > 0) & k).sum()}/{k.sum()}, miss {miss("form")[k].mean():.2f} v {miss("S_last")[k].mean():.2f}; quiet ones: won {((miss("form") < miss("S_last")) & (P.lead > 0) & out & ~k).sum()}/{(out & ~k).sum()}, miss {miss("form")[out & ~k].mean():.2f} v {miss("S_last")[out & ~k].mean():.2f}')
g = P.oocl / P.oocl_prev - 1; r = P.actual / P.S_last - 1; print('8. Correlation of quarterly changes, OOCL and the parent, before OOIL joined:', round(np.corrcoef(g[P.quarter < '2018Q3'], r[P.quarter < '2018Q3'])[0, 1], 2), '; without 2015:', round(np.corrcoef(g[(P.quarter < '2018Q3') & (yr > 2015)], r[(P.quarter < '2018Q3') & (yr > 2015)])[0, 1], 2))
O = {r['quarter']: r for r in csv.DictReader(open(H / 'ooil_quarters.csv'))}; R = {r['period']: r for r in csv.DictReader(open(H / 'revenue.csv', encoding='utf-8'))}; D = {(r['date'], r['time_hk']): r['link'] for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')) if r['kind'] == 'ooil'}
with open(H / 'timing.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['quarter', 'ooil_notice_date', 'time_hk', 'ooil_link', 'parent_first_print_date', 'time_hk', 'parent_link', 'lead_days', 'note'])
    for q, l in zip(P.quarter, P.lead): o, r = O[q], R[q]; w.writerow([q, o['date'], o['time_hk'], 'https://www1.hkexnews.hk' + D[o['date'], o['time_hk']], r['release_date'], r['time_hk'], r['link'], l, 'same evening: counted as lost' if l == 0 else 'posted before 8 a.m.: Shanghai version probably out the evening before, so lead may be a day shorter' if r['time_hk'] < '08:00' else ''])
