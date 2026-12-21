"""Checks (score.py not edited). score_first_run.txt: first run (Ohio included, five 2023 Massachusetts months missing). score_corrected_run.txt:
after the review (2023 Massachusetts months added; Ohio left out because it posts after the forecast date). Prints only (> checks_output.txt).
1 coverage: covered GGR as a share of revenue by year (frozen 15% rule); 2 DraftKings against every simple forecast; 3 posting dates measured
from the servers' Last-Modified headers (requests_log.csv) against the assumed forecast date (quarter end + 25 days); 4 lead with the
measured posting; 5 margins; 6 what the covered states add up to."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
d = pd.read_csv(H/'periods.csv'); G = pd.read_csv(H/'ggr_quarterly.csv'); R = pd.read_csv(H/'revenue.csv')
pct = lambda x, c: (x[c] - x.actual)/x.actual*100

print('1. Covered GGR (all components with data) as a share of revenue, by calendar year')
G['year'] = G.quarter.str[:4]; R['year'] = R.quarter.str[:4]
for co in ('DKNG', 'RSI'):
    for y in ('2023', '2024', '2025'):
        g = G[(G.company == co) & (G.year == y)]
        full = g.groupby('component').quarter.nunique(); comps = list(full[full == 4].index)
        cov = g[g.component.isin(comps)].ggr.sum()/1e6; rev = R[(R.company == co) & (R.year == y)].revenue.sum()
        print(f'  {co} {y}: {cov:,.1f}m of revenue {rev:,.1f}m = {cov/rev:.1%} (full-year components: {", ".join(comps)})')
print('  Frozen rule: a company is scored only if covered revenue in the last full year before scoring (2023) is at least 15%.')

print('\n2. DraftKings, 2024 on, against each simple forecast')
x = d[(d.company == 'DKNG') & (d.quarter >= '2024Q1')].dropna(subset=['form'])
for c in S.SIMPLE:
    k = x[c].notna(); e = pct(x, 'form').abs()
    print(f'  {c}: {int(((e < pct(x, c).abs()) & (x.lead_days > 0))[k].sum())}/{int(k.sum())}, miss {e[k].mean():.2f}% v {pct(x, c).abs()[k].mean():.2f}%')

print('\n3. Measured posting dates (Last-Modified) of the state files, days after the end of the month they report')
L = pd.read_csv(H/'requests_log.csv')
L = L[(L.status == 200) & L.last_modified.notna()].copy()
L['lm'] = pd.to_datetime(L.last_modified, errors='coerce', utc=True).dt.tz_localize(None)
import re, calendar
MON = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
def month_of(u):
    m = re.search(r'PressRelease\d{4}/([A-Za-z]+)(\d{4})\.pdf', u) or re.search(r'MGC-(?:Revenue-Report-)?([A-Za-z]+)-(\d{4})', u) or re.search(r'MGC-Revenue-Report-([A-Za-z]+)-(\d{4})', u)
    if m and m.group(1).lower() in MON: return pd.Period(f'{m.group(2)}-{MON[m.group(1).lower()]:02d}', 'M')
    return None
def oh_month(u):
    m = re.search(r'(20\d\d)_Sports_Gaming_Revenue_Report(\d\d)', u)
    if m: return pd.Period(f'{m.group(1)}-{m.group(2)}', 'M')
    m = re.search(r'(20\d\d)/(20\d\d)_Sports_Gaming_Revenue_Report\.pdf', u)
    if m: return pd.Period(f'{m.group(2)}-12', 'M')
    m = re.search(r'December_(20\d\d)_Sports', u)
    return pd.Period(f'{m.group(1)}-12', 'M') if m else None
L['month'] = [month_of(u) or oh_month(u) for u in L.url]
L = L.dropna(subset=['month'])
L['days_after'] = [(lm - p.end_time).days for lm, p in zip(L.lm, L.month)]
for host, g in L.groupby('host'):
    print(f'  {host}: {len(g)} files; days after month end: median {g.days_after.median():.0f}, min {g.days_after.min()}, max {g.days_after.max()}'
          f' (Last-Modified may be a later re-upload, so these are upper bounds)')
    print('    quarter-end months:', [(str(p), int(dd)) for p, dd in zip(g.month, g.days_after) if p.month in (3, 6, 9, 12)][-8:])

print('\n4. Lead (results date - quarter end - 25 days) by company, scored quarters 2024 on')
for co, g in d[d.quarter >= '2024Q1'].groupby('company'):
    print(f'  {co}: min {g.lead_days.min()}, median {g.lead_days.median():.0f} days; results come {g.lead_days.min()+25}-{g.lead_days.max()+25} days after quarter end')

print('\n5. DraftKings margins, 2024 on (hardest simple forecast S_growth miss - form miss, points)')
x = x.copy(); x['margin'] = (pct(x, 'S_growth').abs() - pct(x, 'form').abs()).round(1); x['form%'] = pct(x, 'form').round(1)
print(x[['quarter', 'form%', 'margin', 'components']].to_string(index=False))

print('\n6. DraftKings without the 2023 inputs that use NY only (form from 2025 on, five components):')
y = x[x.quarter >= '2025Q1']; s = S.score(y, 'form', 'S_growth'); print(f'  {s["wins"]}/{s["of"]}, miss {s["miss"]}% v {s["hard_miss"]}%')

print('\n7. Before and after the seen holdout (DraftKings, against S_growth): quarters before 2024Q4 vs the last 8')
x2 = d[(d.company == 'DKNG')].dropna(subset=['form'])
for name, y in (('2023Q1-2024Q3 (before the holdout)', x2[x2.quarter < '2024Q4']), ('2024Q1-2024Q3 (outside 2020-23, before the holdout)', x2[(x2.quarter >= '2024Q1') & (x2.quarter < '2024Q4')]), ('2024Q4-2026Q3 (last 8, seen)', x2[x2.quarter >= '2024Q4'])):
    s = S.score(y, 'form', 'S_growth'); print(f'  {name}: {s["wins"]}/{s["of"]}, miss {s["miss"]}% v {s["hard_miss"]}%')
print('  Hindsight hardest simple forecast on 2024 on: ' + min(S.SIMPLE, key=lambda c: S.pm(x2[x2.quarter >= '2024Q1'], c).mean()))
print('\n8. Family verdict: RSI is left out by the 15% coverage rule, so the family is DraftKings alone (11 quarters from 2024). The pooled rows in'
      ' scores.csv include RSI for information only.')
print('\n9. Coverage without Ohio (it posts after the forecast date): ')
for co in ('DKNG', 'RSI'):
    g = G[(G.company == co) & (G.year == '2023')]
    full = g.groupby('component').quarter.nunique(); comps = list(full[full == 4].index)
    print(f'  {co} 2023: {g[g.component.isin(comps)].ggr.sum()/1e6:,.1f}m / {R[(R.company == co) & (R.year == "2023")].revenue.sum():,.1f}m ({", ".join(comps)})')
