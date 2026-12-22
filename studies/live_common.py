"""Shared by the live forecasts of USS, Genmab, Embraer's business jets, Atlas Honda and Labrador (set up 22 and 23 December 2026).
Each forecast_live.py works out the frozen form on its own, and `--check` compares it with every quarter already scored in periods.csv."""
import csv, sys
import numpy as np, pandas as pd


def Q(s): return pd.Period(s, 'Q')


def load(path):
    R = pd.read_csv(path); R.index = pd.PeriodIndex(R.quarter, freq='Q'); return R


def simple(v, q):
    n = np.nan; g = lambda k: v.get(k, n)
    return dict(S_last=g(q - 1), S_yearago=g(q - 4), S_growth=g(q - 4) * g(q - 1) / g(q - 5), S_avg2y=(g(q - 4) + g(q - 8)) / 2)


def guard(q, R, here):
    """Stops unless the quarter has ended, its result is unknown here and no forecast is saved yet."""
    if pd.Timestamp.now() <= q.end_time: sys.exit(f'{q} has not ended yet; nothing saved')
    if q in R.index: sys.exit(f'{q} is already in the reported figures: too late, nothing saved')
    p = here / 'live_forecasts.csv'
    if p.exists() and str(q) in set(pd.read_csv(p).quarter.astype(str)): sys.exit(f'{q} already saved; not overwritten')


def save(row, here):
    row = {'run_utc': pd.Timestamp.now(tz='UTC').isoformat(timespec='seconds'), **{k: ('' if isinstance(v, float) and np.isnan(v) else round(v, 1) if isinstance(v, float) else v) for k, v in row.items()}}
    p = here / 'live_forecasts.csv'; new = not p.exists()
    if not new and list(pd.read_csv(p, nrows=0).columns) != list(row): sys.exit('live_forecasts.csv has other columns; nothing saved')
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    for k, v in row.items(): print(f'{k:22} {v}')
    print('SAVED to', p.name)


def check(one, here, cols):
    """Reproduces every scored quarter: one(q) returns a dict with the columns in cols."""
    P = pd.read_csv(here / 'periods.csv'); bad = n = 0
    for _, r in P.iterrows():
        d = one(Q(r.quarter))
        for c in cols:
            a, b = d[c], r[c]
            if pd.isna(a) and pd.isna(b): continue
            n += 1
            if pd.isna(a) or pd.isna(b) or abs(a - b) > 2e-4 * abs(b): bad += 1; print('DIFFERS', r.quarter, c, a, b)
    print(f'{len(P)} quarters, {n} values compared, {bad} differ'); sys.exit(1 if bad else 0)
