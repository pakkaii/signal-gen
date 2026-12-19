"""Corrections asked for by the three independent reviews (19 Dec 2026). score.py and score_first_run.txt are left as first run.
1. Seen months: June 2025 as well as July 2025 (the July release prints June in its prior-month column).
2. The halving was on 20 April 2024: views without April, and without April and May.
3. A day-count simple forecast (last month x days this month / days last month).
4. Months where MARA's blocks won differ from the pool count (kept, flagged).
5. Lead in hours, with the release time read as US Eastern time.
A simple forecast using MARA's stated hashrate was not scored (not done)."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import score
d = score.build(); HARD = 'S_last'
d['S_days'] = [d.S_last[i]*pd.Period(m, 'M').days_in_month/(pd.Period(m, 'M')-1).days_in_month if pd.notna(d.S_last[i]) else np.nan for i, m in enumerate(d.month)]
score.SIMPLE = score.SIMPLE+['S_days']
out = lambda x: x[~x.month.str[:4].isin(['2020', '2021', '2022', '2023'])]
SEEN = ['2025-06', '2025-07']
L8 = d.dropna(subset=['form']).tail(8)
views = {'outside 2020-23': out(d), 'outside, without April 2024 (the halving)': out(d)[out(d).month != '2024-04'],
         'outside, without April and May 2024': out(d)[~out(d).month.isin(['2024-04', '2024-05'])],
         'outside, without the seen months': out(d)[~out(d).month.isin(SEEN)], 'last 8': L8, 'last 8, the 6 unseen months': L8[~L8.month.isin(SEEN)]}
for v, x in views.items():
    s = score.score(x, 'form', HARD); t = score.score(x, 'form', 'S_days')
    print(f"{v:44} v same as last month {s['wins']}/{s['of']} (miss {s['miss']}% v {s['hard_miss']}%); v day-count forecast {t['wins']}/{t['of']} ({t['hard_miss']}%)")
r = pd.read_csv(H/'reported.csv'); p = pd.read_csv(H/'pool_monthly.csv'); j = r.merge(p, on='month')
mm = j[j.blocks_won.notna() & (j.blocks_won != j.blocks)]
print('Months where blocks won differ from the pool count (release v pool):', ', '.join(f'{m} {int(a)} v {int(b)}' for m, a, b in zip(mm.month, mm.blocks_won, mm.blocks)))
o = out(d); rel = pd.to_datetime(o.released).dt.tz_localize('America/New_York').dt.tz_convert('UTC')
end = pd.PeriodIndex(o.month, freq='M').end_time.tz_localize('UTC')
h = (rel.values-end.values)/np.timedelta64(1, 'h')
print(f'Lead outside 2020-23, hours from the UTC month end to the release (Eastern time): min {h.min():.0f}, median {np.median(h):.0f}, max {h.max():.0f}')
ratio = (d.actual/d.pool)[d.month >= '2024-01']; ch = ratio.pct_change().abs()*100
print(f'Produced/pool ratio 2024-01 to 2025-09: {ratio.min():.3f} to {ratio.max():.3f}; month-to-month change mean {ch.mean():.1f}%, max {ch.max():.1f}%')
