"""Monthly prices in each firm's currency -> prices.csv (one column per good and currency). World Bank Pink Sheet (2 Dec 2026), Statistics Canada 18-10-0266 (17 Dec 2026), ECB rates (monthly average)."""
import pathlib, zipfile, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
R = list(openpyxl.load_workbook(D / 'CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True))
W = {'copper': 'Copper', 'coffee': 'Coffee, Arabica', 'gold': 'Gold', 'cotton': 'Cotton, A Index', 'lead': 'Lead'}
P = pd.DataFrame({k: {pd.Period(r[0].replace('M', '-'), 'M'): r[R[4].index(v)] for r in R[6:] if r[0]} for k, v in W.items()}).astype(float)
d = pd.read_csv(zipfile.ZipFile(D / 'ippi.zip').open('18100266.csv'), low_memory=False); c = next(x for x in d.columns if 'NAPCS' in x)
d = d[d[c] == 'Hot-rolled iron or steel products [31211]']; P['ippi_hot_rolled'] = pd.Series(d.VALUE.values, pd.PeriodIndex(d.REF_DATE, freq='M'))
X = pd.read_csv(D / 'eurofxref-hist-2026-12-23.zip', parse_dates=['Date']).set_index('Date').sort_index()[['USD', 'CAD', 'HKD', 'CNY']].apply(pd.to_numeric, errors='coerce'); X = X.groupby(X.index.to_period('M')).mean()
P = P['2006-01':]; o = pd.DataFrame(index=P.index); o.index.name = 'month'
for k, u in (('ippi_hot_rolled', 'CAD'), ('ippi_hot_rolled', 'USD'), ('copper', 'USD'), ('copper', 'CNY'), ('coffee', 'USD'), ('gold', 'USD'), ('cotton', 'CNY'), ('cotton', 'HKD'), ('lead', 'CNY')):
    o[f'{k}_{u}'] = P[k] * X[u] / X['CAD' if k.startswith('ippi') else 'USD']
o.to_csv(H / 'prices.csv', float_format='%.6g'); print(o.notna().sum()); print(o.iloc[[0, 60, 120, 180, -1]].T)
