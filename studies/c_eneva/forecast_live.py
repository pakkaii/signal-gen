"""Saves a forward forecast of Eneva's thermal net generation for a quarter that has ended but not been reported, with the frozen
last-ratio form, and keeps a dated copy of the ONS files as they stand today (data/snap/), so later rewrites of those files can be
measured. Usage: forecast_live.py 2026Q4
Downloads the quarter's three monthly ONS parquet files afresh (11 s apart), sums Eneva's plants with the windows in plants.py, and
appends a row to live_forecasts.csv. Also compares any earlier snapshot of the same month with today's copy (revisions).
Nothing here changes the scored record."""
import sys, pathlib, datetime as dt, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import net, plants, score
q = pd.Period(sys.argv[1], 'Q'); today = dt.date.today().isoformat()
B = 'https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/GERACAO_USINA-2_'
tot, lms, days = 0.0, [], 0
for m in pd.period_range(q.start_time, q.end_time, freq='M'):
    name = f'{m.year}_{m.month:02d}'; p = net.DATA/'snap'/f'{name}_as_of_{today}.parquet'
    s, h, b = net.fetch(B+name+'.parquet', p, refresh=True); print('ons', name, s, len(b), h.get('Last-Modified', ''))
    if s in (401, 403, 429): sys.exit('refused; not retried')
    if s != 200: sys.exit(f'no file for {name} yet')
    lms.append(h.get('Last-Modified', ''))
    d = pd.read_parquet(p, columns=['din_instante', 'ceg', 'val_geracao']); d = d[d.ceg.isin(plants.CEG)]
    d['val'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['day'] = d.din_instante.dt.normalize(); d['label'] = d.ceg.map(plants.CEG)
    d = d[[score.in_window(l, t) for l, t in zip(d.label, d.day)]]
    tot += d.val.sum()/1000; days += d.day.nunique()
    for old in sorted((net.DATA/'snap').glob(f'{name}_as_of_*.parquet')):          # revisions since an earlier snapshot
        if old == p: continue
        o = pd.read_parquet(old, columns=['din_instante', 'ceg', 'val_geracao']); o = o[o.ceg.isin(plants.CEG)]
        o['val'] = pd.to_numeric(o.val_geracao, errors='coerce'); same = o.din_instante.isin(d.din_instante)
        print(f'   {name}: {old.name} {o[same].val.sum()/1000:.1f} GWh now {d[d.din_instante.isin(o.din_instante)].val.sum()/1000:.1f} GWh on the same hours')
dq = (q.end_time.normalize()-q.start_time).days+1
d0 = score.build(); last = d0.dropna(subset=['ons']).iloc[-1]
ratio = last.actual/last.ons; f = tot*ratio
row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), quarter=str(q), days_with_data=days, days_in_quarter=dq,
           ons_gwh=round(tot, 1), ratio_quarter=last.quarter, ratio=round(ratio, 4), forecast_gwh=round(f, 0),
           forecast_scaled_to_full_quarter=round(f*dq/days, 0) if days else '', file_last_modified=' | '.join(lms),
           simple_last=d0.actual.iloc[-1], simple_avg4=round(d0.actual.iloc[-4:].mean(), 0), actual_gwh='')
o = H/'live_forecasts.csv'; pd.DataFrame([row]).to_csv(o, mode='a', header=not o.exists(), index=False); print(row)
