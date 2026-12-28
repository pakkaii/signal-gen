"""After the first score: is Elexon's meter itself odd from October 2025 on? Planned against metered output of the 14 units, one week per quarter.
Seven requests to Elexon. No reported figure is used."""
import json, sys, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import net
from units import UNITS
U = '&'.join(f'bmUnit={u}' for u in UNITS)
for a in ('2025-05-12', '2025-08-11', '2025-11-10', '2026-02-09', '2026-05-11', '2026-08-10', '2026-09-14'):
    b = (pd.Timestamp(a) + pd.Timedelta(days=7)).date(); p = net.DATA / 'pn_recent' / f'{a}.json'
    s, h, x = net.fetch(f'https://data.elexon.co.uk/bmrs/api/v1/datasets/PN/stream?from={a}T00:00Z&to={b}T00:00Z&{U}', p)
    if s != 200: sys.exit(f'stopped at {s}')
    d = pd.DataFrame(json.loads(x)); t0, t1 = pd.to_datetime(d.timeFrom, utc=True), pd.to_datetime(d.timeTo, utc=True)
    ok = (t0 >= pd.Timestamp(a, tz='UTC')) & (t0 < pd.Timestamp(b, tz='UTC')); d['e'] = (d.levelFrom.clip(lower=0) + d.levelTo.clip(lower=0)) / 2 * (t1 - t0).dt.total_seconds() / 3600
    d = d[ok].drop_duplicates(['bmUnit', 'timeFrom', 'timeTo']); plan = d.groupby('bmUnit').e.sum() / 1000
    fs = {a[:7], str(b)[:7]}; m = pd.concat(pd.DataFrame(json.loads((net.DATA / 'b1610' / f'{f}.json').read_text(encoding='utf-8'))) for f in fs)
    m = m.drop_duplicates(['bmUnit', 'settlementDate', 'settlementPeriod']); m = m[(m.settlementDate >= a) & (m.settlementDate < str(b))]; met = m.assign(q=m.quantity.clip(lower=0)).groupby('bmUnit').q.sum() / 1000
    print(a, 'planned', round(plan.sum(), 1), 'metered', round(met.sum(), 1), 'ratio', round(met.sum() / plan.sum(), 3), 'hours of plan', round((t1 - t0)[ok].dt.total_seconds().sum() / 3600 / d.bmUnit.nunique()), {u: round(met[u] / plan[u], 2) for u in plan.index if plan[u] > 5}, flush=True)
