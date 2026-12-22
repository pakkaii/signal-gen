"""Forward test: the fixed form of frozen_choices.json for one new quarter, written down before the company reports.

  python forecast_live.py 2026Q4 --fetch    take the newest weekly volumes workbook saved by studies/daily_sources (cpkc_volumes),
                                            download the EIA monthly diesel file and the Federal Reserve H.10 Canada page into data/live/,
                                            and append the forecast to live_forecasts.csv
  python forecast_live.py 2026Q3 --dry      the same from this study's own data files, printed only (check: must equal quarters.csv)

Revenue for the quarter before comes from revenue.csv (refresh it with revenue.py if a new quarter has been filed since).
The quarter is scored when its results are out (CPKC's Q4 2026 results: late January 2027).
Also writes form_add, the second form frozen in frozen_choices_addendum.json (fuel term 1 + 0.05 x (D_q - D_{q-1})),
so the forward test scores both. form stays the method of record."""
import sys, re, csv, pathlib, datetime as dt
import numpy as np, pandas as pd, openpyxl, xlrd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import net
D = H / 'data'
SAVER = H.parent / 'daily_sources' / 'data'
EIA = 'https://www.eia.gov/dnav/pet/hist_xls/EMD_EPD2D_PTE_NUS_DPGm.xls'
H10 = 'https://www.federalreserve.gov/releases/h10/hist/dat00_ca.htm'


def weekly(path):
    W = {}
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for name in wb.sheetnames:
        if not re.fullmatch(r'CPKC 20\d\d', name):
            continue
        rows = list(wb[name].iter_rows(values_only=True))
        end = [r for r in rows if r and r[1] == 'Ending'][0]
        tot = [r for r in rows if r and isinstance(r[1], str) and r[1].upper().startswith('TOTAL REVENUE')][0]
        for e, v in zip(end[2:], tot[2:]):
            if isinstance(e, dt.datetime) and isinstance(v, (int, float)):
                W[e.date()] = float(v)
    return W


def rtm(W, q):
    day = {}
    for e, v in W.items():
        for k in range(7):
            day[e - dt.timedelta(days=k)] = v / 7
    s, e = q.start_time.date(), q.end_time.date()
    days = [s + dt.timedelta(days=i) for i in range((e - s).days + 1)]
    cov = [d for d in days if d in day]
    return sum(day[d] for d in cov), len(cov) / len(days)


def diesel(path):
    s = xlrd.open_workbook(str(path)).sheet_by_name('Data 1'); M = {}
    for i in range(3, s.nrows):
        if s.cell_value(i, 1) != '':
            M[pd.Period(xlrd.xldate_as_datetime(s.cell_value(i, 0), 0), 'M')] = s.cell_value(i, 1)
    return lambda q: np.mean([M.get(pd.Period(q.start_time, 'M') + i - 2, np.nan) for i in range(3)])


