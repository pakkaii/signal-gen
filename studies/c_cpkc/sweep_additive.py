"""Check on score_additive.py (written after its run, which is not changed): how the additive fuel term's constant c moves the result,
which quarters the unseen win count hangs on, and the first form without Q3 2016. Reads quarters_additive.csv; prints only."""
import pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
d = pd.read_csv(H / 'quarters_additive.csv')
yrs = ['2020', '2021', '2022', '2023']
V = {'unseen CP outside 2020-23': (d.basis == 'CP') & ~d.quarter.str[:4].isin(yrs), 'unseen CP 2020-22': (d.basis == 'CP') & d.quarter.str[:4].isin(yrs),
     'seen CPKC outside 2020-23': (d.basis == 'CPKC') & ~d.quarter.str[:4].isin(yrs), 'last 8': (d.basis == 'CPKC') & (d.quarter >= '2024Q4')}
err = lambda x, c: ((x[c] - x.actual) / x.actual).abs() * 100


def line(x, f):
    e, h = err(x, f), err(x, 'S_last')
    return f"{int(((e < h) & (x.lead_days > 0)).sum())}/{len(x)} {e.mean():.2f}%"


print('1. Constant c in 1 + c x (D_q - D_{q-1}) (frozen: 0.05), against S_last: wins/quarters, average miss')
for c in (0, 0.01, 0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.10, 0.12, 0.15, 0.20):
    x = d.assign(f=d.form_nofuel * (1 + c * (d.D - d.D_prev)))
    print(f'  c={c:<5}' + ''.join(f'  {k}: {line(x[m], "f"):>13}' for k, m in V.items()))

u = d[V['unseen CP outside 2020-23']].copy()
for c in ('form', 'form_add', 'form_nofuel', 'S_last'):
    u[c + '%'] = err(u, c).round(2)
u['add_win'] = (u['form_add%'] < u['S_last%']) & (u.lead_days > 0)
u['nofuel_win'] = (u['form_nofuel%'] < u['S_last%']) & (u.lead_days > 0)
print('\n2. Unseen quarters where form_add and the no-fuel form differ in winning:')
print(u[u.add_win != u.nofuel_win][['quarter', 'form_add%', 'form_nofuel%', 'S_last%']].to_string(index=False))
print('   form_add wins closest to the line (margin = S_last miss - form_add miss, points):')
w = u[u.add_win].assign(margin=lambda x: (x['S_last%'] - x['form_add%']).round(2)).sort_values('margin')
print(w[['quarter', 'form_add%', 'S_last%', 'margin']].head(4).to_string(index=False))

x = u[u.quarter != '2016Q3']
print(f"\n3. Unseen outside 2020-23 without 2016Q3: first form {line(x, 'form')}, form_add {line(x, 'form_add')}, no fuel {line(x, 'form_nofuel')}, S_last {err(x, 'S_last').mean():.2f}%")
