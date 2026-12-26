"""Cars registered per three months, by the brand rules in frozen_choices.json. Writes registrations.csv (our own totals; source data.gov.my, CC BY 4.0)."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'c_tan_chong_motor/data'; W = json.load(open(H / 'frozen_choices.json', encoding='utf8'))['price_weights_RM_thousand']
WIN = {'Mazda': ('2011-01-01', '2026-12-31'), 'Peugeot': ('2021-02-01', '2023-11-30'), 'Kia': ('2021-04-01', '2025-11-28'), 'Xpeng': ('2024-03-14', '2026-11-16')}
qn = lambda s: (s.dt.to_period('M') + (-(s.dt.month - 1) % 3)).astype(str)      # January, April, July, October close the quarters
K, T = [], []
for y in range(2011, 2027):
    f = D / f'cars_{y}.csv'; d = pd.read_csv(f) if f.exists() else pd.read_parquet(D / f'cars_{y}.parquet')
    d['date_reg'] = pd.to_datetime(d.date_reg); assert (d.date_reg.dt.year == y).all(); print(y, len(d), 'cars, first', d.date_reg.min().date(), 'last', d.date_reg.max().date())
    T.append(qn(d.date_reg).value_counts()); K.append(d[d.maker.isin(list(WIN))][['date_reg', 'maker', 'model']].astype({'maker': str, 'model': str}))
k = pd.concat(K, ignore_index=True); k['q'] = qn(k.date_reg)
k = k[[a <= t <= b for t, (a, b) in zip(k.date_reg, ((pd.Timestamp(WIN[m][0]), pd.Timestamp(WIN[m][1])) for m in k.maker))]]
k['w'] = [W[m].get(x, W[m].get('other')) for m, x in zip(k.maker, k.model)]
print('Mazdas left out as private imports:', int(k.w.isna().sum())); k = k[k.w.notna()]
G = pd.DataFrame({'U': k.groupby('q').size(), 'mazda': k[k.maker == 'Mazda'].groupby('q').size(), 'W': k.groupby('q').w.sum().round(0), 'T': pd.concat(T).groupby(level=0).sum()})
for m in ('Kia', 'Peugeot', 'Xpeng'): G[m.lower()] = k[k.maker == m].groupby('q').size()
G = G.fillna(0).astype(int); G.index.name = 'quarter'; G = G.loc['2011-04':'2026-10']; G.to_csv(H / 'registrations.csv'); print(G.to_string())
