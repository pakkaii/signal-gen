"""Checks before scoring (no forecast here): year totals, order totals, peaks against the company's printed average."""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
R = pd.read_csv(H / 'revenue.csv'); R.index = pd.PeriodIndex(R.quarter, freq='Q')
year = {2015: 1536, 2016: 1584, 2017: 1578, 2018: 1754, 2019: 1652, 2020: 1740, 2021: 1824, 2022: 2077, 2023: 2214, 2024: 2269, 2025: 2429}
for y, t in year.items():
    s = R.actual[R.index.year == y].sum(); print(y, s, t, 'ok' if s == t else 'DIFFERS')
L = []
for y in range(2014, 2027):
    d = pd.read_csv(H / f'data/demand/PUB_Demand_{y}.csv', skiprows=3); d['m'] = d.Date.str[:7]
    L.append(d)
D = pd.concat(L); D['Ontario Demand'] = pd.to_numeric(D['Ontario Demand']); n = D.groupby('m').size(); print('hours missing in full months:', [(m, k, pd.Period(m).days_in_month * 24) for m, k in n.items() if k != pd.Period(m).days_in_month * 24])
M = D.groupby('m')['Ontario Demand'].max(); M.index = pd.PeriodIndex(M.index, freq='M'); Q = M.groupby(M.index.asfreq('Q')).mean()
c = pd.DataFrame({'ours': Q.round(0), 'printed': R.peak_printed}).dropna(); c['diff'] = c.ours - c.printed; print(c.T.to_string(max_cols=60)); print(c['diff'].abs().describe())
# peaks.csv was written once from M, with the IESO copyright line put on top; it is not rewritten here
