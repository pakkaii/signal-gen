"""Forward test: saves a quarter's revenue forecast once the company's own notice for the quarter's last month is out, before its results. Method: frozen_choices.json (main forms only).

    python forecast_live.py --check                 # rebuilds the past quarters from the saved files; must say "0 differ" three times (Geely: quarters only, from April 2024)
    python forecast_live.py 2026Q4 geely            # one HKEXnews title search, one notice, then the forecast (geely, airchina or eastern)
    python forecast_live.py 2026Q4 geely --ytd 3000000          # if the notice cannot be read: total vehicles in the year to date (Lynk & Co included)
    python forecast_live.py 2026Q4 airchina --ytd d,r,i,cd,cr,ci --yoy d,r,i,cd,cr,ci      # RPK then freight RFTK (domestic, regional, international), year to date, millions; and the printed yearly change in %
    python forecast_live.py 2026Q3 geely --rehearse 2026-10-02  # dry run on saved files as if on that day: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. RMB million. Volumes are not written there (HKEX terms)."""
import argparse, csv, datetime as dt, html, json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import net
H = pathlib.Path(__file__).resolve().parent; OUT = H / 'live_forecasts.csv'; Q = pd.Period
STOCK = dict(geely=312, airchina=8366, eastern=1558); NAME = dict(geely='Geely', airchina='Air China', eastern='China Eastern Airlines')
KEYS = ['rpk_Domestic', 'rpk_Regional', 'rpk_International', 'cargo_Domestic', 'cargo_Regional', 'cargo_International']
SIDES = ['form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']; step = lambda X, k: X.loc[k] if k.quarter == 1 else X.loc[k] - X.loc[k - 1]
FILE = lambda co: H / f"data/{'geely' if co == 'geely' else 'china'}_rows.csv"


def volumes(co):
    """year to date by quarter, the same a year earlier (airlines), notice dates"""
    V = pd.read_csv(FILE(co), dtype={'date': str}); V['d'] = pd.to_datetime(V.date)
    if co == 'geely':
        V['q'] = pd.PeriodIndex(V.month, freq='M').asfreq('Q'); V = V[pd.PeriodIndex(V.month, freq='M').month % 3 == 0].set_index('q'); V = V[V.index >= Q('2023Q4', freq='Q')]; assert V.index.is_unique and (V.ok == True).all(), 'Geely: ok'
        return pd.Series(np.where(V.index.year >= 2025, V.total, V.total - V.lynk - V.livan), V.index), None, V.d
    V = V[(V.company == co) & (V.region != 'Total')].copy(); assert (V.ok == True).all(), 'airline: ok'
    V['q'] = (V.d.dt.to_period('M') - 1).dt.asfreq('Q'); V['py'] = V.ytd_py.fillna(V.ytd / (1 + V.ytd_yoy / 100)); V['k'] = V.block + '_' + V.region; V = V.sort_values('d').drop_duplicates(['q', 'k'], keep='last')
    return V.pivot_table(index='q', columns='k', values='ytd'), V.pivot_table(index='q', columns='k', values='py'), V.groupby('q').d.max()


def forecast(co, q, Y, YP, fd):
    R = pd.read_csv(H / f'revenue_{co}.csv', parse_dates=['results_date']); R = R[R.quarter.str[4] == 'Q']; R.index = pd.PeriodIndex(R.quarter, freq='Q')
    val = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else np.nan; last = val(q - 1)
    S = dict(S_last=last, S_yearago=val(q - 4), S_growth=val(q - 4) * last / val(q - 5), S_avg2y=(val(q - 4) + val(q - 8)) / 2)
    if co == 'geely': return dict(form=last * step(Y, q) / step(Y, q - 1), **{k: last if np.isnan(x) else x for k, x in S.items()})      # frozen: last period stands in for a missing one
    U = pd.read_csv(H / 'yields.csv', parse_dates=['public']); u = U[(U.company == co) & (U.public <= fd)].sort_values('year').iloc[-1]; w = dict(zip(KEYS, [u.dom, u.reg, u.intl, u.cargo, u.cargo, u.cargo])); T = lambda a: float(sum(a[k] * w[k] for k in KEYS))
    return dict(form=val(q - 4) * T(step(Y, q)) / T(step(YP, q)) * (last / T(step(Y, q - 1))) / (val(q - 5) / T(step(YP, q - 1))), **S)


