"""Forward test for DraftKings: the form fixed in frozen_choices.json (as applied after the review: New York, New Jersey and Massachusetts;
Ohio left out because it posts after the forecast date) for one new quarter, saved before DraftKings reports.

  python forecast_live.py 2026Q4 --fetch   download the newest New York weekly file, and New Jersey's and Massachusetts' reports for the
                                           quarter's months that are not yet in data/; read DraftKings' figures; append to live_forecasts.csv
  python forecast_live.py 2026Q3 --dry     the same from the files already in data/, printed only (check: must equal periods.csv)

A component counts only if all its months (New York: 90% of the quarter's days) are published; a missing one is left out, as in the test.
Earlier quarters come from ggr_quarterly.csv and revenue.csv (refresh revenue.csv with revenue.py if a quarter has been filed since).
Manual fallback if a PDF cannot be read: --nj YYYY-MM=igaming_DK,igaming_GN,sports_DK and --ma YYYY-MM=accrual_win (repeatable)."""
import argparse, calendar, csv, datetime as dt, pathlib, re, shutil, subprocess, sys
import numpy as np, pandas as pd, openpyxl
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import net
D = H/'data'
num = lambda s: float(s.replace('$', '').replace(',', '').replace('(', '-').replace(')', ''))


def pdftext(p, mode):
    exe = shutil.which('pdftotext') or 'C:/Program Files/Git/mingw64/bin/pdftotext.exe'
    return subprocess.run([exe, mode, str(p), '-'], capture_output=True).stdout.decode('utf-8', 'replace')


def nj_values(p):
    """New Jersey release: first 'DraftKings Resorts' row = internet gaming win, second = online sports; 'Golden Nugget Golden Nugget' = DK's
    second online casino brand. The first number after the brand and casino words is the month."""
    t = pdftext(p, '-raw')
    dk = [l for l in t.splitlines() if l.startswith('DraftKings Resorts ')]
    gn = [l for l in t.splitlines() if l.startswith('Golden Nugget Golden Nugget ')]
    first = lambda l: num(re.findall(r'\(?[\d,]+\)?', l.split(' ', 2)[2])[0])
    if len(dk) < 2 or not gn:
        return None
    return dict(igaming=first(dk[0]) + first(gn[0]), sports=first(dk[1]), check_dk_total=first(dk[0]) + first(dk[1]))


def ma_value(p):
    """Massachusetts report: DraftKings' own-month online row: wagers, accrual win, hold, taxable, tax; the accrual win is the 2nd $ figure."""
    for l in pdftext(p, '-table').splitlines():
        if l.startswith('DraftKings'):
            v = re.findall(r'\$-?[\d,]+\.\d\d', l)
            if len(v) >= 2: return num(v[1])
    return None


