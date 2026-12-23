"""prices.csv -> prices_used.csv (with the date each price became public); chinacoal_revenue.csv -> revenue_chinacoal.csv (quarters)."""
import pathlib, re
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
p = pd.read_csv(H / 'prices.csv'); p = p.dropna(subset=['price'])
p['public'] = pd.to_datetime(p.source_file.str.extract(r'(20\d{6})')[0])
N = {'shenhua': dict(coal='coal', power='power', polyethylene='pe', polypropylene='pp', power_coal_fired='power'), 'chinacoal': dict(own_coal='own', traded_coal='traded', polyethylene='pe', polypropylene='pp', urea='urea', methanol='methanol')}
p['k'] = [N[c].get(x) for c, x in zip(p.company, p['product'])]; p = p.dropna(subset=['k'])
p['own'] = p['product'] == 'power_coal_fired'                                        # used only for the years without an all-power tariff
p = p.sort_values('own').drop_duplicates(['company', 'year', 'k'])[['company', 'year', 'k', 'price', 'public']].rename(columns={'k': 'product'}).sort_values(['company', 'product', 'year']); p.to_csv(H / 'prices_used.csv', index=False)
print(p.groupby(['company', 'product']).year.agg(['min', 'max', 'count'])); print('bad public dates:', p[(p.public.dt.year != p.year + 1)].values.tolist())
r = pd.read_csv(H / 'chinacoal_revenue.csv').dropna(subset=['revenue_rmb_m']); r = r.sort_values('date').drop_duplicates('period'); C = {k: (v, d) for k, v, d in zip(r.period, r.revenue_rmb_m, r.date)}; O = []
for y in range(2009, 2027):
    for k, (a, b) in enumerate((('Q1', None), ('H1', 'Q1'), ('-9M', 'H1'), ('FY', '-9M')), 1):
        a, b = f'{y}{a}', b and f'{y}{b}'
        if a in C and (b is None or b in C):
            v = C[a][0] - (C[b][0] if b else 0); note = 'mixes accounting bases (differ by about 1% of the year before 2013)' if y < 2013 and k > 1 else ''
            if f'{y}Q{k}' in C and k > 1: assert abs(C[f'{y}Q{k}'][0] - v) < 60 or print('printed quarter differs', y, k, C[f'{y}Q{k}'][0], v)
            O.append([f'{y}Q{k}', C[a][1], round(v, 1), round(v, 1), note])
pd.DataFrame(O, columns='quarter results_date actual asof_input note'.split()).to_csv(H / 'revenue_chinacoal.csv', index=False); print(len(O), [o[0] for o in O][:14])
