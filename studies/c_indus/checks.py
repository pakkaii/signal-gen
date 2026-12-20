"""Checks on the first run (score.py is not edited; its output is in score_first_run.txt). Prints only (run with > checks_output.txt).
1 per-quarter table; 2 PAMA posting day (lead); 3 weight 1.6 / 3.0; 4 noise on monthly units; 5 how many quarters the result hangs on;
6 the company's own unit counts against PAMA's; 7 the last 8 in detail; 8 pooled with Millat (information only); 9 the seen quarters."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
HARD = 'S_last'
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
pct = lambda x, c: (x[c] - x.actual) / x.actual * 100
d = pd.read_csv(H/'periods.csv')


def views(d, f='form'):
    L8 = d.dropna(subset=[f]).tail(8)
    r = {}
    for name, x in (('outside', out(d)), ('before L8', out(d[~d.quarter.isin(L8.quarter)])), ('last 8', L8)):
        s = S.score(x, f, HARD); r[name] = (s['wins'], s['of'], s['miss'], s['hard_miss'])
    return r


print('1. Per quarter (percent error; + means too high; win = smaller miss than S_last and a lead)')
t = d[['quarter', 'published', 'lead_days', 'actual', 'car', 'imv', 'drift']].copy()
for c in ['form', 'form_d1', 'form_w1', 'S_last', 'S_yearago']:
    t[c + '%'] = pct(d, c).round(1)
t['win'] = (pct(d, 'form').abs() < pct(d, 'S_last').abs()) & (d.lead_days > 0)
t['seen'] = d.quarter.isin(S.SEEN)
print(t.dropna(subset=['form%']).to_string(index=False))

print('\n2. PAMA posting day. Frozen: assumed the 10th of the next month (forecast date the 11th). One measured posting: November 2026 on'
      ' 12 December (studies/c_millat). Forecast date = posting day + 1; a quarter with no lead is a loss.')
R = pd.read_csv(H/'reported.csv', parse_dates=['published'])
for day in (10, 12, 15, 20, 25):
    x = d.copy()
    fd = pd.PeriodIndex(x.quarter, freq='Q').asfreq('M', 'e') + 1
    x['lead_days'] = (pd.to_datetime(x.published) - (fd.to_timestamp() + pd.Timedelta(days=day))).dt.days
    # earlier company figures do not change for these quarters: every previous quarter's report came out at least a month before
    print(f'  posted on the {day}th:', views(x), ' quarters with no lead (outside 2020-23):', list(out(x)[(out(x).lead_days <= 0) & out(x).form.notna()].quarter))
moved = []
for r in d.itertuples():
    f10 = pd.Period(r.quarter, 'Q').asfreq('M', 'e').to_timestamp(how='s') + pd.DateOffset(months=1, days=10)
    other = R[(R.quarter != r.quarter) & (R.published >= f10) & (R.published < f10 + pd.Timedelta(days=10))]
    if len(other): moved.append((r.quarter, list(other.quarter)))
print('  other quarters published between the 11th and the 21st (a later posting day would add them as inputs):', moved or 'none')

print('\n3. Weight on the Fortuner/IMV line (frozen 2.2; side checks only)')
for w in (1.0, 1.6, 2.2, 3.0):
    print(f'  w={w}:', views(S.build(w)))

print('\n4. Noise on monthly units (each month x (1 + e), e normal with sd 2/5/10%), 300 trials; share of trials where the outside-2020-23'
      ' count stays at least 70%, the miss stays at least 10% smaller, and the last 8 stays at least 5 of 8')
U0 = pd.read_csv(H/'units_monthly.csv')
rng = np.random.default_rng(20261220)
for sd in (0.02, 0.05, 0.10):
    ok70 = okmiss = ok8 = 0; wins = []
    for _ in range(300):
        U = U0.copy(); U['car'] *= 1 + rng.normal(0, sd, len(U)); U['imv'] *= 1 + rng.normal(0, sd, len(U))
        U.to_csv(H/'_noise_units.csv', index=False)
        orig = H/'units_monthly.csv'; tmp = H/'_units_backup.csv'
        orig.replace(tmp); (H/'_noise_units.csv').replace(orig)
        try:
            v = views(S.build())
        finally:
            orig.replace(H/'_noise_units.csv'); tmp.replace(orig)
        wins.append(v['outside'][0]); ok70 += v['outside'][0] >= 0.7*v['outside'][1]; okmiss += v['outside'][2] <= 0.9*v['outside'][3]; ok8 += v['last 8'][0] >= 5
    (H/'_noise_units.csv').unlink()
    print(f'  sd {sd:.0%}: median wins {np.median(wins):.0f}/26; >=70% in {ok70/3:.0f}%; miss 10% smaller in {okmiss/3:.0f}%; last 8 >=5 in {ok8/3:.0f}%')

print('\n5. How many quarters the result hangs on (outside 2020-23): wins by margin (S_last miss - form miss, points), smallest first')
o = out(d).dropna(subset=['form']).copy()
o['margin'] = (pct(o, 'S_last').abs() - pct(o, 'form').abs()).round(2)
print(o.sort_values('margin')[['quarter', 'margin']].head(10).to_string(index=False))
print('  19/26 is 73%: losing one more win gives 18/26 = 69%, under the bar. Wins within 1 point:', int(((o.margin > 0) & (o.margin < 1)).sum()))

print('\n6. Company unit counts (directors\' reviews: CKD + CBU vehicles sold, cumulative) against PAMA (car + IMV, local assembly only)')
A = pd.concat([pd.read_csv(H/f'extraction/reports_A_{p}.csv') for p in ('old', 'new')]).dropna(subset=['period', 'company_units_cum'])
U0['m'] = pd.PeriodIndex(U0.month, freq='M')
rows = []
for r in A.itertuples():
    fy = int(r.fy); n = {'Q1': 3, 'H1': 6, '9M': 9, 'FY': 12}[r.period]
    ms = pd.period_range(f'{fy-1}-07', periods=n, freq='M')
    p = U0[U0.m.isin(ms)][['car', 'imv']].sum().sum()
    rows.append(dict(fy=fy, period=r.period, company=int(r.company_units_cum), pama=int(p), diff_pct=round((r.company_units_cum/p - 1)*100, 1)))
print(pd.DataFrame(rows).sort_values(['fy', 'period']).to_string(index=False))

print('\n7. The last 8 (all against S_last)')
L8 = d.dropna(subset=['form']).tail(8)
print(t[t.quarter.isin(L8.quarter)][['quarter', 'drift', 'form%', 'form_d1%', 'S_last%', 'win', 'seen']].to_string(index=False))

print('\n8. Pooled with Millat Tractors (information only; each company against its own hardest simple forecast, outside 2020-23)')
M = pd.read_csv(H.parent/'c_millat'/'periods.csv')
mo = out(M).dropna(subset=['form', 'S_avg2y'])
mw = int((pct(mo, 'form').abs() < pct(mo, 'S_avg2y').abs()).sum())
io = out(d).dropna(subset=['form'])
iw = int(((pct(io, 'form').abs() < pct(io, 'S_last').abs()) & (io.lead_days > 0)).sum())
print(f'  Millat {mw}/{len(mo)}, Indus {iw}/{len(io)}, pooled {mw+iw}/{len(mo)+len(io)} ({(mw+iw)/(len(mo)+len(io)):.0%})')

print('\n9. Seen quarters (2025Q3-2026Q3) left out: outside 2020-23 not seen', S.score(out(d[~d.quarter.isin(S.SEEN)]), 'form', HARD)['wins'],
      'of', len(out(d[~d.quarter.isin(S.SEEN)]).dropna(subset=['form'])))
