"""Builds ggr_quarterly.csv (company, component, quarter, ggr in US$, months_or_days) from the extractions (A files; A and B agree on every
value): extraction/ny_A.csv (weekly, spread evenly over the 7 days ending on the week-ending date; a quarter counts if at least 90% of its
days are covered), nj_A.csv (2025 on) + nj2024_A.csv (2024 brand figures from the prior-year columns of the 2025 releases),
oh_A.csv (online 'Revenue'; left out because Ohio posts after the forecast date, see below), ma_A.csv own-month tables + ma_2023_extra.csv (accrual win, as first
printed; January and February 2023 precede the launch). Monthly components count for a quarter only if all three months exist.
Components: NY_sports, NJ_igaming, NJ_sports, OH_sports, MA_sports. New Jersey brand rows: DKNG = DraftKings + Golden Nugget (igaming);
RSI = BetRivers."""
import pathlib, sys, datetime as dt
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
E = H/'extraction'
sys.stdout.reconfigure(encoding='utf-8')
comp = lambda s: 'DKNG' if 'DRAFT' in str(s).upper() or str(s).upper() == 'DKNG' else 'RSI'
rows = []
# New York weekly
ny = pd.read_csv(E/'ny_A.csv'); ny['company'] = ny.company.map(comp)
for co, g in ny.groupby('company'):
    day = {}
    for r in g.itertuples():
        e = dt.date.fromisoformat(r.week_ending)
        for k in range(7): day[e - dt.timedelta(days=k)] = r.ggr/7
    s = pd.Series(day); s.index = pd.PeriodIndex(pd.to_datetime(s.index), freq='D')
    for q, x in s.groupby(s.index.asfreq('Q')):
        n = (q.end_time - q.start_time).days + 1
        if len(x)/n >= 0.9: rows.append(dict(company=co, component='NY_sports', quarter=str(q), ggr=x.sum(), coverage=round(len(x)/n, 3)))
# monthly components
mon = []
nj = pd.read_csv(E/'nj_A.csv').dropna(subset=['gross_revenue'])
nj['b'] = nj.brand_or_row_as_printed.str.lower().str.extract(r'(draftkings|golden nugget|betrivers)')[0]
nj = nj.dropna(subset=['b']); nj['company'] = nj.b.map(lambda b: 'RSI' if b == 'betrivers' else 'DKNG')
p24 = E/'nj2024_A.csv'
if p24.exists():
    a = pd.read_csv(p24).dropna(subset=['gross_revenue']); a['b'] = a.brand.str.lower()
    nj = pd.concat([nj, a.assign(company=a.company.map(comp))])
for r in nj.itertuples():
    mon.append(dict(company=r.company, component='NJ_igaming' if r.product == 'igaming' else 'NJ_sports', month=r.month, ggr=r.gross_revenue))
oh = pd.read_csv(E/'oh_A.csv').drop_duplicates(['month', 'company']); oh['company'] = oh.company.map(comp)
mon += [dict(company=r.company, component='OH_sports', month=r.month, ggr=r.gross_revenue) for r in oh.itertuples()]
ma = pd.read_csv(E/'ma_A.csv'); ma = ma[ma.note.str.startswith('current-month', na=False)].copy()
ma['aw'] = ma.note.str.extract(r'accrual_win_by_licensee=(-?[\d.]+)')[0].astype(float)
mon += [dict(company='DKNG', component='MA_sports', month=r.month, ggr=r.aw) for r in ma.itertuples()]
x = pd.read_csv(E/'ma_2023_extra.csv')      # five 2023 own-month reports the first download skipped (found by the review; read from -table text)
mon += [dict(company='DKNG', component='MA_sports', month=r.month, ggr=r.accrual_win) for r in x.itertuples()]
# Ohio's reports appear about 30 days after the month (Last-Modified 30-31 days; upload stamp 27 days), after the frozen forecast date of
# quarter end + 25 days, so under the frozen rule ('a component counts only if all its months are published') Ohio is left out.
OH_PUBLISHED_BY_FORECAST_DATE = False
if not OH_PUBLISHED_BY_FORECAST_DATE:
    mon = [m for m in mon if m['component'] != 'OH_sports']
M = pd.DataFrame(mon).groupby(['company', 'component', 'month'], as_index=False).ggr.sum()
M['q'] = pd.PeriodIndex(M.month, freq='M').asfreq('Q')
for (co, c, q), g in M.groupby(['company', 'component', 'q']):
    if g.month.nunique() == 3: rows.append(dict(company=co, component=c, quarter=str(q), ggr=g.ggr.sum(), coverage=1.0))
G = pd.DataFrame(rows).sort_values(['company', 'component', 'quarter'])
G.to_csv(H/'ggr_quarterly.csv', index=False)
print(G.pivot_table(index='quarter', columns=['company', 'component'], values='ggr', aggfunc='sum').div(1e6).round(1).to_string())
