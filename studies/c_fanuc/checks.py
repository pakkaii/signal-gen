"""Checks on the first run (score.py not edited; its output is in score_first_run.txt). Prints only (> checks_output.txt).
1 the frozen side views in one table; 2 margins: wins within 2 points of the hardest simple forecast and how many flips decide
each bar; 3 forecast-date sweep (signal published 3, 7, 14 days later); 4 bias by era; 5 the three quarters dated to an
archive copy saved years later; 6 restated figures as inputs; 7 how the FA / JMTBA ratio drifts; 8 per-quarter table."""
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
pct = lambda x, c, a='actual': (x[c] - x[a])/x[a]*100


def bars(x):
    """the three views that decide the bar, for the frozen form"""
    V = S.views(x); r = {}
    for k in ('outside 2020-23', 'outside, before the last 8', 'last 8'):
        s = S.score(V[k], 'form', HARD); r[k] = f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%"
    return r


print(f'Hardest simple forecast (fixed by the frozen rule): {HARD}\n')
print('1. Frozen side views (wins against the hardest simple forecast / quarters; average miss, ours v the simple forecast)')
sc = pd.read_csv(H/'scores.csv')
tab = sc.assign(cell=sc.wins.astype(str) + '/' + sc.of.astype(str) + ' (' + sc.miss.round(1).astype(str) + ' v ' + sc.hard_miss.round(1).astype(str) + ')')
print(tab.pivot(index='view', columns='form', values='cell').reindex(list(S.views(d))).to_string())

print('\n2. Margins of the frozen form against', HARD, '(simple miss - our miss, points; + = win), outside 2020-23, closest first')
o = S.outside(d).dropna(subset=['form']).copy()
o['margin'] = (pct(o, HARD).abs() - pct(o, 'form').abs()).round(1)
o['win'] = (o.margin > 0) & (o.lead_days > 0)
print(o.sort_values('margin', key=abs)[['quarter', 'margin', 'lead_days', 'win']].to_string(index=False))
w, n = int(o.win.sum()), len(o)
print(f'  outside 2020-23: {w}/{n} won; 70% needs {int(np.ceil(0.7*n))}, so {int(np.ceil(0.7*n)) - w} more wins would be needed; '
      f'half needs {int(np.ceil(0.5*n))} ({max(0, int(np.ceil(0.5*n)) - w)} more).')
print(f'  wins within 2 points: {int((o.win & (o.margin < 2)).sum())}; losses within 2 points: {int((~o.win & (o.margin.abs() < 2)).sum())}')
m, hm = pct(o, 'form').abs().mean(), pct(o, HARD).abs().mean()
print(f'  average miss {m:.2f}% v {hm:.2f}% ({(1 - m/hm)*100:.1f}% smaller; caution needs at least 10% smaller, '
      f'i.e. our miss at most {0.9*hm:.2f}%, {(m - 0.9*hm)*n:.0f} points of miss summed over the {n} quarters too much)')
L8 = d[d.quarter.isin(S.last8(d))].copy()
L8['margin'] = (pct(L8, HARD).abs() - pct(L8, 'form').abs()).round(1)
print(f'  last 8: {int((L8.margin > 0).sum())}/8 won; margins {dict(zip(L8.quarter, L8.margin))}; '
      f'{int((L8.margin > 0).sum()) - 5} could flip and still leave 5 of 8')

print('\n3. Forecast-date sweep: the third month\'s preliminary report posted later than recorded (months re-chosen on the later date)')
for k in (0, 3, 7, 14):
    x = S.build(shift=k)
    so = S.score(S.outside(x), 'form', HARD)
    print(f'  +{k:2d} days: {bars(x)}  no lead outside 2020-23: {so["no_lead"]}; median lead {x.lead_days.median():.0f} days')

print('\n4. Bias: average signed miss of the frozen form (+ = too high), by era')
for name, a, b in S.ERAS + (('last 8', S.last8(d)[0], S.last8(d)[-1]),):
    y = d[(d.quarter >= a) & (d.quarter <= b)].dropna(subset=['form'])
    e = pct(y, 'form'); print(f'  {name:8}: mean {e.mean():+.1f}%, too low in {int((e < 0).sum())} of {len(e)}')

print('\n5. Three quarters are dated to an Internet Archive copy saved years later (2018Q4: 2025-11-05; 2019Q3: 2025-09-09;')
print('   2020Q1: 2023-11-03), so the frozen rule gives them no lead. Side check: date those copies to month end + 17 days')
print('   (the longest posting delay on file), as for lost copies.')
x = S.build(capture_cap=S.MAXLAG)
print('  ', bars(x))
print('   2018Q4, 2019Q3, 2020Q1 under this check:', [(r.quarter, r.forecast_date, r.lead_days, round(pct(x[x.quarter == r.quarter], 'form').iloc[0], 1))
                                               for r in x[x.quarter.isin(['2018Q4', '2019Q3', '2020Q1'])].itertuples()])

print('\n6. Inputs on the latest print before the forecast date (the Jul 2021 and Oct 2023 restatements), actuals as first printed')
x = S.build(fa_basis='latest')
print('  ', bars(x), ' all quarters:', (lambda s: f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%")(S.score(x, 'form', HARD)))

print('\n7. FA orders as a share of JMTBA orders (FA billion yen / JMTBA billion yen, quarter\'s own signal), and its year-on-year change')
r = d.dropna(subset=['actual']).copy(); r['ratio%'] = r.actual/(r.jmtba_q/1000)*100
r['yoy_change%'] = (r['ratio%']/r['ratio%'].shift(4) - 1)*100
print(r[['quarter', 'ratio%', 'yoy_change%']].round(1).to_string(index=False))
yc = r['yoy_change%'].dropna()
print(f'  ratio {r["ratio%"].min():.1f}% to {r["ratio%"].max():.1f}%; year-on-year change averages {yc.abs().mean():.1f}% in absolute size '
      f'(the frozen form is exact only when this change is 0)')

print('\n8. Per-quarter table (frozen form; misses in %; margin = |' + HARD + ' miss| - |form miss|)')
t = d.dropna(subset=['form']).copy()
t['form%'] = pct(t, 'form').round(1); t[HARD + '%'] = pct(t, HARD).round(1)
t['2of3%'] = pct(t, 'form_2of3').round(1); t['a_lastq%'] = pct(t, 'form_a_lastq').round(1)
t['b_fa_rm%'] = pct(t, 'form_b_fa_rm', 'actual_farm').round(1)
t['margin'] = (t[HARD + '%'].abs() - t['form%'].abs()).round(1)
t['win'] = np.where((t.margin > 0) & (t.lead_days > 0), 'win', 'loss')
t['jmtba_yoy%'] = ((t.jmtba_q/t.jmtba_q4 - 1)*100).round(1)
t['seen'] = t.quarter.isin(S.SEEN).map({True: 'seen', False: ''})
print(t[['quarter', 'lead_days', 'fd_source', 'flagged', 'actual', 'jmtba_yoy%', 'form%', HARD + '%', 'margin', 'win', '2of3%', 'a_lastq%',
         'b_fa_rm%', 'seen']].to_string(index=False))
