"""timing.csv: for every scored quarter, the CMS file of the third month and the results date."""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'periods.csv'); F = pd.read_csv(H / 'files.csv').set_index('month'); R = pd.read_csv(H / 'revenue.csv', index_col='period')
m = [str(pd.Period(q, freq='Q').asfreq('M', 'end')) for q in P.quarter]
T = pd.DataFrame(dict(quarter=P.quarter, last_file=m, table_made=[F.table_made[x] for x in m], server_date=[F.server_date[x] for x in m], forecast_date=P.forecast, proof=P.proof, results=P.results, lead_days=P.lead, cms_file=[F.url[x] for x in m], results_link=[R.link[q] for q in P.quarter]))
T.to_csv(H / 'timing.csv', index=False); late = T[T.table_made > T.forecast_date]; print(len(T), 'rows; table made after the forecast date:', late.quarter.tolist()); print(T.groupby(T.quarter.str[4:]).lead_days.agg(['min', 'median', 'max']))
C = T[(T.quarter.str[:4].astype(int).isin([2018, 2019, 2024, 2025, 2026])) & (T.quarter != '2018Q1')]; print(len(C), C.groupby(C.quarter.str[4:]).lead_days.agg(['min', 'median', 'max'])); print(C[C.proof == 'timetable'][['quarter', 'table_made', 'server_date']].to_string())
