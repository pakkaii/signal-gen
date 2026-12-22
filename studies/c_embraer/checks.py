"""Checks on the first run (score.py not edited; output in score_first_run.txt). Prints only (> checks_output.txt).
1 the 2018 segment break (services moved out of Commercial Aviation in 2018Q1; 2017 was printed with services); 2 weight sensitivity;
3 bias (are misses one-sided lately?); 4 margins and how many quarters the result hangs on; 5 the last 8 in detail; 6 lead."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
HARD = 'S_yearago'
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
pct = lambda x, c: (x[c] - x.actual)/x.actual*100
d = pd.read_csv(H/'periods.csv')


def views(d, f='form'):
    L8 = d.dropna(subset=[f, 'actual']).tail(8); r = {}
    for name, x in (('outside 2020-23', out(d)), ('before last 8', out(d[~d.quarter.isin(L8.quarter)])), ('last 8', L8)):
        s = S.score(x, f, HARD); r[name] = f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%"
    return r


print('1. Without the 2018 segment break (2018Q1-Q4 use 2017 revenue printed with services as the year-ago base)')
x = d[~d.quarter.str.startswith('2018')]
print('  ', views(x))
print('   2018 quarters:', [(r.quarter, round((r.form - r.actual)/r.actual*100, 1), round((r.S_yearago - r.actual)/r.actual*100, 1)) for r in d[d.quarter.str.startswith('2018')].itertuples()])

print('\n2. Weight on the larger E-Jets (frozen 1.4; side checks only)')
for w in (1.0, 1.2, 1.4, 1.6, 2.0):
    S.W = {'e170': 1, 'e175': 1, 'e190': w, 'e195': w, 'e190_e2': w, 'e195_e2': w}
    print(f'  w={w}:', views(S.build()))
S.W = {'e170': 1, 'e175': 1, 'e190': 1.4, 'e195': 1.4, 'e190_e2': 1.4, 'e195_e2': 1.4}

print('\n3. Bias: average signed miss of the form (+ = too high), by era')
for a, b in (('2012Q1', '2015Q4'), ('2016Q1', '2019Q4'), ('2020Q1', '2023Q4'), ('2024Q1', '2026Q4')):
    y = d[(d.quarter >= a) & (d.quarter <= b)].dropna(subset=['form'])
    e = pct(y, 'form'); print(f'  {a}-{b}: mean {e.mean():+.1f}%, too low in {int((e < 0).sum())} of {len(e)}')

print('\n4. Margins outside 2020-23 (year-ago miss - form miss, points), closest first')
o = out(d).dropna(subset=['form']).copy(); o['margin'] = (pct(o, HARD).abs() - pct(o, 'form').abs()).round(1)
print(o.sort_values('margin', key=abs)[['quarter', 'margin']].head(10).to_string(index=False))
print(f'  33/43 = 77%: wins can drop to 31/43 (72%) and still meet 70%; within 2 points: {int(((o.margin > 0) & (o.margin < 2)).sum())} wins')

print('\n5. Last 8 (seen: 2025Q3, 2026Q3)')
L8 = d.dropna(subset=['form']).tail(8).copy()
L8['form%'] = pct(L8, 'form').round(1); L8['year_ago%'] = pct(L8, HARD).round(1); L8['count_form%'] = pct(L8, 'form_count').round(1)
print(L8[['quarter', 'deliveries', 'form%', 'count_form%', 'year_ago%']].to_string(index=False))

print('\n6. Lead (results date - assumed delivery release, quarter end + 3 days): min', int(d.lead_days.min()), 'median', int(d.lead_days.median()),
      'days. The delivery release itself could not be read (embraer.com terms forbid downloads); the scout measured 2 Oct 2026 for Q3 2026.')

print('\n7. Delivery release day (the review found the separate releases came 10-22 days after the quarter in 2012-2025, about 3 days in 2026):')
R0 = pd.read_csv(H/'reported.csv', parse_dates=['results_date'])
for day in (3, 10, 15, 22, 25, 30):
    x = d.copy()
    fd = pd.PeriodIndex(x.quarter, freq='Q').end_time.normalize() + pd.Timedelta(days=day)
    x['lead_days'] = (pd.to_datetime(x.results_date) - fd).dt.days
    # simple forecasts use the previous quarter's results, always out before day 30 (checked by the review); the form's inputs are year-ago
    print(f'  day {day}:', views(x), ' no lead (outside 2020-23):', int((out(x).lead_days <= 0).sum()))

print('\n8. Noise: one jet moved between the E1 (weight 1) and E2 (weight 1.4) groups, up or down, in a random half of quarters; 1000 trials')
rng = np.random.default_rng(20261222); ok_out = ok_pre = ok_l8 = 0
base = S.build
R = pd.read_csv(H/'reported.csv')
import tempfile, shutil
for t in range(1000):
    Rn = R.copy()
    flip = rng.random(len(Rn)) < 0.5; sgn = rng.choice([-1, 1], len(Rn))
    mv = np.where(flip, sgn, 0)
    Rn['e175'] = (Rn.e175 + mv).clip(lower=0); Rn['e195_e2'] = (Rn.e195_e2 - mv).clip(lower=0)
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); Rn.to_csv(td/'reported.csv', index=False); S.H = td; dn = S.build()
    S.H = H
    L8 = dn.dropna(subset=['form', 'actual']).tail(8)
    so = S.score(out(dn), 'form', HARD); sp = S.score(out(dn[~dn.quarter.isin(L8.quarter)]), 'form', HARD); s8 = S.score(L8, 'form', HARD)
    ok_out += so['wins'] >= 0.7*so['of'] and so['miss'] < so['hard_miss']; ok_pre += sp['wins'] >= 0.7*sp['of']; ok_l8 += s8['wins'] >= 5
print(f'  outside bar held in {ok_out/10:.0f}% of trials; before-last-8 bar in {ok_pre/10:.0f}%; last 8 at least 5 of 8 in {ok_l8/10:.0f}%')

print('\n9. Noise, harsher (as in the review): one jet added to or removed from one group (E1 or E2, at random) in a random half of quarters; 1000 trials')
ok_out = ok_pre = ok_l8 = 0
for t in range(1000):
    Rn = R.copy()
    flip = rng.random(len(Rn)) < 0.5; sgn = rng.choice([-1, 1], len(Rn)); grp = rng.random(len(Rn)) < 0.5
    mv = np.where(flip, sgn, 0)
    Rn['e175'] = (Rn.e175 + np.where(grp, mv, 0)).clip(lower=0); Rn['e195_e2'] = (Rn.e195_e2 + np.where(grp, 0, mv)).clip(lower=0)
    Rn['commercial_total'] = Rn.commercial_total + mv
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); Rn.to_csv(td/'reported.csv', index=False); S.H = td; dn = S.build()
    S.H = H
    L8 = dn.dropna(subset=['form', 'actual']).tail(8)
    so = S.score(out(dn), 'form', HARD); sp = S.score(out(dn[~dn.quarter.isin(L8.quarter)]), 'form', HARD); s8 = S.score(L8, 'form', HARD)
    ok_out += so['wins'] >= 0.7*so['of'] and so['miss'] < so['hard_miss']; ok_pre += sp['wins'] >= 0.7*sp['of']; ok_l8 += s8['wins'] >= 5
print(f'  outside bar held in {ok_out/10:.0f}% of trials; before-last-8 bar in {ok_pre/10:.0f}%; last 8 at least 5 of 8 in {ok_l8/10:.0f}%')
