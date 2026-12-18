"""Saves a forward forecast of Adani Power's units sold for a quarter that has ended but not yet been reported, with the frozen
last-ratio form, so it can be scored when the results come out. Usage: forecast_live.py 2026-12-31
Downloads that quarter end's CEA dgr2 file (or the file 1 or 2 days earlier), one request at a time, and appends a row to
live_forecasts.csv. Station set and dates exactly as in score.py (frozen). Nothing here changes the scored record."""
import sys, pathlib, datetime as dt, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import net, stations, score
e = dt.date.fromisoformat(sys.argv[1]); q = pd.Period(e, 'Q')
p = next(iter((net.DATA/'dgr').glob(f'dgr2_{e}_from_*.xls')), None); lm = ''
for back in (0, 1, 2):
    if p: break
    d = e-dt.timedelta(days=back); t = net.DATA/'dgr'/f'dgr2_{e}_from_{d}.xls'
    s, h, b = net.fetch(f'https://npp.gov.in/public-reports/cea/daily/dgr/{d:%d-%m-%Y}/dgr2-{d}.xls', t)
    print('dgr', d, s, len(b))
    if s == 200 and len(b) > 50000: p, lm = t, h.get('Last-Modified', ''); break
    t.unlink(missing_ok=True)
    if s in (401, 403, 429): sys.exit('refused; not retried')
if not p: sys.exit('no file yet')
cum = pd.read_csv(H/'stations_april_to_date.csv')
cum['station'] = cum.station.where(~cum.station.str.startswith('Mundra'), 'Mundra')
prev = cum[cum.quarter_end == str((q-1).end_time.date())].groupby('station').april_to_date_mu.sum()
now, _ = stations.read(p); now = pd.Series({k: v for k, (v, _) in now.items()}); now = now.groupby(now.index.str.replace(r'^Mundra.*', 'Mundra', regex=True)).sum()
sig = sum((now[st] if q.quarter == 2 else now[st]-prev[st]) for st, start in score.START.items() if start is None or q >= start)/1000
d = score.build(); last = d.dropna(subset=['signal']).iloc[-1]
f = sig*last.actual/last.signal
row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), quarter=str(q), file=p.name, file_last_modified=lm, signal_bu=round(sig, 3),
           ratio_quarter=last.quarter, ratio=round(last.actual/last.signal, 4), forecast_bu=round(f, 2),
           simple_last=d.actual.iloc[-1], simple_avg4=round(d.actual.iloc[-4:].mean(), 2), actual_bu='')
out = H/'live_forecasts.csv'
pd.DataFrame([row]).to_csv(out, mode='a', header=not out.exists(), index=False)
print(row)
