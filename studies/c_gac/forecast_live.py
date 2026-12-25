"""Forward test: saves GAC's quarterly revenue forecast once its own sales notice for the quarter's last month is out, before the results. Method: frozen_choices.json; nothing is fitted.
HKEXnews is read with the exchange's permission as reported by the project owner (21 December 2026).

    python forecast_live.py --check                               # rebuilds the 52 scored quarters from the saved files; must say "0 differ"
    python forecast_live.py 2026Q4                                # one HKEXnews title search, one notice, then the forecast
    python forecast_live.py 2026Q4 --ytd GACMotor=1,Aion=2,Hangzhou=0,Qijing=3,Honda=4,Toyota=5     # if the notice cannot be read: cars SOLD in the year to date, typed from it
    python forecast_live.py 2026Q3 --rehearse 2026-10-12          # dry run on saved files as if on that day: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. RMB million. Car counts are not written there (exchange terms)."""
import argparse, csv, datetime as dt, html, json, pathlib, re, shutil, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import numpy as np, pandas as pd
import net
OUT = H / 'live_forecasts.csv'; nan = np.nan; OWN = ['GACMotor', 'Aion', 'Gonow', 'Hangzhou', 'Qijing']; JV = ['Honda', 'Toyota']; KNOWN = set(OWN + JV + ['FiatChrysler', 'Mitsubishi', 'HondaChina', 'Hino', 'Bus', 'TotalVehicles', 'Motorcycle', 'Others', 'Commercial'])
SITE = 'https://www1.hkexnews.hk'; COLS = ['form', 'F_all', 'F_venture', 'F_yearago', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']


def units(extra=None):
    U = pd.read_csv(H / 'data/units_rows.csv', dtype={'notice': str})
    if extra is not None: U = pd.concat([U[~U.notice.isin(extra.notice)], extra])
    m = pd.PeriodIndex(U.month, freq='M'); U = U[m.month % 3 == 0].copy(); U['q'] = pd.PeriodIndex(U.month, freq='M').asfreq('Q'); return U


def forecast(q, U, fd):
    R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); SH = pd.read_csv(H / 'shares.csv', parse_dates=['public']).sort_values('public')
    ytd = lambda names, c: U[U.maker.isin(names)].groupby('q')[c].sum(); Y, YP, J = ytd(OWN, 'ytd'), ytd(OWN, 'ytd_py'), ytd(JV, 'ytd')
    def step(X, k): return nan if k not in X.index or (k.quarter > 1 and k - 1 not in X.index) else float(X[k] - (X[k - 1] if k.quarter > 1 else 0))
    v = lambda k: float(R.value[k]) if k in R.index and R.release_date[k] <= fd else nan
    n, j, r1, n1, j1 = step(Y, q), step(J, q), v(q - 1), step(Y, q - 1), step(J, q - 1)
    if np.isnan(n1) and q.quarter == 1 and q - 3 in Y.index: r1 = (v(q - 1) + v(q - 2)) / 2; n1, j1 = [(X[q - 1] - X[q - 3]) / 2 for X in (Y, J)]
    s = SH[SH.public <= fd]; a = float(s.passenger.iloc[-1] / s.total.iloc[-1]) if len(s) else 1.
    f = dict(form=r1 * (a * n / n1 + 1 - a), F_all=r1 * n / n1, F_venture=r1 * (a * n / n1 + (1 - a) * j / j1), F_yearago=v(q - 4) * n / step(YP, q) * (v(q - 1) / step(Y, q - 1)) / (v(q - 5) / step(YP, q - 1)),
             S_last=v(q - 1), S_yearago=v(q - 4), S_growth=v(q - 4) * v(q - 1) / v(q - 5), S_avg2y=(v(q - 4) + v(q - 8)) / 2)
    return f, a, n, n1, step(YP, q), (s.public.iloc[-1] if len(s) else None)


def check():
    U = units(); P = pd.read_csv(H / 'periods.csv'); n = bad = 0
    for r in P.itertuples():
        f = forecast(pd.Period(r.quarter, freq='Q'), U, pd.Timestamp(r.notice))[0]
        for c in COLS: w = getattr(r, c); n += 1; bad += not (np.isnan(f[c]) and np.isnan(w) or abs(f[c] / w - 1) < 1e-5)
    print(f'{len(P)} quarters rebuilt, {n} values, {bad} differ')


