"""Forward test: saves a quarter's revenue forecast once the company's notice for the quarter's last month is out, before its results. Method: frozen_choices.json (main forms only; the airline's fuel line is not saved).

    python forecast_live.py --check                 # rebuilds every past quarter from the saved files; must say "0 differ" three times
    python forecast_live.py 2026Q4 gwm              # one HKEXnews title search, one notice, then the forecast (gwm, byd or southern)
    python forecast_live.py 2026Q4 gwm --ytd 1300000            # if the notice cannot be read: vehicles SOLD (not produced) in the year to date
    python forecast_live.py 2026Q4 southern --ytd d,r,i,cd,cr,ci --yoy d,r,i,cd,cr,ci      # RPK then cargo RTK (domestic, regional, international), year to date, millions; and the printed yearly change in %

Appends to live_forecasts.csv; never overwrites a saved row. RMB million. Volumes are not written there (HKEX terms)."""
import argparse, csv, datetime as dt, json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import net
H = pathlib.Path(__file__).resolve().parent; OUT = H / 'live_forecasts.csv'; Q = pd.Period
STOCK = dict(southern=2406, byd=2696, gwm=6871); NAME = dict(southern='China Southern Airlines', byd='BYD', gwm='Great Wall Motor')
KEYS = ['rpk_Domestic', 'rpk_Regional', 'rpk_International', 'cargo_Domestic', 'cargo_Regional', 'cargo_International']


def volumes(co):
    V = pd.read_csv(H / f"data/{'southern' if co == 'southern' else 'autos'}_rows.csv", dtype={'date': str}); V['d'] = pd.to_datetime(V.date); V['q'] = (V.d.dt.to_period('M') - 1).dt.asfreq('Q')
    if co == 'southern':
        V = V[V.region != 'Total'].copy(); assert (V.ok == True).all(); V['k'] = V.block + '_' + V.region; V['py'] = V.ytd / (1 + V.ytd_yoy / 100)
        return V.pivot_table(index='q', columns='k', values='ytd'), V.pivot_table(index='q', columns='k', values='py'), V.groupby('q').d.first()
    V = V[V.company == co].sort_values('d').drop_duplicates('q', keep='last').set_index('q'); return V.ytd, None, V.d


