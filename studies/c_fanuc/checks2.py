"""Review checks on the first run (score.py, periods.csv and scores.csv untouched; prints only, > checks2_output.txt).
A strictly unseen record outside 2020-23: drop the quarters glimpsed in the scout's jumbled Quartr search text
  (Apr-Jun 2017 to Oct-Dec 2019) and the 5 seen recent quarters;
B side form (a) (last quarter's ratio) on the views the bar uses, with all years;
C flagged quarters: which wins are flagged, and how much JMTBA's preliminary totals differ from the final ones;
D how the forecast dates outside 2020-23 are known;
E lead on announced posting dates;
F hindsight check: which simple forecast was hardest on the 6 outside-2020-23 quarters before the last 8;
G the frozen form's miss on the quarters where the 2-year seasonal average exists (outside 2020-23);
H the year-to-date column of the Okuma study's JMTBA file in January rows (not used by this study)."""
import sys, pathlib
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')

d = pd.read_csv(H/'periods.csv')
d['flagged'] = d.flagged.astype(bool)
HARD, _, _ = S.fix_hardest(d)
sc = d.dropna(subset=['form', 'actual']).copy()
o = S.outside(sc).copy()
fmt = lambda s: f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%"
win = lambda x, c='form', h=HARD: (S.pm(x, c) < S.pm(x, h)) & (x.lead_days > 0)
GLIMPSE = [str(p) for p in pd.period_range('2017Q2', '2019Q4', freq='Q')]
print(f'Hardest simple forecast (frozen rule): {HARD}\n')

print('A. Strictly unseen, outside 2020-23 (no 2017Q2-2019Q4 glimpse, none of the 5 seen quarters)')
u = o[~o.quarter.isin(GLIMPSE) & ~o.quarter.isin(S.SEEN)]
print(f'   quarters: {", ".join(u.quarter)}')
print(f'   frozen form v {HARD}: {fmt(S.score(u, "form", HARD))}; won: {", ".join(u[win(u)].quarter) or "none"}')

print('\nB. Side form (a), last quarter\'s ratio, v', HARD)
V = S.views(d)
for k in ('outside 2020-23', 'all', 'outside, not seen', 'era 2018-19', 'outside, before the last 8', 'last 8'):
    s = S.score(V[k], 'form_a_lastq', HARD)
    print(f'   {k:28} {fmt(s)} ({s["wins"]/s["of"]*100:.0f}% won)')

print('\nC. Flagged quarters (third month\'s preliminary report lost; final report stood in)')
print(f'   flagged scored quarters: {", ".join(sc[sc.flagged].quarter)}')
ow = o[win(o)]
print(f'   wins outside 2020-23: {len(ow)} ({", ".join(ow.quarter)}); of these flagged: {int(ow.flagged.sum())} '
      f'({", ".join(ow[ow.flagged].quarter)})')
fin = pd.read_csv(S.J/'jmtba_monthly.csv').set_index('month')
pre = pd.read_csv(S.J/'jmtba_prelim.csv').set_index('month')
m = pre.index.intersection(fin.index)
rev = (fin.loc[m, 'total'] - pre.loc[m, 'total'])/pre.loc[m, 'total']*100
print(f'   JMTBA total, final v preliminary, months with both ({len(m)}, {m.min()} to {m.max()}): '
      f'mean absolute revision {rev.abs().mean():.2f}%, median {rev.abs().median():.2f}%, largest {rev.abs().max():.2f}%, '
      f'mean signed {rev.mean():+.2f}%')
sm = [mm for q in sc.quarter for mm in S.months(pd.Period(q, 'Q'))]
k = [mm for mm in m if mm in sm]
print(f'   same, months inside the 33 scored quarters ({len(k)}): mean absolute {rev.loc[k].abs().mean():.2f}%, largest {rev.loc[k].abs().max():.2f}%')

print('\nD. How the forecast date is known, outside 2020-23 (17 scored quarters)')
for src in ('posted', 'assumed', 'capture'):
    x = o[o.fd_source == src]
    print(f'   {src:8} {len(x):2d}: {", ".join(f"{r.quarter} (lead {int(r.lead_days)})" for r in x.itertuples())}')
print(f'   assumed (lost copies): {int((o.fd_source == "assumed").sum())}; archive copy saved years later (no lead): '
      f'{", ".join(o[(o.fd_source == "capture") & (o.lead_days <= 0)].quarter)}; '
      f'archive copy saved within weeks: {", ".join(o[(o.fd_source == "capture") & (o.lead_days > 0)].quarter)}')

print('\nE. Lead on announced posting dates (fd_source posted), all scored quarters')
p = sc[sc.fd_source == 'posted'].lead_days
c = sc[(sc.fd_source == 'capture') & (sc.lead_days > 0)].lead_days
print(f'   {len(p)} quarters: {p.min():.0f} to {p.max():.0f} days, median {p.median():.0f}; archive copies saved within weeks: '
      f'{len(c)} quarters, {c.min():.0f} to {c.max():.0f} days')

print('\nF. Hindsight: simple forecasts on the outside-2020-23 quarters before the last 8 where all four exist')
b = S.outside(sc[~sc.quarter.isin(S.last8(d))]).dropna(subset=S.SIMPLE)
print(f'   {len(b)} quarters ({", ".join(b.quarter)}): ' + ', '.join(f'{s} {S.pm(b, s).mean():.2f}%' for s in S.SIMPLE))
alt = min(S.SIMPLE, key=lambda s: S.pm(b, s).mean())
sa = S.score(V['outside 2020-23'], 'form', alt)
print(f'   hardest there: {alt}. Frozen form v {alt}, outside 2020-23: {fmt(sa)} '
      f'({(1 - sa["miss"]/sa["hard_miss"])*100:.1f}% smaller miss); caution needs >= 10% smaller and >= half won -> '
      f'{"caution" if sa["miss"] <= 0.9*sa["hard_miss"] and sa["wins"] >= 0.5*sa["of"] else "skip"}')

print('\nG. 2-year seasonal average (S_avg2y), outside 2020-23')
g = o.dropna(subset=['S_avg2y'])
print(f'   {len(g)} quarters: frozen form miss {S.pm(g, "form").mean():.2f}% v S_avg2y {S.pm(g, "S_avg2y").mean():.2f}%; '
      f'form wins {int(win(g, "form", "S_avg2y").sum())}')

print('\nH. jmtba_monthly.csv (Okuma study), January rows: does total_cum repeat the previous December\'s total_cum?')
f = fin.reset_index()
jan = f[f.month.str.endswith('-01')]
res = []
for r in jan.itertuples():
    prev = f'{int(r.month[:4]) - 1}-12'
    if prev in fin.index:
        res.append(r.total_cum == fin.loc[prev, 'total_cum'])
print(f'   January rows with a previous December on file: {len(res)}; repeat it: {sum(res)}. '
      f'(This study sums the monthly "total" column only, never total_cum.)')
