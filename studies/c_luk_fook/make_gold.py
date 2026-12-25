"""Monthly gold price: World Bank Pink Sheet (US$ per troy ounce, average of the month; file of 2 Dec 2026) and the same in HK$ and yuan (ECB rates, monthly averages). -> data/gold.csv"""
import pathlib, openpyxl, pandas as pd
D = pathlib.Path(__file__).resolve().parent / 'data'
R = list(openpyxl.load_workbook(D / 'CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True))
i = R[4].index('Gold'); g = pd.Series({pd.Period(r[0].replace('M', '-'), 'M'): float(r[i]) for r in R[6:] if r[0]}, name='usd')
X = pd.read_csv(D / 'eurofxref-hist.zip', parse_dates=['Date']).set_index('Date').sort_index()[['USD', 'HKD', 'CNY']].apply(pd.to_numeric, errors='coerce'); X = X.groupby(X.index.to_period('M')).mean()
o = pd.DataFrame({'usd': g}).join(X); o['hkd'] = o.usd * (o.HKD / o.USD).fillna(7.8); o['cny'] = o.usd * (o.CNY / o.USD).bfill()
o = o['1995-01':][['usd', 'hkd', 'cny']]; o.index.name = 'month'; o.to_csv(D / 'gold.csv', float_format='%.2f'); print(o.iloc[[0, 60, 120, -2, -1]])