def forecast(co, q, Y, YP, fd):
    R = pd.read_csv(H / f'revenue_{co}.csv', parse_dates=['results_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q')
    val = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else np.nan
    step = lambda X, k: X.loc[k] if k.quarter == 1 else X.loc[k] - X.loc[k - 1]
    if co == 'southern':
        U = pd.read_csv(H / 'yields.csv', parse_dates=['public']); u = U[U.public <= fd].sort_values('year').iloc[-1]; w = dict(zip(KEYS, [u.dom, u.reg, u.intl, u.cargo, u.cargo, u.cargo])); S = lambda a: float(sum(a[k] * w[k] for k in KEYS))
        form = val(q - 4) * S(step(Y, q)) / S(step(YP, q)) * (val(q - 1) / S(step(Y, q - 1))) / (val(q - 5) / S(step(YP, q - 1)))
    else:
        a = 1.
        if co == 'byd': A = pd.read_csv(H / 'auto_share_byd.csv', parse_dates=['public']); s = A[A.public <= fd].sort_values('public').iloc[-1]; a = s.auto / s.total
        form = val(q - 1) * (a * step(Y, q) / step(Y, q - 1) + 1 - a)
    return dict(form=form, S_last=val(q - 1), S_yearago=val(q - 4), S_growth=val(q - 4) * val(q - 1) / val(q - 5), S_avg2y=(val(q - 4) + val(q - 8)) / 2)


def check():
    for co in STOCK:
        Y, YP, D = volumes(co); P = pd.read_csv(H / f'out_{co}/periods.csv'); bad = 0
        for r in P.itertuples():
            f = forecast(co, Q(r.quarter), Y, YP, pd.Timestamp(r.forecast_date)); bad += any(abs(f[c] / getattr(r, c) - 1) > 1e-5 for c in ['form', 'S_last', 'S_yearago', 'S_growth'])
        print(f'{NAME[co]}: {len(P)} quarters rebuilt, {bad} differ')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('company', nargs='?', choices=list(STOCK)); ap.add_argument('--check', action='store_true'); ap.add_argument('--ytd'); ap.add_argument('--yoy'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter or not a.company: ap.error('give a quarter and a company')
    co, q = a.company, Q(a.quarter, freq='Q'); m = q.asfreq('M', 'end'); today = dt.date.today(); mon = m.strftime('%B')
    if OUT.exists() and any(r['quarter'] == str(q) and r['company'] == co for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{co} {q} is already saved; nothing changed')
    if today <= q.end_time.date(): sys.exit(f'{q} has not ended')
    start = (q.end_time + pd.Timedelta(days=1)).strftime('%Y%m%d')
    url = f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={STOCK[co]}&documentType=-1&fromDate={start}&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E'
    s, h, b = net.fetch(url, H / f'data/live/list_{co}_{today}.json', refresh=True)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    if s != 200: sys.exit(f'title search failed ({s}); nothing saved')
    L = json.loads(json.loads(b.decode('utf-8'))['result'] or '[]') or []
    for x in L: x['t'] = re.sub(r'\s+', ' ', x['TITLE']).strip()
    print(len(L), 'titles since the quarter ended')
    out = [x for x in L if re.search(r'quarterly report|annual results|interim results|results announcement|preliminary (financial|results)|unaudited|estimated|profit (alert|warning|forecast)|positive profit|(in|de)crease in results', x['t'], re.I) and not re.search(r'date of|board meeting|briefing|convening', x['t'], re.I)]
    if out: print('ALERT OR RESULTS ALREADY OUT:', *[f"{x['DATE_TIME']} {x['t'][:110]} https://www1.hkexnews.hk{x['FILE_LINK']}" for x in out], sep='\n  ')
    if [x for x in out if not re.search(r'estimated|alert|warning|forecast', x['t'], re.I)]: sys.exit('results are already out: too late, nothing saved')
    pat = r'key operating data' if co == 'southern' else rf'sales volume (for|of) {mon},? ?{m.year}'
    N = [x for x in L if re.search(pat, x['t'], re.I) and x['FILE_LINK'].lower().endswith('.pdf')]
    N = sorted(N, key=lambda x: dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M'))
    if not N: sys.exit(f'the notice for {mon} {m.year} is not out yet; nothing saved. Titles seen: ' + ' | '.join(x['t'][:60] for x in L[:12]))
    x = N[0]; d = dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M'); f = f"{co}/monthly/{d:%Y%m%d}_{x['FILE_LINK'].rsplit('/', 1)[1]}"
    if (d.year, d.month) != ((m + 1).year, (m + 1).month): sys.exit(f"the notice is dated {d}, not in the month after the quarter; look before going on. Nothing saved")
    s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], H / 'data' / f)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    if s != 200: sys.exit(f'notice not downloaded ({s}); nothing saved')
    print('notice:', x['DATE_TIME'], x['t'], f); fd = pd.Timestamp(d.date())
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(H / ('read_southern.py' if co == 'southern' else 'read_autos.py'))], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: print('READER FAILED:', r.stderr[-400:])
    Y, YP, D = volumes(co); how = 'read by script'
    if a.ytd:
        v = [float(z) for z in a.ytd.split(',')]; how = 'typed in from the notice'
        if co == 'southern':
            g = [float(z) for z in a.yoy.split(',')]; assert len(v) == len(g) == 6; Y.loc[q, KEYS] = v; YP.loc[q, KEYS] = [i / (1 + j / 100) for i, j in zip(v, g)]
        else: assert len(v) == 1; Y.loc[q] = v[0]
    elif q not in Y.index: sys.exit(f'COULD NOT READ the {mon} notice: open data/{f}, take the year-to-date figures SOLD, and use --ytd (see the top of this file). Nothing saved')
    step = lambda X, k: X.loc[k] if k.quarter == 1 else X.loc[k] - X.loc[k - 1]
    print('year to date:', Y.loc[q].to_dict() if co == 'southern' else Y.loc[q], '| quarter / last quarter:', (step(Y, q) / step(Y, q - 1)).round(3).to_dict() if co == 'southern' else round(step(Y, q) / step(Y, q - 1), 3))
    if co == 'southern': print('quarter / a year ago:', (step(Y, q) / step(YP, q)).round(3).to_dict())
    F = forecast(co, q, Y, YP, fd); assert not any(np.isnan(v) for v in F.values()), F
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), company=co, notice_date=str(fd.date()), notice_time_hk=f'{d:%H:%M}', **{k: round(v) for k, v in F.items()}, unit='RMB million', volumes=how, alert_before=' ; '.join(z['t'][:80] for z in out), source='https://www1.hkexnews.hk' + x['FILE_LINK'])
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as g:
        w = csv.DictWriter(g, list(row))
        if new: w.writeheader()
        w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
