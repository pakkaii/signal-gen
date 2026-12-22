"""Live forecast of Atlas Honda's quarterly net sales in PKR m (frozen_choices.json, unchanged): motorcycles sold x last quarter's sales per motorcycle.

  python forecast_live.py 2026Q4             uses PAMA's PDF for the quarter's last month if the Millat or Indus run already saved it,
                                             else fetches PAMA's monthly page and the PDF; then saves one row to live_forecasts.csv
  python forecast_live.py 2026Q4 --month3 N --posted "Last-Modified text"    the last month's motorcycles read by hand
  python forecast_live.py --check            reproduces every quarter already scored

PAMA's labels sit a row away from their numbers, so the Honda motorcycle sales row is found by matching the business year's earlier months.
Before the next quarter: add the reported quarter to extraction/atlas_reported.csv and its months to extraction/units_monthly.csv."""
import argparse, calendar, datetime as dt, pathlib, re, shutil, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, pandas as pd
from live_common import Q, load, simple, guard, save, check
R = load(H / 'extraction/atlas_reported.csv'); V = R.net_sales_m.astype(float).to_dict()
u = pd.read_csv(H / 'extraction/units_monthly.csv'); UNITS = dict(zip(u.month, u.units.astype(int)))
months = lambda q: [str(q.asfreq('M', 'start') + i) for i in range(3)]
bikes = lambda q, U: sum(U.get(m, np.nan) for m in months(q))


def one(q, U=UNITS):
    v = {k: x for k, x in V.items() if k < q}
    return dict(bikes=bikes(q, U), bikes_prev=bikes(q - 1, U), form=v[q - 1] * bikes(q, U) / bikes(q - 1, U), **simple(v, q))


def read_pdf(path, m):
    """Units of month m: the number after the business year's earlier months, with the printed total after it."""
    exe = shutil.which('pdftotext') or 'C:/Program Files/Git/mingw64/bin/pdftotext.exe'
    t = subprocess.run([exe, '-layout', str(path), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    m = pd.Period(m, 'M'); known = [UNITS[str(k)] for k in pd.period_range(f'{m.year if m.month > 6 else m.year - 1}-07', m - 1, freq='M')]
    for line in t.splitlines():
        n = [int(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', line)]
        for i in range(len(n) - len(known)):
            if n[i:i + len(known)] == known: j = i + len(known); return n[j], 'total confirmed' if n[j + 1:j + 2] == [sum(known) + n[j]] else 'total NOT confirmed'
    return None, 'row not matched'


def get_pdf(m):
    m = pd.Period(m, 'M'); name = calendar.month_name[m.month]
    for c in ('c_millat', 'c_indus', 'c_atlas_honda'):
        f = sorted((H.parent / c / 'data/pama').glob(f'*{name}*{m.year}*.pdf'))
        if f:
            L = H.parent / c / 'requests_log.csv'; L = pd.read_csv(L, dtype=str) if L.exists() else None
            hit = L[L.url.str.endswith(f[-1].name, na=False) & (L.status == '200')] if L is not None else []
            return f[-1], (str(hit.last_modified.iloc[-1]) if len(hit) else ''), f'{f[-1].name}, saved in {c}'
    from net import fetch, DATA
    s, h, b = fetch('https://pama.org.pk/monthly-production-sales-of-vehicles/', DATA / f'pama/monthly_page_{dt.date.today()}.html', refresh=True)
    if s != 200: sys.exit(f'refused or failed by the server ({s}); do not retry')
    links = sorted(l for l in set(re.findall(r'href="([^"]+\.pdf)"', b.decode('utf-8', 'replace'))) if name.lower() in l.lower() and str(m.year) in l)
    if not links: sys.exit(f'PAMA has not posted {m} yet; nothing saved, run again later')
    p = DATA / 'pama' / links[-1].rsplit('/', 1)[-1]; s, h, b = fetch(links[-1], p, refresh=True)
    if s != 200: sys.exit(f'refused or failed by the server ({s}); do not retry')
    return p, next((v for k, v in h.items() if k.lower() == 'last-modified'), ''), links[-1]


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter', nargs='?'); a.add_argument('--month3', type=int); a.add_argument('--posted', default=''); a.add_argument('--check', action='store_true'); o = a.parse_args()
    if o.check: check(one, H, ['form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y'])
    q = Q(o.quarter); guard(q, R, H); m1, m2, m3 = months(q)
    if (q - 1) not in R.index: sys.exit(f'{q - 1} results are missing; add them first')
    if m1 not in UNITS or m2 not in UNITS: sys.exit(f'{m1} or {m2} is missing from units_monthly.csv; add it first')
    if o.month3: n, note, posted, src = o.month3, 'read by hand', o.posted, 'by hand'
    else:
        p, posted, src = get_pdf(m3); n, note = read_pdf(p, m3)
        if n is None: sys.exit(f'{p.name}: Honda motorcycle sales row not matched; read {m3} by hand and use --month3 N --posted "{posted}"')
    if not .5 < n / UNITS[m2] < 1.7: sys.exit(f'{m3} = {n} is far from {m2} ({UNITS[m2]}): check it is the Honda motorcycle SALES row')
    d = one(q, {**UNITS, m3: n})
    save(dict(quarter=str(q), month1=UNITS[m1], month2=UNITS[m2], month3=n, read_note=note, bikes=d['bikes'], bikes_prev=d['bikes_prev'], form=d['form'], benchmark=d['S_growth'], benchmark_is='S_growth',
              S_last=d['S_last'], S_yearago=d['S_yearago'], S_avg2y=d['S_avg2y'], pama_last_modified=posted, source=src), H)
