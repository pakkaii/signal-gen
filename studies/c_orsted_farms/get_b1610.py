"""Downloads Elexon B1610 (actual metered generation per unit, half-hourly) for Orsted's British offshore wind units, one month per request
from January 2019 to the latest complete days, keyless, 7 s apart. The stream selects by time, so each request runs a day either side and
the rows are later kept by settlement date. Contains BMRS data (c) Elexon Limited copyright and database right."""
import sys, pathlib, datetime as dt, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import net
from units import UNIT_FARM
for m in pd.period_range('2019-01', '2026-12', freq='M'):
    a = m.start_time.date()-dt.timedelta(days=1); b = min(m.end_time.date()+dt.timedelta(days=1), dt.date(2026, 12, 19))
    q = f'settlementDateFrom={a}&settlementDateTo={b}&' + '&'.join(f'bmUnit={u}' for u in UNIT_FARM)
    p = net.DATA/'b1610'/f'{m}.json'; p.parent.mkdir(exist_ok=True)
    s, h, body = net.fetch('https://data.elexon.co.uk/bmrs/api/v1/datasets/B1610/stream?'+q, p, refresh=(str(m) >= '2026-11'))
    print(m, s, len(body), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
print('done')
