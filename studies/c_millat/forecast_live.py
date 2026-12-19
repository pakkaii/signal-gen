"""Forward test: saves the forecast of Millat's net sales for a quarter once PAMA has posted the quarter's last month,
before Millat's results. Appends to live_forecasts.csv; never overwrites a saved row.

    python forecast_live.py 2026Q4          # fetch PAMA's monthly page and latest PDF, read Millat's sales, save the forecast
    python forecast_live.py 2026Q4 --units 2100 --posted 2027-01-12
                                            # if the PDF cannot be read automatically, give December's units by hand
    python forecast_live.py 2025Q4 --dry    # dry run from units_monthly.csv only (prints, saves nothing)

Forecasts, as in frozen_choices.json (company figures published before the forecast date only):
  form      Rev(q-4) x Units(q)/Units(q-4) x drift, drift = (Rev(q-1)/Rev(q-5)) / (Units(q-1)/Units(q-5))
  form_d1   the same with drift = 1
  S_avg2y   hardest simple forecast: average of the same quarter 1 and 2 years ago; also S_yearago, S_growth, S_last
The PDF's Last-Modified header is saved as PAMA's posting time, which the test could not measure for past months."""
import argparse, calendar, csv, datetime as dt, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import net

H = pathlib.Path(__file__).resolve().parent
OUT = H/'live_forecasts.csv'


def pdftext(p):
    exe = shutil.which('pdftotext') or next((x for x in ['C:/Program Files/Git/mingw64/bin/pdftotext.exe'] if pathlib.Path(x).exists()), None)
    if not exe: return None
    t = p.with_suffix('.txt'); subprocess.run([exe, '-layout', str(p), str(t)], capture_output=True)
    return t.read_text(encoding='utf-8', errors='replace') if t.exists() else None


def fetch_month(m, units):
    """Finds PAMA's PDF for month m on the monthly page, saves it, and reads Millat's sales for m by matching the
    known earlier months of the fiscal year in the PDF's rows (labels in these PDFs sit a row away from numbers)."""
    s, h, b = net.fetch('https://pama.org.pk/monthly-production-sales-of-vehicles/', net.DATA/'pama'/f'monthly_page_{dt.date.today()}.html', refresh=True)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    name = calendar.month_name[m.month]
    links = [l for l in set(re.findall(r'href="([^"]+\.pdf)"', b.decode('utf-8', 'replace')))
             if name.lower() in l.lower() and str(m.year) in l]
    if not links: return None
    url = sorted(links)[-1]
    p = net.DATA/'pama'/url.rsplit('/', 1)[-1]
    s, h, b = net.fetch(url, p, refresh=True)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    if s != 200: return None
    posted = next((v for k, v in h.items() if k.lower() == 'last-modified'), '')
    t = pdftext(p)
    fy0 = pd.Period(f'{m.year if m.month >= 7 else m.year-1}-07', 'M')
    known = [int(units[x]) for x in pd.period_range(fy0, m-1, freq='M')]
    for line in (t or '').splitlines():
        nums = [int(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', line)]
        for i in range(len(nums)-len(known)-1):
            if nums[i:i+len(known)] == known:
                v, tot = nums[i+len(known)], nums[i+len(known)+1]
                if tot == sum(known)+v:
                    return v, posted, url
    print('PDF saved but Millat line not matched:', p); return ('unread', posted, url)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter'); a.add_argument('--units', type=int); a.add_argument('--posted')
    a.add_argument('--dry', action='store_true'); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q'); m3 = q.asfreq('M', 'e')
    Um = pd.read_csv(H/'units_monthly.csv'); U = {pd.Period(r.month, 'M'): r.units for r in Um.itertuples()}
    posted, url = '', ''
    if o.dry:
        if m3 not in U: sys.exit('dry run needs the month in units_monthly.csv')
    elif o.units:
        U[m3] = o.units; posted = o.posted or ''; url = 'given by hand'
    else:
        r = fetch_month(m3, U)
        if r is None: sys.exit(f'PAMA has not posted {m3} yet (no matching PDF on the monthly page). Run again later.')
        if r[0] == 'unread': sys.exit(f'Read Millat sales for {m3} from {r[2]} by hand and rerun with --units N --posted "{r[1]}"')
        U[m3], posted, url = r
    fdate = pd.Timestamp(pd.to_datetime(posted).date()) + pd.Timedelta(days=1) if posted else pd.Timestamp(dt.date.today())
    R = pd.read_csv(H/'reported.csv', parse_dates=['published']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q')
    K = {r.q: r.net_sales_pkr_m for r in R.itertuples() if r.published < fdate}
    if o.dry:
        fdate = (m3+1).to_timestamp()+pd.Timedelta(days=10); K = {r.q: r.net_sales_pkr_m for r in R.itertuples() if r.published < fdate}
    if any(r.q == q and r.published < fdate for r in R.itertuples()) and not o.dry:
        sys.exit(f'Millat has already published {q}: too late, nothing saved')
    def un(x): return sum(U[x.asfreq('M', 's')+i] for i in range(3))
    drift = (K[q-1]/K[q-5])/(un(q-1)/un(q-5))
    row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), quarter=str(q), pama_url=url, pama_posted=posted,
               forecast_date=fdate.date(), month3_units=U[m3], units_q=un(q), units_q4=un(q-4),
               form=round(K[q-4]*un(q)/un(q-4)*drift, 1), form_d1=round(K[q-4]*un(q)/un(q-4), 1),
               S_avg2y=round((K[q-4]+K[q-8])/2, 1), S_yearago=round(K[q-4], 1),
               S_growth=round(K[q-4]*K[q-1]/K[q-5], 1), S_last=round(K[max(K)], 1))
    print(row)
    if o.dry: print('dry run: nothing saved'); sys.exit()
    if OUT.exists() and str(q) in set(pd.read_csv(OUT).quarter):
        sys.exit(f'{q} already saved in live_forecasts.csv; not overwritten')
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('saved to', OUT.name)
