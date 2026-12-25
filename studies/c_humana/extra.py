"""Information after the first score; changes no rule. Reads periods.csv and the inputs.   extra.py > extra.txt"""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'periods.csv', index_col='quarter'); y = pd.Series(P.index.str[:4].astype(int), index=P.index); C = P[(~y.between(2020, 2023)) & P[['form', 'S_guid']].notna().all(axis=1)].index; Q1 = P.index.str.endswith('Q1')
m = lambda s: (s / P.actual - 1).abs() * 100
def line(name, k, r, f='form'): a, b = m(P[f])[k], m(r)[k]; print(f'{name:70}{(a < b).sum():>3} of {len(k):<3} {a.mean():.2f}% v {b.mean():.2f}%')
g18 = (55800 + 56400) / 2 / 4 - (13189 - 12824); print(f'2018Q1 with the guidance of 7 February 2018: guidance forecast {g18:.0f}, miss {100 * (g18 / P.actual["2018Q1"] - 1):.2f}%')
line('counted 18, against year ago x growth', C, P.S_growth); C19 = C.insert(0, '2018Q1'); line('with 2018Q1 added', C19, P.S_growth)
all23 = P[(~y.between(2020, 2023)) & P.form.notna()].index; line('every scorable quarter outside 2020-23 (from 2017Q1)', all23, P.S_growth)
mix = lambda s: P.S_last.where(~Q1, s)
line('counted 18, against last quarter but growth in January-March', C, mix(P.S_growth)); line('counted 18, against last quarter but guidance in January-March', C, mix(P.S_guid)); line('  its last 8', C[-8:], mix(P.S_guid))
print('smallest winning margins against year ago x growth, points:'); d = (m(P.S_growth) - m(P.form))[C]; print(d[d > 0].sort_values().head(4).round(3).to_dict())
n = C[~C.str.endswith('Q1')]; print('April to December, counted: size of change from last quarter, average', round(m(P.S_last)[n].mean(), 2), '%; correlation of forecast change with actual change', round(np.corrcoef(P.form[n] / P.S_last[n], P.actual[n] / P.S_last[n])[0, 1], 2))
# January to March by product: forecast v printed, rebuilt from the inputs by a separate route
R = pd.read_csv(H / 'products.csv', index_col='period'); V = pd.read_csv(H / 'revenue.csv', index_col='period').value; M = pd.read_csv(H / 'members_monthly.csv'); M['q'] = pd.PeriodIndex(M.month, freq='M').asfreq('Q').astype(str); A = M.groupby('q').mean(numeric_only=True); S = pd.read_csv(H / 'steps.csv', index_col='year')
for Y in (2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026):
    b, q = f'{Y-1}Q4', f'{Y}Q1'; c = 1 + (S.ma_change[Y] + S.coding_added[Y]) / 100; ds = (S.bid[Y] - S.base_premium[Y]) - (S.bid[Y-1] - S.base_premium[Y-1]); f = {}
    for k in ('ind', 'grp'): f[k] = R[k][b] * A[k][q] / A[k][b] * c + ds * 3 * A[k + '_d'][q] / 1e6
    f['pdp'] = R.pdp[b] * A.pdp[q] / A.pdp[b] * S.bid[Y] / S.bid[Y-1]; o = V[b] - R.loc[b, ['ind', 'grp', 'pdp']].sum(); f['other'] = o; act = {k: R[k][q] for k in ('ind', 'grp', 'pdp')}; act['other'] = V[q] - sum(act.values())
    assert abs(sum(f.values()) - P.form[q]) < 1; print(q, {k: f'{f[k]:.0f} v {act[k]:.0f}' for k in f}, f'members ind x{A.ind[q] / A.ind[b]:.3f}, premium per member forecast x{c:.3f} + {ds * 3:.0f} dollars, actual x{act["ind"] / R.ind[b] / (A.ind[q] / A.ind[b]):.3f}')
k = [q for q in C if q not in ('2025Q4', '2026Q1', '2026Q2', '2026Q3')]; line('counted, without 2025Q4 to 2026Q3 (member counts seen beforehand)', pd.Index(k), P.S_growth)