def read(pdf):
    """Runs the study's own reader (read_units.py, unchanged) on this one notice in a scratch folder."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / 'data/monthly').mkdir(parents=True); shutil.copy(H / 'read_units.py', t); shutil.copy(pdf, t / 'data/monthly')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(t / 'read_units.py')], capture_output=True, text=True, encoding='utf-8'); f = t / 'data/units_rows.csv'
        return (pd.read_csv(f, dtype={'notice': str}) if r.returncode == 0 and f.stat().st_size > 5 else None), r.stdout + r.stderr[-300:]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('--check', action='store_true'); ap.add_argument('--ytd'); ap.add_argument('--rehearse'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter: ap.error('give a quarter')
    q = pd.Period(a.quarter, freq='Q'); m = q.asfreq('M', 'end'); today = dt.date.fromisoformat(a.rehearse) if a.rehearse else dt.date.today(); start = (q.end_time + pd.Timedelta(days=1)).date(); when = lambda x: dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M')
    if today < start: sys.exit(f'{q} has not ended; nothing saved')
    if not a.rehearse and OUT.exists() and any(r['quarter'] == str(q) for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{q} is already saved; nothing changed')
    def get(url, dest, **k):
        s, h, b = net.fetch(url, dest, **k)
        if s in (401, 403, 418, 429): sys.exit(f'refused by the server ({s}): stop, do not retry. Nothing saved')
        if s != 200 or not b: sys.exit(f'{url} answered {s}; nothing saved')
        return b
    if a.rehearse: b = (H / 'data/list_gac.json').read_bytes()
    else: b = get(f'{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=49316&documentType=-1&fromDate={start:%Y%m%d}&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', H / f'data/live/list_{today}.json', refresh=True)
    L = [x for x in json.loads(json.loads(b.decode('utf-8'))['result'] or '[]') or [] if start <= when(x).date() <= today]
    for x in L: x['t'] = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])).strip()
    print(len(L), 'titles since the quarter ended'); vol = re.compile('report on production and sales', re.I); show = lambda X: [f"{x['DATE_TIME']} {x['t'][:120]} {SITE}{x['FILE_LINK']}" for x in X]
    res = [x for x in L if re.search(r'quarterly report|(interim|annual|final) results announcement|(annual|interim) report\b', x['t'], re.I) and not re.search('date of|board meeting|briefing', x['t'], re.I) and when(x).date() > start + dt.timedelta(days=10)]
    if res: print('RESULTS ALREADY OUT:', *show(res), sep='\n  '); sys.exit('too late, nothing saved')
    al = [x for x in L if re.search(r'estimate|profit (alert|warning)|business update|supplemental|reply|inquiry', x['t'], re.I)]
    if al: print('OPEN AND JUDGE, does it print group revenue?', *show(al), sep='\n  ')
    N = sorted([x for x in L if vol.search(x['t']) and re.search(rf'\b{m.strftime("%B")},? ?{m.year}\b', x['t'], re.I) and x['FILE_LINK'].lower().endswith('.pdf')], key=when)
    if not N: sys.exit(f'the notice for {m.strftime("%B %Y")} is not out yet; nothing saved')
    if len(N) > 1: print('MORE THAN ONE NOTICE, the first is used:', *show(N), sep='\n  ')
    x = N[0]; d = when(x); f = H / f"data/monthly/{d:%Y%m%d}_{x['FILE_LINK'].rsplit('/', 1)[1]}"
    if pd.Period(d, freq='M') != m + 1: sys.exit(f'the notice is dated {d}, not in the month after the quarter: look before going on. Nothing saved')
    if a.rehearse and not f.exists(): sys.exit(f'rehearsal: {f.name} is not on disk')
    get(SITE + x['FILE_LINK'], f); print('notice:', *show([x])); how = 'read by script'; E, log = read(f)
    if a.ytd:
        t = {k: float(z) for k, z in (y.split('=') for y in a.ytd.split(','))}; assert set(t) <= set(OWN + JV) and {'GACMotor', 'Aion', 'Honda', 'Toyota'} <= set(t), 'names: see the top of this file'
        P = units(); P = P[P.q == q - 4].groupby('maker').ytd.sum(); E = pd.DataFrame([dict(notice=f'{d:%Y%m%d}', month=str(m), maker=k, ytd=z, ytd_py=float(P.get(k, 0))) for k, z in t.items()]); how = 'typed in from the notice'
    else:
        print(log.strip()); new = set(E.maker) - KNOWN if E is not None else set()
        if E is None or 'adds up' not in log or new or not {'GACMotor', 'Aion', 'Honda', 'Toyota'} <= set(E.maker): sys.exit(f'COULD NOT READ the notice cleanly: open data/monthly/{f.name} and use --ytd (top of this file). Nothing saved')
        if 'ODD' in log: print('ROWS NOT RECOGNISED (above): check that none is a car maker inside the group')
        if a.rehearse: S = pd.read_csv(H / 'data/units_rows.csv', dtype={'notice': str}); S = S[S.notice == f'{d:%Y%m%d}'].reset_index(drop=True); print('same as the tested rows:', np.array_equal(S[['ytd', 'ytd_py']], E[['ytd', 'ytd_py']]) and S.maker.equals(E.maker))
    fd = pd.Timestamp(d.date()); F, sh, n, n1, ny, src = forecast(q, units(E), fd); assert not any(np.isnan(list(F.values()))), F
    print(f'own-brand cars, quarter against last quarter {n / n1 - 1:+.1%}, against a year ago {n / ny - 1:+.1%}; cars are {sh:.1%} of revenue (results of {src.date()})')
    if not .4 < n / n1 < 2.5: sys.exit('the change in cars looks impossible: check the notice. Nothing saved')
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), notice_date=str(fd.date()), notice_time_hk=f'{d:%H:%M}', **{k: round(z, 1) for k, z in F.items()}, unit='RMB million', cars=how, alert_before=' ; '.join(z['t'][:80] for z in al), source=SITE + x['FILE_LINK'])
    if a.rehearse: return print('REHEARSAL, nothing saved:', row)
    first = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as g: w = csv.DictWriter(g, list(row)); first and w.writeheader(); w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
