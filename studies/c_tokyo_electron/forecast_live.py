"""Forward test on Tokyo Electron's quarterly net sales (frozen_choices.json, unchanged):

    Sales_q = X_q(m1+m2) x Sales_{q-4} / X_{q-4}(m1+m2)

X = Japan's exports of all HS 8486 statistical codes (all destinations, thousand yen) from e-Stat, first two months of the quarter.

  .venv/Scripts/python -I -X utf8 studies/c_tokyo_electron/get_data.py --latest-only     (refreshes the 2026 file; 4 requests)
  .venv/Scripts/python -I -X utf8 studies/c_tokyo_electron/forecast_live.py 2026Q4
        saves the forecast to live_forecasts.csv. Refuses if the quarter's second month (November for 2026Q4) is not yet in
        data/hs8486_monthly.csv, if TEL's results for the quarter are already in reported.csv, or if a row is already saved.
  .venv/Scripts/python -I -X utf8 studies/c_tokyo_electron/forecast_live.py 2026Q3 --dry
        rebuilds a past quarter's forecast with only the TEL figures out before its forecast date, prints it next to the actual (nothing saved).

Add each new TEL results release to the extraction and re-run build_reported.py when it is published (expected early February 2027)."""
import argparse, csv, sys, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('quarter'); a.add_argument('--dry', action='store_true'); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q')
    R = pd.read_csv(H/'reported.csv', parse_dates=['results_date']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); R = R.set_index('q')
    Xd = pd.read_csv(H/'data'/'hs8486_monthly.csv', dtype={'statInfId': str}); Xd['m'] = pd.PeriodIndex(Xd.month, freq='M'); Xd = Xd.set_index('m')
    X = Xd.hs8486_total
    m1 = q.asfreq('M', 'start'); m2 = m1 + 1
    now = pd.Timestamp.now()
    if o.dry:
        if q not in R.index: sys.exit(f'{q} is not in reported.csv; nothing to check against')
        cut = q.end_time.normalize()                              # the frozen forecast date: last day of the quarter's third month
    else:
        if q in R.index: sys.exit(f'TEL has already published {q} results (in reported.csv): too late, nothing saved')
        cut = now
    if m2 not in X.index:
        sys.exit(f'{m2} export detail is not in data/hs8486_monthly.csv yet (run get_data.py --latest-only after e-Stat posts it); nothing saved')
    K = R[R.results_date < cut]
    s = lambda k: K.loc[k, 'net_sales_m'] if k in K.index else None
    q4 = q - 4
    if s(q4) is None or (q4.asfreq('M', 'start')) not in X.index: sys.exit(f'{q4} sales or exports missing; no forecast')
    x2 = X[m1] + X[m2]; x2_4 = X[q4.asfreq('M', 'start')] + X[q4.asfreq('M', 'start') + 1]
    row = dict(run_local=now.isoformat(timespec='seconds'), quarter=str(q), m1=str(m1), m2=str(m2),
               m2_file_updated=Xd.loc[m2, 'file_updated'], m2_statInfId=Xd.loc[m2, 'statInfId'],
               X_m1m2=int(x2), X_m1m2_yearago=int(x2_4), yearago_quarter=str(q4), yearago_sales=s(q4),
               form=round(x2 * s(q4) / x2_4), S_last=K.sort_values('results_date').net_sales_m.iloc[-1], S_yearago=s(q4),
               S_growth=round(s(q4) * s(q - 1) / s(q - 5)) if s(q - 1) and s(q - 5) else '',
               S_avg2y=round((s(q4) + s(q - 8)) / 2) if s(q - 8) else '')
    for k, v in row.items(): print(f'{k:18} {v}')
    if o.dry:
        act = R.loc[q, 'net_sales_m']
        print(f'actual {act}: form miss {(row["form"]/act - 1)*100:+.2f}%, ' + ', '.join(
            f'{c} miss {(row[c]/act - 1)*100:+.2f}%' for c in ('S_last', 'S_yearago', 'S_growth', 'S_avg2y') if row[c] != ''))
        print('dry run: nothing saved'); return
    p = H/'live_forecasts.csv'
    if p.exists() and str(q) in set(pd.read_csv(p).quarter.astype(str)): sys.exit(f'{q} already saved; not overwritten')
    new = not p.exists()
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('appended to', p.name)


if __name__ == '__main__':
    main()
