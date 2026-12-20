"""Scores both forms side by side: the first form (frozen_choices.json, ratio fuel term) and form_add (frozen_choices_addendum.json,
additive fuel term 1 + 0.05 x (D_q - D_{q-1})). Uses score.py's build() and score() unchanged; writes scores_additive.csv and
quarters_additive.csv. Past scores of form_add are hindsight (side form): they cannot change the verdict."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
C = 0.05

d, _, _ = S.build()
Dq = S.diesel()
P = lambda s: pd.Period(s, 'Q')
d['fuel_ratio'] = d.form_noFX / d.base
d['fuel_add'] = [1 + C * (Dq(P(q)) - Dq(P(q) - 1)) for q in d.quarter]
d['form_add'] = d.form_nofuel * d.fuel_add
d.to_csv(H / 'quarters_additive.csv', index=False, float_format='%.6g')

out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
cp, ck = d[d.basis == 'CP'], d[d.basis == 'CPKC']
views = {'UNSEEN CP outside 2020-23 (2016Q2-2019Q4)': out(cp), 'UNSEEN CP 2020-22': cp[cp.quarter >= '2020Q1'], 'UNSEEN CP all': cp,
         'SEEN CPKC outside 2020-23': out(ck), 'SEEN CPKC all 2023Q4-2026Q3': ck, 'last 8 (2024Q4-2026Q3)': ck[ck.quarter >= '2024Q4']}
rows = []
for hard in ('S_last', 'S_avg4'):
    print(f'\n######## against {hard}' + (' (hardest simple, fixed in the first test)' if hard == 'S_last' else ' (near-tie, shown beside it)'))
    for f in ('form', 'form_add', 'form_nofuel', 'base'):
        print(f'== {f}')
        for v, x in views.items():
            s = S.score(x, f, hard, fallback='S_last' if ('CPKC' in v or 'last 8' in v) else None)
            rows.append(dict(against=hard, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
            print(f"  {v:44} {s['wins']:>2}/{s['of']:<2} miss {s['miss']:>5}% v {s['hard_miss']}%  ({(1 - s['miss'] / s['hard_miss']) * 100:+.0f}% smaller)")
pd.DataFrame(rows).to_csv(H / 'scores_additive.csv', index=False)

pct = lambda c: ((d[c] - d.actual) / d.actual * 100).round(2)
t = d[['basis', 'quarter', 'D', 'D_prev']].copy()
t['fuel_ratio'] = d.fuel_ratio.round(4); t['fuel_add'] = d.fuel_add.round(4)
for c in ('form', 'form_add', 'base', 'S_last', 'S_avg4'):
    t[c + '%'] = pct(c)
t['add_beats_S_last'] = (pct('form_add').abs() < pct('S_last').abs()) & (d.lead_days > 0)
print('\nPer quarter (percent error; + means too high)\n' + t.to_string(index=False))
big = t[(t['form%'] - t['form_add%']).abs() > 1]
print('\nQuarters where the two forms differ by more than 1 point:', list(big.quarter))
