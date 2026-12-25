"""TVS Motor: monthly counts from data/tvs_rows.csv (read_tvs.py), with figures read by eye where the reader failed. A month whose own release is missing uses the year-ago figures of the next year's release."""
import pandas as pd
d = pd.read_csv('data/tvs_rows.csv').drop_duplicates('month').set_index('month'); K = ['two_dom', 'ev', 'two_exp', 'three']
FIX = {'2019-04': dict(two_dom=248456, two_exp=57377, three=13104),      # the release's own parts differ from its total by 50
       '2019-03': dict(two_dom=247710, two_exp=63191, three=14444),      # release not on the site; figures from a web search summary of press copies, never opened: UNCONFIRMED (they add up to 325,345)
       '2015-09': dict(three=11773), '2014-09': dict(two_dom=217447, two_exp=24221, three=9167),      # reader swapped the two years. September 2014 corrected on 25 December 2026: the table held the figures printed a year later (203,755; 23,834; 9,162)
       '2019-08': dict(two_dom=219528, two_exp=56323, three=14604), '2020-04': dict(two_dom=0, two_exp=8134, three=1506),      # lockdown
       '2020-05': dict(two_dom=41067, two_exp=56218 - 41067, three=2688),
       '2023-01': dict(ev=12169), '2023-03': dict(ev=15364), '2023-04': dict(ev=6227), '2023-07': dict(ev=13306), '2024-09': dict(ev=28901), '2024-10': dict(ev=29308),
       '2022-07': dict(ev=6304), '2022-04': dict(ev=1420, two_dom=280022 - 99489)}      # own release opens without its text; the next year's prints 180,553 for 180,533
rows = []
for m in map(str, pd.period_range('2013-07', '2026-09', freq='M')):
    y = str(pd.Period(m) + 12); own = m in d.index; r = {k: d[k].get(m) for k in K} if own else {k: d[k + '_py'].get(y) for k in K} if y in d.index else {}
    r.update(FIX.get(m, {})); ok = (d.ok2[m] and str(d.ok3[m]) != 'False') if own else y in d.index and d.ok2_py[y] and str(d.ok3_py[y]) != 'False'
    rows.append(dict(month=m, date=d.date[m] if own else str((pd.Period(m) + 1).to_timestamp().date() + pd.Timedelta(days=2)), **{k: r.get(k) for k in ('two_dom', 'ev', 'two_exp', 'three')}, source='own release' if own else 'next year, date assumed (3rd)', check='read by eye' if m in FIX else 'adds up' if ok else 'FAILS'))
o = pd.DataFrame(rows); o.loc[o.month == '2019-03', 'source'] = 'search summary only, unconfirmed; date assumed (3rd)'; o.loc[o.month < '2022-04', 'ev'] = None      # first printed in 2022
o.to_csv('tvs_units.csv', index=False); print(o.source.value_counts().to_string()); print(o[(o.check == 'FAILS') | o[['two_dom', 'two_exp', 'three']].isna().any(axis=1) | (o.month >= '2022-04') & o.ev.isna()].to_string())
print(o[o.source != 'own release'].to_string()); z = o.set_index('month'); print('odd jumps:', [(m, k, z[k][m], z[k][str(pd.Period(m) - 1)]) for m in z.index[1:] for k in ('two_dom', 'two_exp', 'three', 'ev') if z[k][m] > 0 and z[k][str(pd.Period(m) - 1)] > 0 and not .6 < z[k][m] / z[k][str(pd.Period(m) - 1)] < 1.67])
