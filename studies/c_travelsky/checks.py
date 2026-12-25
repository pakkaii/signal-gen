"""Checks made AFTER the first score (they cannot raise the verdict).   checks.py > out_checks.txt"""
import json, pathlib, re, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'periods.csv'); C = pd.read_csv(H / 'counts.csv').set_index('period'); R = pd.read_csv(H / 'revenue.csv').set_index('period')
out = P.half.isin(json.load(open(H / 'frozen_choices.json', encoding='utf-8'))['counted']); m = lambda c: (P[c] / P.actual - 1).abs() * 100
print('1. Early HKEXnews notice (domestic airlines total + foreign airlines) against the count in the later results paper, million')
for f, p, q in (('20200717', '2020H1', '2019H1'), ('20210120', '2020FY', '2019FY'), ('20220131', '2021FY', '2020FY'), ('20220722', '2022H1', '2021H1'), ('20230116', '2022FY', '2021FY'), ('20230720', '2023H1', '2022H1'), ('20240116', '2023FY', '2022FY')):
    t = next((H / 'data/text').glob(f'notices_{f}_*')).read_text(encoding='utf-8'); L = [[int(x.replace(',', '')) for x in g] for g in re.findall(r'(?m)^Total ([\d,]+) ([\d,]+)', t)]
    now, ago = sum(x[0] for x in L) / 1e6, sum(x[1] for x in L) / 1e6; print(f'   notice {f}: {p} {now:7.2f} v {C.million[p]}   year ago {q} {ago:7.2f} v {C.million[q]}'); assert len(L) == 2
print('\n2. The rival "a year ago x latest growth" (S_growth) and the one half that spoils its average')
def rec(f, s, k): a, b = m(f)[k], s[k]; return f'won {int((a < b).sum())}/{int(k.sum())}, miss {a.mean():.2f} v {b.mean():.2f} ({a.mean() / b.mean() - 1:+.0%}); middle miss {a.median():.2f} v {b.median():.2f}'
sg, sy, sl = m('S_growth'), m('S_yearago'), m('S_last'); nx = P.half != '2024H1'
print('   all counted              ', rec('form', sg, out)); print('   without 2024H1           ', rec('form', sg, out & nx)); print('   without 2024H1 and 2024H2', rec('form', sg, out & nx & (P.half != '2024H2'))); print('   2010 to 2019             ', rec('form', sg, out & (P.half < '2020')))
b = lambda h, n: (lambda k: f'{k // 2}H{k % 2 + 1}')(2 * int(h[:4]) + int(h[5]) - 1 - n); bad = lambda h: '2020H1' <= h <= '2023H2'
mix = P.S_growth.where([not (bad(b(h, 1)) or bad(b(h, 3))) for h in P.half], P.S_yearago); sm = (mix / P.actual - 1).abs() * 100; l8 = P.index.isin(P.index[out][-8:])
print('   sensible version (made up after seeing the score): use the latest growth only when both halves behind it lie outside 2020-2023, otherwise a year ago unchanged')
for n, k in (('all counted', out), ('last 8 counted', l8), ('2010 to 2019', out & (P.half < '2020')), ('2024 on', out & (P.half > '2024'))):
    print(f'      {n:16}', '; '.join(f'{f}: ' + rec(f, sm, k) for f in ('form', 'F_half', 'F_drift')))
print('\n3. Since 2024, error in % (2025H2 is not counted)'); t = P[P.half >= '2024'][['half', 'bookings_growth', 'actual']].copy()
for c in ('form', 'F_half', 'S_yearago', 'S_growth', 'S_last'): t[c] = (P[c] / P.actual - 1) * 100
print(t.round(2).to_string(index=False)); print('   against a year ago:', rec('form', sy, P.half >= '2024'))
print('\n4. Revenue per booking, RMB, by year (AIT line; 2025 on = new line)'); v = {p[:4]: (R.ait[p] if pd.notna(R.ait[p]) else R.platform[p]) / C.million[p] / 1000 for p in R.index if p.endswith('FY')}; print('  ', {k: round(float(x), 2) for k, x in v.items()})
print('\n5. New line against the sum of the old lines, RMB thousand: 2024 year', int(R.platform_year_ago_in_this_paper['2025FY']), 'v', int(R.ait['2024FY'] + R.data_service['2024FY'] + R.logistics['2024FY']), '; 2025 first half', int(R.platform_year_ago_in_this_paper['2026H1']), 'v', int(R.ait['2025H1'] + R.data_service['2025H1'] + R.logistics['2025H1']))
print('\n6. Without the halves whose notice date is indirect (2011H2, 2012H2, 2013H2), against last half:', rec('form', sl, out & ~P.half.isin(['2011H2', '2012H2', '2013H2'])))
hi = P.form > P.actual; print('7. Forecast above the reported figure:', f'{int((hi & out).sum())}/{int(out.sum())} counted; since 2024 (2025H2 included)', f'{int(hi[P.half >= "2024"].sum())}/{int((P.half >= "2024").sum())}')
