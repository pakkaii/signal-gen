"""Saves forward forecasts of Orsted's UK offshore generation for a quarter that has ended but not been reported (default 2026Q4), so they
can be scored when Orsted reports (the annual report, about early February 2027). Usage: forecast_live.py 2026Q4
Re-downloads the quarter's three months of Elexon B1610 for the units in units.py (7 s apart; a dated copy of each is kept in
data/b1610_snap/), rebuilds farms_daily.csv with farms.py, and appends to live_forecasts.csv:
  - accounting: the count weighted by the share Orsted counts (stakes.csv reporting_share; the corrected side form),
  - ratio: the ownership-weighted count x last reported quarter's ratio of reported to count (side form),
  - ownership: the ownership-weighted count (the form fixed in advance),
with the simple forecasts the study scored. Nothing here changes the scored record. Contains BMRS data (c) Elexon Limited."""
import sys, json, shutil, subprocess, pathlib, datetime as dt, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import net
from units import UNIT_FARM
q = pd.Period(sys.argv[1] if len(sys.argv) > 1 else '2026Q4', 'Q'); today = dt.date.today()
for m in pd.period_range(q.start_time, q.end_time, freq='M'):
    a = m.start_time.date()-dt.timedelta(days=1); b = min(m.end_time.date()+dt.timedelta(days=1), today)
    url = 'https://data.elexon.co.uk/bmrs/api/v1/datasets/B1610/stream?' + f'settlementDateFrom={a}&settlementDateTo={b}&' + '&'.join(f'bmUnit={u}' for u in UNIT_FARM)
    p = net.DATA/'b1610'/f'{m}.json'
    s, h, body = net.fetch(url, p, refresh=True); print(m, s, len(body))
    if s in (401, 403, 429): sys.exit('refused; not retried')
    if s != 200: sys.exit(f'no data for {m}')
    snap = net.DATA/'b1610_snap'/f'{m}_as_of_{today}.json'; snap.parent.mkdir(exist_ok=True); shutil.copy(p, snap)
subprocess.run([sys.executable, '-I', '-X', 'utf8', str(H/'farms.py')], check=True, stdout=subprocess.DEVNULL)
import score
C = score.counts(); d = score.build()
last = d.dropna(subset=['actual']).iloc[-1]; lq = pd.Period(last.quarter, 'Q')
days = pd.read_csv(H/'farms_daily.csv', parse_dates=['date']); n = days[days.date.dt.to_period('Q') == q].date.nunique()
dq = (q.end_time.normalize()-q.start_time).days+1
c = pd.read_csv(H/'unit_halfhours.csv'); c = c[c.quarter == str(q)]
row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), quarter=str(q), days_with_data=n, days_in_quarter=dq,
           min_unit_completeness=round((c.halfhours/(dq*48)).min(), 3) if len(c) else 0,
           accounting=round(C['count_reporting'].get(q, float('nan')), 0),
           ratio=round(C['count'].get(q, float('nan'))*last.actual/C['count'][lq], 0), ratio_from=str(lq),
           ownership=round(C['count'].get(q, float('nan')), 0),
           simple_last=last.actual, simple_avg2y=round((d.set_index('quarter').actual.get(str(q-4))+d.set_index('quarter').actual.get(str(q-8)))/2, 0),
           actual_gwh='')
o = H/'live_forecasts.csv'; pd.DataFrame([row]).to_csv(o, mode='a', header=not o.exists(), index=False); print(row)
