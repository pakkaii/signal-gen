"""Builds reported.csv from the two independent extractions (plus extraction/corrections.csv: printed figures both missed, found by the review) (extraction/reports_{A,B}{1,2,3}.csv agree on all 190 rows; A is used),
cumulative columns as first published in each announcement; Q1 = Q1, Q2 = H1 - Q1, Q3 = 9M - H1, Q4 = FY - 9M; each quarter dated to the
HKEXnews filing of the announcement that completes it.
Frozen rule (frozen_choices.json, 'figure'): core business revenue on HKEX's current definition = revenue and other income - Corporate Funds
net investment income - donation income, each as printed in the same release. If it cannot be determined for at least 80% of quarters
from 2010 on, the figure is revenue and other income (total) for every quarter, with the form's lines 'on that basis'. Read here as:
M = total net investment income (all funds) and O = total - A - M. Columns written:
  quarter, published, core (the figure used by score.py), A (trading fees and trading tariff + clearing and settlement fees),
  M (as used by score.py), and for side views: cbr (core on the current definition), M_mc (Margin + Clearing House Funds NII), R, nii, C, D."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
d = pd.concat([pd.read_csv(H/f'extraction/reports_A{i}.csv') for i in (1, 2, 3)]).drop_duplicates(['file', 'column'])
c = d[d.column == 'cum'].drop_duplicates(['year', 'period']).copy()
for r in pd.read_csv(H/'extraction'/'corrections.csv').itertuples():      # printed figures both extractions missed (found by the review)
    k = (c.year == r.year) & (c.period == r.period)
    if r.field == 'M_mc': c.loc[k, 'M_fix'] = r.value
    else: c.loc[k, r.field] = r.value
c['R'] = c.revenue_and_other_income; c['A'] = c.trading_fees + c.clearing_fees; c['nii'] = c.nii_total
c['C'] = c.nii_corporate_funds; c['D'] = c.donation_income.fillna(0); c['M_mc'] = (c.nii_margin_funds + c.nii_clearing_house_funds).fillna(c.get('M_fix'))
c['cbr'] = c.R - c.C - c.D
cum = {(int(r.year), r.period): r for r in c.itertuples()}
order = ['Q1', 'H1', '9M', 'FY']
rows = []
for (y, p), r in sorted(cum.items()):
    i = order.index(p)
    prev = cum.get((y, order[i-1])) if i else None
    if i and prev is None: continue
    q = {k: getattr(r, k) - (getattr(prev, k) if prev is not None else 0) for k in ('R', 'A', 'nii', 'C', 'D', 'M_mc', 'cbr')}
    rows.append(dict(quarter=f'{y}Q{i+1}', published=r.filed_date, source=r.file, **q))
Q = pd.DataFrame(rows)
Q = Q[Q.quarter >= '2008Q1'].sort_values('quarter')
span = Q[Q.quarter >= '2010Q1']
share = span.cbr.notna().mean()
use_total = share < 0.8
print(f'core business revenue (current definition) determinable for {int(span.cbr.notna().sum())} of {len(span)} quarters 2010Q1-{span.quarter.max()} '
      f'({share:.1%}); frozen threshold 80% -> figure = {"revenue and other income (total)" if use_total else "core business revenue"}')
Q['core'] = Q.R if use_total else Q.cbr
Q['M'] = Q.nii if use_total else Q.M_mc
Q = Q[['quarter', 'published', 'core', 'A', 'M', 'cbr', 'M_mc', 'R', 'nii', 'C', 'D', 'source']].round(3)
Q.to_csv(H/'reported.csv', index=False)
print(Q.to_string(index=False))
print('quarters with M missing (2010 on):', list(Q[(Q.quarter >= '2010Q1') & Q.M.isna()].quarter))
