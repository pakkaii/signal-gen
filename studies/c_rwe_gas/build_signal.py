"""Adds up Elexon's files by month: monthly_units.csv (metered, metered with negatives, planned GWh and half-hours per unit),
national.csv (British gas plants together, GWh per month) and weekly_check.csv (planned against metered, 2019).
Contains BMRS data (c) Elexon Limited copyright and database right. No reported figure is read here."""
import json, pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); D = H / 'data'
from units import CORE, UNITS

def meter():
    out = []
    for p in sorted((D / 'b1610').glob('*.json')):
        d = pd.DataFrame(json.loads(p.read_text(encoding='utf-8')))
        if d.empty: continue
        d = d[d.settlementDate.str[:7] == p.stem].drop_duplicates(['bmUnit', 'settlementDate', 'settlementPeriod'])
        d['pos'] = d.quantity.clip(lower=0)
        out.append(d.groupby(['bmUnit', 'settlementDate']).agg(mwh=('pos', 'sum'), net=('quantity', 'sum'), n=('pos', 'size')).reset_index())
    return pd.concat(out).rename(columns={'bmUnit': 'unit', 'settlementDate': 'date'})

def plan():
    out = []
    for p in sorted((D / 'pn').glob('*.json')):
        d = pd.DataFrame(json.loads(p.read_text(encoding='utf-8')))
        if d.empty: continue
        a, b = pd.to_datetime(d.timeFrom, utc=True), pd.to_datetime(d.timeTo, utc=True)
        d['h'] = (b - a).dt.total_seconds() / 3600
        lo, hi = d.levelFrom.clip(lower=0), d.levelTo.clip(lower=0)
        d['mwh'] = (lo + hi) / 2 * d.h
        d['date'] = a.dt.tz_convert('Europe/London').dt.strftime('%Y-%m-%d'); d['a'] = a
        out.append(d[['bmUnit', 'a', 'timeTo', 'date', 'mwh', 'h']])
    d = pd.concat(out).drop_duplicates(['bmUnit', 'a', 'timeTo'])
    return d.groupby(['bmUnit', 'date']).agg(plan=('mwh', 'sum'), plan_h=('h', 'sum')).reset_index().rename(columns={'bmUnit': 'unit'})

def national():
    out = []
    for p in sorted((D / 'fuelhh').glob('*.json')):
        d = pd.DataFrame(json.loads(p.read_text(encoding='utf-8')))
        if d.empty: continue
        d = d[d.settlementDate.str[:7] == p.stem].sort_values('publishTime').drop_duplicates(['settlementDate', 'settlementPeriod'], keep='last')
        out.append(dict(month=p.stem, gwh=d.generation.sum() / 2000, halfhours=len(d)))
    return pd.DataFrame(out)

if __name__ == '__main__':
    m, p = meter(), plan(); d = m.merge(p, on=['unit', 'date'], how='outer'); d['month'] = d.date.str[:7]
    M = d.groupby(['month', 'unit'])[['mwh', 'net', 'plan']].sum(min_count=1).div(1000).join(d.groupby(['month', 'unit'])[['n', 'plan_h']].sum())
    M.columns = ['metered_gwh', 'metered_net_gwh', 'planned_gwh', 'halfhours', 'planned_hours']
    M.reset_index().to_csv(H / 'monthly_units.csv', index=False, float_format='%.6g')
    national().to_csv(H / 'national.csv', index=False, float_format='%.8g')
    c = d[d.unit.isin(CORE)].dropna(subset=['mwh', 'plan']); c = c[(c.date >= '2019-02-01') & (c.date <= '2019-09-30')]
    w = c.groupby('date')[['mwh', 'plan']].sum(); w.index = pd.to_datetime(w.index)
    k = w.resample('W-SUN'); W = k.sum()[k.size() == 7] / 1000
    W.to_csv(H / 'weekly_check.csv', float_format='%.6g')
    r = w.groupby(w.index.to_period('M')).sum(); r = r.mwh / r.plan
    print('weeks', len(W), 'correlation', round(W.corr().iloc[0, 1], 4), 'monthly ratios', r.round(3).tolist(), 'sd', round(r.std(), 4))
    print('months', M.reset_index().month.nunique(), 'units', M.reset_index().unit.nunique())
