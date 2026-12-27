"""Shared by the live forecasts of Enanta, Bermaz Auto, Contact Energy, Western Energy, Tegma, CJ CGV and three Polish flat builders (set up 27 December 2026).
Each forecast_live.py works out the frozen form from new data; --check first rebuilds the scored test."""
import csv, datetime as dt, pathlib, sys


def saved(here, period):
    p = here / 'live_forecasts.csv'
    return p.exists() and any(r['period'] == period for r in csv.DictReader(open(p, encoding='utf-8')))


def guard(here, period, end, last_day, reported):
    """Stops unless the period is over, unreported, unsaved, and today is safely before the usual results date."""
    today = dt.date.today()
    if saved(here, period): sys.exit(f'{period} is already saved; nothing changed')
    if today <= dt.date.fromisoformat(end): sys.exit(f'{period} has not ended yet; nothing saved')
    if reported: sys.exit(f'{period} is already in the reported figures: too late, nothing saved')
    if today > dt.date.fromisoformat(last_day): sys.exit(f'after {last_day} the results may be out: too late, nothing saved')


def save(here, row, base, lo=.4, hi=2.0):
    """Appends one row; refuses a forecast far from `base`, which means a file was misread."""
    if not lo < row['MAIN'] / base < hi: sys.exit(f"MAIN {row['MAIN']:.1f} is far from {base:.1f}: a file was probably misread. Nothing saved")
    row = {'saved_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), **{k: round(v, 3) if isinstance(v, float) else v for k, v in row.items()}}
    p = here / 'live_forecasts.csv'; new = not p.exists()
    if not new and next(csv.reader(open(p, encoding='utf-8'))) != list(row): sys.exit('live_forecasts.csv has other columns; nothing saved')
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(row)); new and w.writeheader(); w.writerow(row)
    for k, v in row.items(): print(f'{k:24} {v}')
    print('SAVED to', p.name)


def compare(got, want, tol=.006):
    """got and want: name -> number. Ends the run with 0 or 1."""
    bad = 0
    for k, w in want.items():
        d = abs(got[k] - w) > tol; bad += d; print(f'{k:34} {got[k]:9.2f}  test {w:9.2f}', 'DIFFERS' if d else '')
    print(f'{len(want)} values, {bad} differ'); sys.exit(1 if bad else 0)


def fetch(net, url, dest, refresh=True):
    """One request through the study's polite fetcher. A refusal ends the run."""
    dest.parent.mkdir(parents=True, exist_ok=True); s, h, b = net.fetch(url, dest, refresh=refresh)
    if s in (401, 403, 418, 429): sys.exit(f'refused by the server ({s}): stop, do not retry. Nothing saved')
    return s, b
