"""Reads the B1610 monthly downloads (data/b1610/*.json) and writes farms_daily.csv: MWh per farm per settlement date, and
unit_halfhours.csv: half-hours with data per unit per quarter (for the 75% completeness rule). Rows are kept by settlement date, so the
extra day either side of each request is dropped; duplicates (the same unit, date and period in two files) are counted once, keeping the
latest settlement run. Contains BMRS data (c) Elexon Limited copyright and database right."""
import json, glob, pathlib, pandas as pd
import sys, pathlib as _p; sys.path.insert(0, str(_p.Path(__file__).resolve().parent))
from units import UNIT_FARM
H = pathlib.Path(__file__).resolve().parent
RUN = {'II': 0, 'SF': 1, 'R1': 2, 'R2': 3, 'R3': 4, 'RF': 5, 'DF': 6}
rows = []
for p in sorted(glob.glob(str(H/'data/b1610/*.json'))):
    m = pathlib.Path(p).stem
    for r in json.load(open(p, encoding='utf-8')):
        if r['settlementDate'][:7] == m and r['bmUnit'] in UNIT_FARM:
            rows.append((r['bmUnit'], r['settlementDate'], r['settlementPeriod'], RUN.get(r.get('settlementRunType'), -1), r['settlementRunType'], r['quantity']))
d = pd.DataFrame(rows, columns=['unit', 'date', 'period', 'run_rank', 'run', 'mwh'])
d = d.sort_values('run_rank').drop_duplicates(['unit', 'date', 'period'], keep='last')
d['farm'] = d.unit.map(UNIT_FARM); d['date'] = pd.to_datetime(d.date)
d.groupby(['date', 'farm']).mwh.sum().unstack().fillna(0).round(3).to_csv(H/'farms_daily.csv')
d['quarter'] = d.date.dt.to_period('Q').astype(str)
c = d.groupby(['quarter', 'unit']).agg(halfhours=('mwh', 'size'), mwh=('mwh', 'sum'), first=('date', 'min'), last=('date', 'max')).reset_index()
c.to_csv(H/'unit_halfhours.csv', index=False)
print(d.run.value_counts().to_dict())
print(d.groupby([d.date.dt.to_period('Q'), 'farm']).mwh.sum().div(1000).unstack().round(0).tail(10).to_string())