def fx(path):
    t = pathlib.Path(path).read_text(encoding='utf-8', errors='replace')
    R = {dt.datetime.strptime(d, '%d-%b-%y').date(): float(v)
         for d, v in re.findall(r'<th[^>]*>\s*(\d{1,2}-[A-Z]{3}-\d{2})\s*</th>\s*<td[^>]*>\s*([0-9.]+)\s*</td>', t)}
    S = pd.Series(R).sort_index()
    def f(q):
        x = S[(S.index >= q.start_time.date()) & (S.index <= q.end_time.date())]
        return x.mean(), len(x), (x.index.max().isoformat() if len(x) else '')
    return f


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    q = pd.Period([a for a in sys.argv[1:] if not a.startswith('--')][0], 'Q')
    dry, fetch = '--dry' in sys.argv, '--fetch' in sys.argv
    if dry:
        vol, eia, h10 = D / 'transport_infra_cpkc_vol2026.xlsx', D / 'comb_eia_diesel_m.xls', D / 'comb_h10_cad.htm'
    else:
        vols = sorted((SAVER / 'cpkc_volumes').glob('weekly_volumes_posted_*.xlsx'))
        if not vols:
            sys.exit('no saved weekly volumes workbook in ' + str(SAVER / 'cpkc_volumes'))
        vol = vols[-1]
        eia, h10 = D / 'live' / f'eia_diesel_m_{dt.date.today()}.xls', D / 'live' / f'h10_ca_{dt.date.today()}.htm'
        if fetch:
            # EIA refuses scripts since 22 Dec 2026. The fuel term needs only months up to the quarter's first month (two-month delay),
            # so the monthly file already on disk is used whenever it covers them (published values, same file).
            disk = D / 'comb_eia_diesel_m.xls'; have = disk.exists() and np.isfinite([diesel(disk)(q), diesel(disk)(q - 1)]).all()
            if have: eia = disk; print('diesel: using the file on disk,', disk.name)
            for u, p in (((H10, h10),) if have else ((EIA, eia), (H10, h10))):
                s, _, _ = net.fetch(u, p)
                if s != 200:
                    sys.exit(f'{u} answered {s}; not retried')
        else:
            got = [sorted((D / 'live').glob(g)) for g in ('eia_diesel_m_*.xls', 'h10_ca_*.htm')]
            if not all(got):
                sys.exit('no diesel / H.10 files in data/live yet; run with --fetch')
            eia, h10 = got[0][-1], got[1][-1]
    W = weekly(vol)
    r, cov = rtm(W, q); r1, cov1 = rtm(W, q - 1)
    last = max(W)
    Rv = pd.read_csv(H / 'revenue.csv', dtype=str)
    A = {pd.Period(a, 'Q'): float(v) for a, v in zip(Rv.quarter, Rv.revenue_mcad)}
    if q - 1 not in A:
        sys.exit(f'revenue for {q - 1} is not in revenue.csv; run revenue.py first')
    Dq = diesel(eia); Fq = fx(h10)
    fx_q, n_fx, fx_last = Fq(q); fx_p, _, _ = Fq(q - 1)
    base = r * A[q - 1] / r1
    fuel = 1 + 0.10 * ((Dq(q) - 2.0) / (Dq(q - 1) - 2.0) - 1)
    fxt = 1 + 0.5 * (fx_q / fx_p - 1)
    fuel_add = 1 + 0.05 * (Dq(q) - Dq(q - 1))
    K = {k: v for k, v in A.items() if k >= pd.Period('2023Q3', 'Q')}
    row = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), volumes_file=vol.name,
               newest_week_ending=last.isoformat(), rtm_q=round(r, 1), cover_q=round(cov, 3), rtm_prev=round(r1, 1), cover_prev=round(cov1, 3),
               D_q=round(Dq(q), 4), D_prev=round(Dq(q - 1), 4), FX_q=round(fx_q, 5), fx_days=n_fx, fx_last_day=fx_last, FX_prev=round(fx_p, 5),
               rev_prev=A[q - 1], form=round(base * fuel * fxt, 1), form_add=round(base * fuel_add * fxt, 1), form_noFX=round(base * fuel, 1), form_nofuel=round(base * fxt, 1), base=round(base, 1),
               S_last=A[q - 1], S_yearago=K.get(q - 4, ''), S_growth=round(K[q - 1] ** 2 / K[q - 2], 1) if q - 2 in K else '',
               S_avg4=round(np.mean([K[q - i] for i in range(1, 5)]), 1) if all(q - i in K for i in range(1, 5)) else '',
               S_avg2y=round((K[q - 4] + K[q - 8]) / 2, 1) if q - 8 in K else '')
    for k, v in row.items():
        print(f'{k:20} {v}')
    if cov < 0.9 or last < q.end_time.date():
        print('WARNING: the week holding the quarter end is not posted yet (or coverage under 90%); this is not the forecast of record.')
    if n_fx and fx_last < (q.end_time.date() - dt.timedelta(days=4)).isoformat():
        print('WARNING: H.10 does not yet reach the quarter end.')
    if not dry and cov >= 0.9 and last >= q.end_time.date():
        p = H / 'live_forecasts.csv'; new = not p.exists()
        with open(p, 'a', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
        print('appended to', p.name)


if __name__ == '__main__':
    main()
