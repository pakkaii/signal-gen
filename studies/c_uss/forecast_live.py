"""Live forecast of USS's quarterly auction sales (frozen_choices.json, unchanged): last quarter's fees x this quarter's cars.

  python forecast_live.py 2026Q4 --fetch   reads USS's monthly page (one request), then saves one row to live_forecasts.csv
  python forecast_live.py 2026Q4 --page X  the same from a page already saved
  python forecast_live.py --check          reproduces every quarter already scored

Before the next quarter: add the newly reported quarter to extraction/uss_reported.csv and its months to extraction/uss_monthly.csv."""
import argparse, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, pandas as pd
from live_common import Q, load, simple, guard, save, check
from parse_monthly import rows, num, MON
R = load(H / 'extraction/uss_reported.csv'); M = pd.read_csv(H / 'extraction/uss_monthly.csv').set_index('month')
CNT = {m: (float(a), float(b)) for m, a, b in zip(M.index, M.consigned, M.sold)}
months = lambda q: [str(q.asfreq('M', 'start') + i) for i in range(3)]
total = lambda q, i, C: sum(C.get(m, (np.nan, np.nan))[i] for m in months(q))


def one(q, C=CNT):
    r = R.loc[q - 1]; a, b, c = r.consign_fee_m, r.completion_fee_m, r.buyer_fee_m
    x = [total(q, i, C) / total(q - 1, i, C) for i in (0, 1)]
    return dict(consigned=total(q, 0, C), sold=total(q, 1, C), form=a * x[0] + (b + c) * x[1] + r.segment_sales_m - a - b - c, **simple(R.segment_sales_m.to_dict(), q))


def read_page(path, q):
    """Months of the page's current business year. The page must show last quarter exactly as we have it, or we stop."""
    P = {}
    for c in rows(pathlib.Path(path)):
        if c[0][:3] in MON:
            m = MON[c[0][:3]]; y = q.year + (m < 4) if q.quarter > 1 else q.year - (m >= 4)
            v = (num(c[3]), num(c[6]))
            if None not in v and min(v) > 0: P[f'{y}-{m:02d}'] = v
    if q.quarter != 2:
        for m in months(q - 1):
            if P.get(m) != tuple(int(z) for z in CNT[m]): sys.exit(f'page shows {P.get(m)} for {m}, we have {CNT[m]}: layout or figures changed, nothing saved')
    miss = [m for m in months(q) if m not in P]
    if miss: sys.exit(f'USS has not posted {", ".join(miss)} yet; nothing saved, run again later')
    return P


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter', nargs='?'); a.add_argument('--fetch', action='store_true'); a.add_argument('--page'); a.add_argument('--check', action='store_true'); o = a.parse_args()
    if o.check: check(one, H, ['form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y'])
    q = Q(o.quarter); guard(q, R, H); posted = ''
    if (q - 1) not in R.index: sys.exit(f'{q - 1} results are missing; add them first')
    if o.fetch:
        from net import fetch, DATA
        o.page = DATA / f'live_{q}_{pd.Timestamp.now():%Y%m%d_%H%M}.html'
        s, h, b = fetch('https://www.ussnet.co.jp/en/ir/library/monthly/index.html', o.page)
        if s != 200: sys.exit(f'refused or failed by the server ({s}); do not retry')
        posted = next((v for k, v in h.items() if k.lower() == 'last-modified'), '')
    if not o.page: sys.exit('give --fetch or --page')
    P = read_page(o.page, q); d = one(q, {**CNT, **{m: tuple(map(float, v)) for m, v in P.items()}})
    save(dict(quarter=str(q), **{f'cars_entered_m{i + 1}': P[m][0] for i, m in enumerate(months(q))}, **{f'cars_sold_m{i + 1}': P[m][1] for i, m in enumerate(months(q))},
              consigned=d['consigned'], sold=d['sold'], form=d['form'], benchmark=d['S_growth'], benchmark_is='S_growth', S_last=d['S_last'], S_yearago=d['S_yearago'], S_avg2y=d['S_avg2y'], page_last_modified=posted), H)