def ny_quarter(path, q):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True); day = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        hdr = next((i for i, r in enumerate(rows) if r and any(str(c).strip() == 'Week-Ending' for c in r if c)), None)
        if hdr is None: continue
        jw = [j for j, c in enumerate(rows[hdr]) if str(c).strip() == 'Week-Ending'][0]; jg = [j for j, c in enumerate(rows[hdr]) if str(c).strip() == 'GGR'][0]
        for r in rows[hdr+1:]:
            if isinstance(r[jw], dt.datetime) and isinstance(r[jg], (int, float)):
                for k in range(7): day[r[jw].date() - dt.timedelta(days=k)] = r[jg]/7
    s, e = q.start_time.date(), q.end_time.date(); n = (e - s).days + 1
    cov = [v for d, v in day.items() if s <= d <= e]
    return sum(cov), len(cov)/n, max(day).isoformat()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('quarter'); a.add_argument('--fetch', action='store_true'); a.add_argument('--dry', action='store_true')
    a.add_argument('--nj', action='append', default=[]); a.add_argument('--ma', action='append', default=[]); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q'); months = [q.asfreq('M', 's') + i for i in range(3)]
    ny = D/'ny'/'draftkings-sport-book-weekly.xlsx'
    if o.fetch:
        ny = D/'live'/f'draftkings-sport-book-weekly_{dt.date.today()}.xlsx'
        s, _, _ = net.fetch('https://gaming.ny.gov/draftkings-sport-book-weekly-report-excel', ny)
        if s != 200: sys.exit(f'New York answered {s}; not retried')
    notes, comp = [], {}
    g, cov, last = ny_quarter(ny, q)
    if cov >= 0.9: comp['NY_sports'] = g
    notes.append(f'NY coverage {cov:.3f} (newest week ending {last})')
    man_nj = {k: [float(x) for x in v.split(',')] for k, v in (x.split('=') for x in o.nj)}
    man_ma = {k: float(v) for k, v in (x.split('=') for x in o.ma)}
    nj_i, nj_s, ma = [], [], []
    page = None
    for m in months:
        name = calendar.month_name[m.month]; key = str(m)
        p = D/'nj'/f'{key}_{name}{m.year}.pdf'
        if o.fetch and not p.exists() and key not in man_nj:
            s, _, _ = net.fetch(f'https://www.nj.gov/oag/ge/docs/Financials/PressRelease{m.year}/{name}{m.year}.pdf', p)
            if s in (401, 403, 429): sys.exit('New Jersey refused; not retried')
        if key in man_nj: v = dict(igaming=man_nj[key][0] + man_nj[key][1], sports=man_nj[key][2]); notes.append(f'NJ {key} by hand')
        else: v = nj_values(p) if p.exists() else None
        if v: nj_i.append(v['igaming']); nj_s.append(v['sports'])
        else: notes.append(f'NJ {key} not available')
        mp = next(iter(sorted((D/'ma').glob(f'*{name}-{m.year}*.pdf'))), None)
        if o.fetch and mp is None and key not in man_ma:
            if page is None:
                page = ''
                for u, n in (('https://massgaming.com/about/revenue/', 'ma_revenue'), ('https://massgaming.com/regulations/revenue/revenue-report-archives/', 'ma_archives')):
                    s, _, b = net.fetch(u, D/'live'/f'{n}_{dt.date.today()}.html', refresh=True)
                    if s in (401, 403, 429): sys.exit('Massachusetts refused; not retried')
                    page += b.decode('utf-8', 'replace')
            link = next(iter(re.findall(rf'href="(https://massgaming\.com/wp-content/uploads/MGC[^"]*{name}-{m.year}[^"]*\.pdf)"', page)), None)
            if link:
                mp = D/'ma'/link.rsplit('/', 1)[1]; s, _, _ = net.fetch(link, mp)
                if s in (401, 403, 429): sys.exit('Massachusetts refused; not retried')
        if key in man_ma: ma.append(man_ma[key]); notes.append(f'MA {key} by hand')
        elif mp is not None and mp.exists() and ma_value(mp) is not None: ma.append(ma_value(mp))
        else: notes.append(f'MA {key} not available')
    if len(nj_i) == 3: comp['NJ_igaming'] = sum(nj_i); comp['NJ_sports'] = sum(nj_s)
    if len(ma) == 3: comp['MA_sports'] = sum(ma)
    # history and the frozen form (as in score.py)
    Gq = pd.read_csv(H/'ggr_quarterly.csv'); Gq = Gq[Gq.company == 'DKNG']
    G = {}
    for r in Gq.itertuples(): G.setdefault(pd.Period(r.quarter, 'Q'), {})[r.component] = r.ggr
    G[q] = comp
    Rv = pd.read_csv(H/'revenue.csv', parse_dates=['published']); Rv = Rv[Rv.company == 'DKNG']
    fdate = q.end_time.normalize() + pd.Timedelta(days=25)
    A = {pd.Period(r.quarter, 'Q'): r.revenue for r in Rv.itertuples() if r.published < fdate}
    if q in A and not o.dry: sys.exit(f'DraftKings has already published {q}: too late, nothing saved')
    import score as S
    gr, comps = S.gratio(G, q, q-4)
    ch = []
    for k in (q-1, q-2, q-3, q-4):
        gk, _ = S.gratio(G, k, k-4)
        if k in A and k-4 in A and pd.notna(gk): ch.append((A[k]/A[k-4])/gk)
    drift = float(np.median(ch)) if len(ch) >= 2 else 1.0
    row = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), forecast_date=fdate.date(),
               components=';'.join(comps), **{f'G_{c}': round(v, 2) for c, v in sorted(comp.items())}, g_ratio=round(gr, 6), drift=round(drift, 6),
               form=round(A[q-4]*gr*drift, 3), form_d1=round(A[q-4]*gr, 3), S_last=A[max(k for k in A if k < q)], S_yearago=A[q-4],
               S_growth=round(A[q-4]*A[q-1]/A[q-5], 3), notes=' | '.join(notes))
    for k, v in row.items(): print(f'{k:14} {v}')
    if o.dry: print('dry run: nothing saved'); return
    p = H/'live_forecasts.csv'
    if p.exists() and str(q) in set(pd.read_csv(p).quarter.astype(str)): sys.exit(f'{q} already saved; not overwritten')
    new = not p.exists()
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('appended to', p.name)


if __name__ == '__main__':
    main()
