"""Forward test: saves the forecast of Indus Motor's net sales for a quarter once PAMA has posted the quarter's last month,
before Indus's results. Appends to live_forecasts.csv; never overwrites a saved row.

    python forecast_live.py 2026Q4          # use PAMA's December 2026 PDF if studies/c_millat already saved it (its 21 Jan run),
                                            # else fetch PAMA's monthly page and the PDF; read both Toyota lines; save the forecast
    python forecast_live.py 2026Q4 --car 3100 --imv 600 --posted "Tue, 12 Jan 2027 10:00:00 GMT"
                                            # if the PDF cannot be read automatically, give the month's units by hand
    python forecast_live.py 2025Q4 --dry    # dry run from units_monthly.csv only (prints, saves nothing)

Forecasts, as in frozen_choices.json (company figures published before the forecast date only), WU = car + 2.2 x IMV:
  form      Rev(q-4) x WU(q)/WU(q-4) x drift, drift = (Rev(q-1)/Rev(q-5)) / (WU(q-1)/WU(q-5))
  form_d1   the same with drift = 1;  form_w1  plain units (weight 1)
  S_last    hardest simple forecast (newest published quarter); also S_yearago, S_growth, S_avg2y
PAMA's PDF labels sit a row away from their numbers, so each line is found by matching the fiscal year's earlier months."""
import argparse, calendar, csv, datetime as dt, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import net

H = pathlib.Path(__file__).resolve().parent
OUT = H/'live_forecasts.csv'
W = 2.2


def pdftext(p):
    exe = shutil.which('pdftotext') or next((x for x in ['C:/Program Files/Git/mingw64/bin/pdftotext.exe'] if pathlib.Path(x).exists()), None)
    if not exe: return None
    r = subprocess.run([exe, '-layout', str(p), '-'], capture_output=True)
    return r.stdout.decode('utf-8', 'replace')


def find(t, known):
    """the number that follows the known earlier months of the fiscal year on one line; confirmed if the next number is the total"""
    for line in (t or '').splitlines():
        nums = [int(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', line)]
        for i in range(len(nums) - len(known)):
            if nums[i:i+len(known)] == known:
                v = nums[i+len(known)]
                tot = nums[i+len(known)+1] if i+len(known)+1 < len(nums) else None
                return v, ('total confirmed' if tot == sum(known)+v else 'total not on the line')
    return None


def get_pdf(m):
    name = calendar.month_name[m.month]
    saved = sorted((H.parent/'c_millat'/'data'/'pama').glob(f'*{name}*{m.year}*.pdf'))
    if saved:
        p = saved[-1]
        L = pd.read_csv(H.parent/'c_millat'/'requests_log.csv', dtype=str)
        hit = L[L.url.str.endswith(p.name, na=False) & (L.status == '200')]
        return p, (hit.last_modified.iloc[-1] if len(hit) else ''), 'saved by c_millat: ' + (hit.url.iloc[-1] if len(hit) else p.name)
    s, h, b = net.fetch('https://pama.org.pk/monthly-production-sales-of-vehicles/', net.DATA/'pama'/f'monthly_page_{dt.date.today()}.html', refresh=True)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    links = [l for l in set(re.findall(r'href="([^"]+\.pdf)"', b.decode('utf-8', 'replace'))) if name.lower() in l.lower() and str(m.year) in l]
    if not links: return None
    url = sorted(links)[-1]; p = net.DATA/'pama'/url.rsplit('/', 1)[-1]
    s, h, b = net.fetch(url, p, refresh=True)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    if s != 200: return None
    return p, next((v for k, v in h.items() if k.lower() == 'last-modified'), ''), url


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('quarter'); a.add_argument('--car', type=int); a.add_argument('--imv', type=int)
    a.add_argument('--posted'); a.add_argument('--dry', action='store_true'); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q'); m3 = q.asfreq('M', 'e')
    Um = pd.read_csv(H/'units_monthly.csv')
    C = {pd.Period(r.month, 'M'): r.car for r in Um.itertuples()}; I = {pd.Period(r.month, 'M'): r.imv for r in Um.itertuples()}
    posted, url, note = '', '', ''
    if o.dry:
        if m3 not in C: sys.exit('dry run needs the month in units_monthly.csv')
    elif o.car is not None and o.imv is not None:
        C[m3], I[m3], posted, url, note = o.car, o.imv, o.posted or '', 'given by hand', 'by hand'
    else:
        g = get_pdf(m3)
        if g is None: sys.exit(f'PAMA has not posted {m3} yet (no matching PDF). Run again later.')
        p, posted, url = g
        t = pdftext(p)
        fy0 = pd.Period(f'{m3.year if m3.month >= 7 else m3.year-1}-07', 'M')
        months = list(pd.period_range(fy0, m3-1, freq='M'))
        rc, ri = find(t, [int(C[x]) for x in months]), find(t, [int(I[x]) for x in months])
        if not rc or not ri:
            sys.exit(f'PDF {p} saved but a Toyota line was not matched (car {rc}, IMV {ri}). Read {m3} by hand and rerun with '
                     f'--car N --imv N --posted "{posted}"')
        C[m3], I[m3] = rc[0], ri[0]; note = f'car: {rc[1]}; IMV: {ri[1]}'
    fdate = pd.Timestamp(pd.to_datetime(posted).date()) + pd.Timedelta(days=1) if posted else pd.Timestamp(dt.date.today())
    if o.dry: fdate = (m3+1).to_timestamp() + pd.Timedelta(days=10)
    R = pd.read_csv(H/'reported.csv', parse_dates=['published']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q')
    K = {r.q: r.net_sales_pkr_m for r in R.itertuples() if r.published < fdate}
    if q in K and not o.dry:
        sys.exit(f'Indus has already published {q}: too late, nothing saved')
    def un(x, w=W): return sum(C[x.asfreq('M', 's')+i] + w*I[x.asfreq('M', 's')+i] for i in range(3))
    drift = (K[q-1]/K[q-5])/(un(q-1)/un(q-5))
    row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), quarter=str(q), pama_source=url, pama_posted=posted,
               forecast_date=fdate.date(), month3_car=C[m3], month3_imv=I[m3], read_note=note, wu_q=round(un(q), 1), wu_q4=round(un(q-4), 1),
               form=round(K[q-4]*un(q)/un(q-4)*drift, 1), form_d1=round(K[q-4]*un(q)/un(q-4), 1),
               form_w1=round(K[q-4]*un(q, 1)/un(q-4, 1)*(K[q-1]/K[q-5])/(un(q-1, 1)/un(q-5, 1)), 1),
               S_last=round(K[max(K)], 1), S_yearago=round(K[q-4], 1), S_growth=round(K[q-4]*K[q-1]/K[q-5], 1),
               S_avg2y=round((K[q-4]+K[q-8])/2, 1) if q-8 in K else '')
    for k, v in row.items(): print(f'{k:14} {v}')
    if o.dry: print('dry run: nothing saved'); sys.exit()
    if OUT.exists() and str(q) in set(pd.read_csv(OUT).quarter):
        sys.exit(f'{q} already saved in live_forecasts.csv; not overwritten')
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('saved to', OUT.name)