def check():
    for co in STOCK:
        Y, YP, D = volumes(co); P = pd.read_csv(H / f'out_{co}/periods.csv'); P = P[P.quarter.str[4] == 'Q']; bad = 0
        for r in P.itertuples():
            f = forecast(co, Q(r.quarter), Y, YP, pd.Timestamp(r.forecast_date)); bad += any(not abs(f[c] / getattr(r, c) - 1) < 1e-5 for c in SIDES)
        print(f'{NAME[co]}: {len(P)} quarters rebuilt, {bad} differ')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('company', nargs='?', choices=list(STOCK)); ap.add_argument('--check', action='store_true'); ap.add_argument('--ytd'); ap.add_argument('--yoy'); ap.add_argument('--rehearse'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter or not a.company: ap.error('give a quarter and a company')
    co, q = a.company, Q(a.quarter, freq='Q'); m = q.asfreq('M', 'end'); today = dt.date.fromisoformat(a.rehearse) if a.rehearse else dt.date.today(); mon = m.strftime('%B')
    if not a.rehearse and OUT.exists() and any(r['quarter'] == str(q) and r['company'] == co for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{co} {q} is already saved; nothing changed')
    if today <= q.end_time.date(): sys.exit(f'{q} has not ended')
    start = (q.end_time + pd.Timedelta(days=1)).date(); when = lambda x: dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M')
    if a.rehearse: b = (H / f'data/list_{co}.json').read_bytes()
    else:
        url = f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={STOCK[co]}&documentType=-1&fromDate={start:%Y%m%d}&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E'
        s, h, b = net.fetch(url, H / f'data/live/list_{co}_{today}.json', refresh=True)
        if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
        if s != 200: sys.exit(f'title search failed ({s}); nothing saved')
    L = [x for x in json.loads(json.loads(b.decode('utf-8'))['result'] or '[]') or [] if start <= when(x).date() <= today]
    for x in L: x['t'] = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])).strip()
    print(len(L), 'titles since the quarter ended')
    vol = re.compile(r'sales volume' if co == 'geely' else r'operating data', re.I)
    out = [x for x in L if re.search(r'quarterly (report|results)|(annual|final|interim) results|results announcement|preliminary (financial|results)|estimate|profit (alert|warning|forecast)|positive profit|(in|de)crease in results', x['t'], re.I) and not re.search(r'date of|board meeting|briefing|convening', x['t'], re.I) and not vol.search(x['t'])]
    if out: print('ALERT OR RESULTS ALREADY OUT:', *[f"{x['DATE_TIME']} {x['t'][:110]} https://www1.hkexnews.hk{x['FILE_LINK']}" for x in out], sep='\n  ')
    if [x for x in out if not re.search(r'estimate|alert|warning|forecast|positive profit', x['t'], re.I)]: sys.exit('results are already out: too late, nothing saved')
    N = sorted([x for x in L if vol.search(x['t']) and re.search(rf'\b{mon},? ?{m.year}\b', x['t'], re.I) and x['FILE_LINK'].lower().endswith('.pdf')], key=when)
    if not N: sys.exit(f'the notice for {mon} {m.year} is not out yet; nothing saved. Titles seen: ' + ' | '.join(x['t'][:60] for x in L[:12]))
    if len(N) > 1: print('MORE THAN ONE NOTICE, the first is used:', *[f"{x['DATE_TIME']} {x['t'][:110]}" for x in N], sep='\n  ')
    x = N[0]; d = when(x); f = f"{co}/monthly/{d:%Y%m%d}_{x['FILE_LINK'].rsplit('/', 1)[1]}"
    if (d.year, d.month) != ((m + 1).year, (m + 1).month): sys.exit(f'the notice is dated {d}, not in the month after the quarter; look before going on. Nothing saved')
    if a.rehearse and not (H / 'data' / f).exists(): sys.exit(f'rehearsal: data/{f} is not on disk')
    s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], H / 'data' / f)
    if s in (401, 403, 429): sys.exit('refused by the server: stop, do not retry')
    if s != 200: sys.exit(f'notice not downloaded ({s}); nothing saved')
    print('notice:', x['DATE_TIME'], x['t'], f); fd = pd.Timestamp(d.date())
    old = pd.read_csv(FILE(co), dtype={'date': str}); r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(H / f"read_{'geely' if co == 'geely' else 'china'}.py")], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: print('READER FAILED:', r.stderr[-400:])
    new = pd.read_csv(FILE(co), dtype={'date': str}); same = new[new.file.isin(old.file)].reset_index(drop=True); assert same.equals(old.reset_index(drop=True)) or np.allclose(same.select_dtypes('number'), old.select_dtypes('number'), equal_nan=True), 'older rows changed: look before going on'
    bad = new[(new.file == f.rsplit('/', 1)[1]) & (new.ok != True)]; how = 'read by script'; typed = [float(z) for z in a.ytd.split(',')] if a.ytd else None
    if len(bad) and not a.ytd: sys.exit(f'COULD NOT READ the {mon} notice (the parts do not add up): open data/{f} and use --ytd (see the top of this file). Nothing saved')
    if a.ytd: new[new.file != f.rsplit('/', 1)[1]].to_csv(FILE(co), index=False); how = 'typed in from the notice'
    Y, YP, D = volumes(co)
    if a.ytd and co == 'geely': assert len(typed) == 1; Y.loc[q] = typed[0]
    elif a.ytd: g = [float(z) for z in a.yoy.split(',')]; assert len(typed) == len(g) == 6; Y.loc[q, KEYS] = typed; YP.loc[q, KEYS] = [i / (1 + j / 100) for i, j in zip(typed, g)]
    elif q not in Y.index: sys.exit(f'COULD NOT READ the {mon} notice: open data/{f} and use --ytd (see the top of this file). Nothing saved')
    z = step(Y, q) / step(Y, q - 1); print('year to date:', Y.loc[q] if co == 'geely' else Y.loc[q].to_dict(), '| quarter / last quarter:', round(z, 3) if co == 'geely' else z.round(3).to_dict())
    print('quarter / a year ago:', round(step(Y, q) / step(Y, q - 4), 3) if co == 'geely' else (step(Y, q) / step(YP, q)).round(3).to_dict())
    F = forecast(co, q, Y, YP, fd); assert not any(np.isnan(v) for v in F.values()), F
    if a.rehearse: return print('REHEARSAL, nothing saved:', {k: round(v, 1) for k, v in F.items()})
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), company=co, notice_date=str(fd.date()), notice_time_hk=f'{d:%H:%M}', **{k: round(v) for k, v in F.items()}, unit='RMB million', volumes=how, alert_before=' ; '.join(z['t'][:80] for z in out), source='https://www1.hkexnews.hk' + x['FILE_LINK'])
    first = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as g:
        w = csv.DictWriter(g, list(row))
        if first: w.writeheader()
        w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
