"""Forward test on Embraer's quarterly Commercial Aviation revenue (frozen_choices.json, unchanged):
CommRev_q = WD_q x CommRev_{q-4} / WD_{q-4}, with WD = E1 jets (E170/E175) x 1 + E2 jets (E190-E2/E195-E2) x 1.4.

embraer.com's terms forbid scripted copying, so the quarter's delivery counts are typed in by hand from Embraer's delivery release:

  python forecast_live.py 2026Q4 --e1 14 --e2 18 --posted 2027-01-14 --source "Embraer delivery release, 14 Jan 2027"
        saves the forecast to live_forecasts.csv (only after the quarter has ended and before its results are in reported.csv;
        never overwrites a saved row)
  python forecast_live.py 2026Q3 --dry
        uses the counts already in reported.csv and prints the forecast next to the actual figure (nothing saved)

Earlier quarters' revenue and counts come from reported.csv: add each new earnings release's row there when it is published."""
import argparse, csv, sys, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
W = {'e170': 1, 'e175': 1, 'e190': 1.4, 'e195': 1.4, 'e190_e2': 1.4, 'e195_e2': 1.4}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser()
    a.add_argument('quarter'); a.add_argument('--e1', type=int); a.add_argument('--e2', type=int)
    a.add_argument('--posted', help='date Embraer posted the delivery release (YYYY-MM-DD)'); a.add_argument('--source', default='')
    a.add_argument('--dry', action='store_true'); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q')
    R = pd.read_csv(H/'reported.csv'); R['q'] = R.quarter.map(lambda s: pd.Period(s, 'Q')); R = R.set_index('q')
    R['wd'] = sum(R[c] * w for c, w in W.items())
    now = pd.Timestamp.now(tz='UTC')
    if o.dry:
        if q not in R.index: sys.exit(f'{q} is not in reported.csv; nothing to check against')
        e1 = int(R.loc[q, ['e170', 'e175']].sum()); e2 = int(R.loc[q, ['e190', 'e195', 'e190_e2', 'e195_e2']].sum())
        wd = R.loc[q, 'wd']; cut = pd.Timestamp(R.loc[q, 'results_date'])
        known = R[pd.to_datetime(R.results_date) < cut]
    else:
        if None in (o.e1, o.e2, o.posted): sys.exit('give --e1, --e2 and --posted (the counts from the delivery release)')
        if q in R.index: sys.exit(f'Embraer has already published {q} results: too late, nothing saved')
        if pd.Timestamp(o.posted) <= q.end_time: sys.exit(f'--posted {o.posted} is not after the end of {q}')
        if now.tz_localize(None) <= q.end_time: sys.exit(f'{q} has not ended yet')
        e1, e2 = o.e1, o.e2; wd = e1 + 1.4 * e2
        known = R
    A = known.comm_revenue.to_dict(); WDk = known.wd.to_dict()
    if q - 4 not in A or not WDk.get(q - 4): sys.exit(f'{q - 4} revenue or deliveries missing; no forecast')
    rv = lambda k: A.get(k)
    row = dict(run_utc=now.isoformat(timespec='seconds'), quarter=str(q), posted=o.posted or '', e1=e1, e2=e2, weighted=round(wd, 1),
               yearago_quarter=str(q - 4), yearago_revenue=A[q - 4], yearago_weighted=round(WDk[q - 4], 1),
               form=round(wd * A[q - 4] / WDk[q - 4], 1),
               S_last=rv(q - 1) or '', S_yearago=A[q - 4],
               S_growth=round(A[q - 4] * A[q - 1] / A[q - 5], 1) if all(k in A for k in (q - 1, q - 5)) else '',
               S_avg2y=round((A[q - 4] + A[q - 8]) / 2, 1) if q - 8 in A else '',
               source=o.source)
    for k, v in row.items(): print(f'{k:16} {v}')
    if o.dry:
        act = R.loc[q, 'comm_revenue']
        print(f'actual {act}: form miss {(row["form"]/act - 1)*100:+.2f}%, S_yearago miss {(row["S_yearago"]/act - 1)*100:+.2f}%')
        print('dry run: nothing saved'); return
    p = H/'live_forecasts.csv'
    if p.exists() and str(q) in set(pd.read_csv(p).quarter.astype(str)): sys.exit(f'{q} already saved; not overwritten')
    new = not p.exists()
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('appended to', p.name)


if __name__ == '__main__':
    main()
