"""Quarterly registrations of the group's brands, weights from frozen_choices.json. Writes registrations.csv (one row per quarter)."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; C = json.load(open(H / 'frozen_choices.json', encoding='utf8'))['weights']
D = []
for y in range(2011, 2027):
    f = H / f'data/cars_{y}.csv'; d = pd.read_csv(f) if f.exists() else pd.read_parquet(H / f'data/cars_{y}.parquet')
    d['date_reg'] = pd.to_datetime(d.date_reg); assert (d.date_reg.dt.year == y).all(); print(y, len(d), 'cars, last date', d.date_reg.max().date())
    D.append(d[d.maker.isin(['Nissan', 'Renault', 'Infiniti', 'TQ Wuling'])][['date_reg', 'maker', 'model']])
d = pd.concat(D, ignore_index=True); d['w'] = d.maker.map({k: C[k] for k in ('Renault', 'Infiniti', 'TQ Wuling')}); n = d.maker == 'Nissan'; d.loc[n, 'w'] = d[n].model.map(C['Nissan'])
out = d[n & d.w.isna()]; print('Nissan not counted (private or used imports, unknown):', len(out), 'of', n.sum()); print(out.groupby([out.date_reg.dt.year, 'model']).size().sort_values(ascending=False).head(25).to_string())
print(d[n].assign(y=d.date_reg.dt.year).pivot_table(index='model', columns='y', values='maker', aggfunc='count', fill_value=0).loc[lambda x: x.sum(axis=1) > 100].to_string())
k = d[d.w.notna()].copy(); k['q'] = k.date_reg.dt.to_period('Q'); two = k.date_reg.dt.month % 3 != 0
R = pd.DataFrame({'units': k.groupby('q').size(), 'W': k.groupby('q').w.sum(), 'units2': k[two].groupby('q').size(), 'W2': k[two].groupby('q').w.sum()})
for m in ('Nissan', 'Renault', 'Infiniti', 'TQ Wuling'): R[m] = k[k.maker == m].groupby('q').size()
R = R.fillna(0); R.index.name = 'quarter'; R['complete'] = [q < pd.Period('2026Q4') for q in R.index]
R.round(2).to_csv(H / 'registrations.csv'); print(R.round(1).to_string())
