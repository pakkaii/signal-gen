"""Cars registered per quarter: the makes in frozen_choices.json and all makes together. Writes registrations.csv."""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = []
for y in range(2011, 2027):
    f = H / f'data/cars_{y}.csv'; d = pd.read_csv(f, usecols=['date_reg', 'maker']) if f.exists() else pd.read_parquet(H / f'data/cars_{y}.parquet', columns=['date_reg', 'maker'])
    d['date_reg'] = pd.to_datetime(d.date_reg); assert (d.date_reg.dt.year == y).all(); D.append(d)
d = pd.concat(D, ignore_index=True); q = d.date_reg.dt.to_period('Q')
R = pd.DataFrame({m: (d.maker == m).groupby(q).sum() for m in ('Perodua', 'Volvo', 'Volkswagen')}); R['all_makes'] = d.groupby(q).size(); R.index.name = 'quarter'
R = R[R.index < pd.Period('2026Q4')]; R.to_csv(H / 'registrations.csv'); print(len(R), 'quarters,', R.index[0], 'to', R.index[-1], '; last date in the files', d.date_reg.max().date())
