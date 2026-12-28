"""Downloads from Elexon's open data interface (keyless; Contains BMRS data (c) Elexon Limited copyright and database right), 10 s apart:
  b1610   metered output of RWE's 14 British gas units, half-hourly, month by month from January 2019
  fuelhh  output of all British gas plants together (fuel type CCGT), half-hourly, month by month from January 2016 (for the rivals)
  pn      planned output of the same units, month by month, January 2016 to September 2019 (the last eight months overlap the meter)
Can be stopped and started again; stops for good at the first refusal. Usage: get_elexon.py b1610 fuelhh pn"""
import sys, pathlib, datetime as dt
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import net
from units import UNITS
B = 'https://data.elexon.co.uk/bmrs/api/v1/datasets/'
U = '&'.join(f'bmUnit={u}' for u in UNITS)
TODAY = dt.date(2026, 12, 28)
def months(a, b):
    y, m = a
    while (y, m) <= b:
        n = (y + (m == 12), m % 12 + 1); yield dt.date(y, m, 1), dt.date(n[0], n[1], 1); y, m = n
SPAN = {'b1610': ((2019, 1), (2026, 12)), 'fuelhh': ((2016, 1), (2026, 12)), 'pn': ((2016, 1), (2019, 9))}
for k in sys.argv[1:]:
    for a, n in months(*SPAN[k]):
        x, y = a - dt.timedelta(days=1), min(n + dt.timedelta(days=1), TODAY)
        url = {'b1610': f'{B}B1610/stream?settlementDateFrom={x}&settlementDateTo={y}&{U}',
               'fuelhh': f'{B}FUELHH/stream?settlementDateFrom={x}&settlementDateTo={y}&fuelType=CCGT',
               'pn': f'{B}PN/stream?from={a}T00:00Z&to={n}T00:00Z&{U}'}[k]
        p = net.DATA / k / f'{a:%Y-%m}.json'
        s, h, b = net.fetch(url, p); print(k, a, s, len(b), flush=True)
        if s != 200: sys.exit(f'stopped at {s}')
print('done')
