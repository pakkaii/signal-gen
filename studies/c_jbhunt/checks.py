"""Checks on the first run (score.py not edited; its output is score_first_run.txt). Prints only (> checks_output.txt).
1 the frozen side views in one table; 2 margins: wins and losses within 2 points of the hardest simple forecast, and how many
flips decide each bar; 3 forecast-date sweep (the STB week posted 3, 7 or 14 days later than assumed); 4 bias by era; 5 ratio
drift (loads per container); 6 the two CSX weeks that look like filing errors, dropped; 7 without both seen quarters
(2025Q3 and 2026Q3); 8 the last 8 against every simple forecast; 9 per-quarter table."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
HARD = 'S_yearago'
out = S.out
pct = lambda x, c, a='actual': (x[c] - x[a]) / x[a] * 100
P = pd.read_csv(H/'periods.csv')
d = P[P.weeks_left_out == 0].reset_index(drop=True)


def three(x, f='form', hard=HARD, a='actual', pre=''):
    L8 = x.dropna(subset=[f, a]).tail(8); r = {}
    for name, y in (('outside 2020-23', out(x)), ('before last 8', out(x[~x.quarter.isin(L8.quarter)])), ('last 8', L8)):
        s = S.score(y, f, hard, a, pre); r[name] = f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%"
    return r


print('1. Frozen side views (main = all weeks, forecast date quarter end + 8 days; hardest simple S_yearago, fixed on 2018Q2-2019Q4 and 2024Q1-Q3)')
for k in (0, 1, 2, 4):
    print(f'   last {k} week(s) left out (forecast date {S.EARLIER[k]} days earlier):', three(P[P.weeks_left_out == k].reset_index(drop=True)))
print('   (a) last quarter\'s loads per container:', three(d, 'form_a_lastq'))
print('   (b) BNSF containers alone, year-ago form:', three(d, 'form_b_bnsf'))
print('   (c) JBI revenue (hardest simple on revenue S_growth):', three(d, 'form_c_rev', 'S_growth', 'actual_rev', 'rev_'))

print('\n2. Margins (year-ago miss minus form miss, percentage points; + = form won), main form')
o = out(d).copy(); o['margin'] = (pct(o, HARD).abs() - pct(o, 'form').abs()).round(2)
print(o.sort_values('margin', key=abs)[['quarter', 'margin']].to_string(index=False))
w = int((o.margin > 0).sum()); n = len(o); need = int(np.ceil(0.7 * n))
print(f'   outside 2020-23: {w}/{n} won; the bar needs {need}, so {need - w} more wins. Losses within 2 points: {int(((o.margin <= 0) & (o.margin > -2)).sum())}; '
      f'wins within 2 points: {int(((o.margin > 0) & (o.margin < 2)).sum())}.')
print(f'   Even with every loss within 2 points flipped, the average miss ({pct(o, "form").abs().mean():.2f}%) stays above the year-ago one ({pct(o, HARD).abs().mean():.2f}%), so the outside bar fails on the miss as well.')
L8 = d.tail(8).copy(); L8['margin'] = (pct(L8, HARD).abs() - pct(L8, 'form').abs()).round(2)
print(f'   last 8: {int((L8.margin > 0).sum())}/8 won; 2 wins could flip and 5 of 8 would still hold. Wins within 2 points: '
      f'{", ".join(f"{r.quarter} ({r.margin:+.2f})" for r in L8.itertuples() if 0 < r.margin < 2) or "none"}')
pre = out(d[~d.quarter.isin(L8.quarter)]).copy(); pre['margin'] = (pct(pre, HARD).abs() - pct(pre, 'form').abs()).round(2)
print(f'   before the last 8 (outside 2020-23): {int((pre.margin > 0).sum())}/{len(pre)} won; would need {int(np.ceil(0.7*len(pre)))} for 70%.')

print('\n3. Forecast-date sweep: the quarter\'s last STB week posted later than the assumed quarter end + 8 days (a quarter whose lead falls to 0 or less counts as a loss)')
for extra in (0, 3, 7, 14):
    x = d.copy(); x['lead_days'] = x.lead_days - extra
    print(f'   +{extra:2d} days (forecast date quarter end + {8+extra}):', three(x), ' no lead (all):', int((x.lead_days <= 0).sum()))

print('\n4. Bias: average signed miss of the form (+ = too high), by era')
for a, b in (('2018Q2', '2019Q4'), ('2020Q1', '2023Q4'), ('2024Q1', '2026Q3')):
    y = d[(d.quarter >= a) & (d.quarter <= b)]
    e = pct(y, 'form'); e2 = pct(y, HARD)
    print(f'   {a}-{b}: form mean {e.mean():+.1f}%, too high in {int((e > 0).sum())} of {len(e)}; year-ago mean {e2.mean():+.1f}%')
e = pct(d.tail(8), 'form'); print(f'   last 8 signs: {" ".join(f"{v:+.1f}" for v in e)} (too high in {int((e > 0).sum())} of 8)')

print('\n5. Ratio drift: JBI loads per average weekly container originated (BNSF+NS+CSX), and its change from a year earlier')
r = d[['quarter']].copy(); r['ratio'] = d.actual / d.signal
# the form's miss is exactly the year-on-year change of the ratio, with the sign reversed: ratio_q / ratio_{q-4} - 1 = actual/form - 1
r['yoy_change_%'] = ((d.actual / d.form - 1) * 100).round(1)
print(r.round(3).to_string(index=False))
print(f'   standard deviation of the year-on-year ratio change: all {r["yoy_change_%"].std():.1f}%, outside 2020-23 {out(r)["yoy_change_%"].std():.1f}%; '
      f'of the year-on-year change in loads itself (outside 2020-23): {out(d).assign(g=lambda x: (x.actual/x.S_yearago-1)*100).g.std():.1f}%')

print('\n6. The two CSX weeks that look like filing errors (1,862 containers for the week ending 30 Jun 2017; 0 for 18 Sep 2020) dropped (all three railroads that week)')
W = S.weekly(); W.loc[pd.Timestamp('2017-06-30'), :] = np.nan; W.loc[pd.Timestamp('2020-09-18'), :] = np.nan
dc = S.build(0, W)
print('   ', three(dc))
for q in ('2018Q2', '2020Q3', '2021Q3'):
    a, b = d[d.quarter == q].iloc[0], dc[dc.quarter == q].iloc[0]
    print(f'   {q}: form miss {pct(pd.DataFrame([a]), "form").iloc[0]:+.1f}% -> {pct(pd.DataFrame([b]), "form").iloc[0]:+.1f}%; year-ago {pct(pd.DataFrame([a]), HARD).iloc[0]:+.1f}%')

print('\n7. Without both seen quarters (2025Q3 loads were seen as 2026Q3\'s comparative)')
x = d[~d.quarter.isin(['2025Q3', '2026Q3'])]; L8 = d.tail(8)
for name, y in (('outside 2020-23', out(x)), ('last 8, 6 unseen', L8[~L8.quarter.isin(['2025Q3', '2026Q3'])])):
    s = S.score(y, 'form', HARD); print(f"   {name}: {s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%")

print('\n8. Last 8 against every simple forecast (wins, of, simple forecast\'s average miss); the form\'s miss is', S.score(d.tail(8), 'form', HARD)['miss'], '%')
print('   ', S.score(d.tail(8), 'form', HARD)['all'])
print('   Outside 2020-23 against every simple:', S.score(out(d), 'form', HARD)['all'], 'form miss', S.score(out(d), 'form', HARD)['miss'], '%')

print('\n9. Per quarter (misses in %, + = too high); win = form closer than year-ago and lead > 0')
t = d[['quarter', 'results_date', 'forecast_date', 'lead_days', 'weeks', 'actual']].copy()
t['form'] = d.form.round(0).astype('Int64')
for c in ('form', 'form_a_lastq', 'form_b_bnsf', 'S_yearago', 'S_last', 'S_growth', 'S_avg2y'):
    t[c + '%'] = pct(d, c).round(1)
t['win'] = np.where((pct(d, 'form').abs() < pct(d, HARD).abs()) & (d.lead_days > 0), 'win', '')
t['rev_form%'] = pct(d, 'form_c_rev', 'actual_rev').round(1)
print(t.to_string(index=False))
