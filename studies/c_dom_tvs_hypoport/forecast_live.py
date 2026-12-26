"""Forward test: saves a quarter's revenue forecast once the company's own notice for the quarter is out, before its results. Method: frozen_choices.json (main and side forms).

    python forecast_live.py --check                      # rebuilds the scored quarters from the saved files; must say "0 differ" twice
    python forecast_live.py 2026Q4 tvs                   # press list, new releases, ECB rates, then the forecast
    python forecast_live.py 2026Q4 dom                   # events page, one notice, then the forecast
    python forecast_live.py 2026Q4 tvs --december 330362,35605,130709,20318      # if December cannot be read: domestic two-wheelers (electric included), electric, two-wheeler exports, three-wheelers
    python forecast_live.py 2026Q4 dom --flats 1683      # if the notice cannot be read, or names flats handed to an investor (see frozen_choices.json: count them if the notice adds them to its total)
    python forecast_live.py 2026Q3 tvs --rehearse        # dry run on saved files: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. TVS in Rs crore, Dom in PLN million."""
import argparse, csv, datetime as dt, html, pathlib, re, sys, urllib.parse as up
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, pandas as pd
import net, read_dom, read_tvs, trio_score as T
OUT = H / 'live_forecasts.csv'; LIVE = H / 'data/live'; nan = np.nan; K = ['two_dom', 'ev', 'two_exp', 'three']; SIDES = ['F_units', 'F_nofx', 'F_noprice', 'F_lastflat', 'F_yago']
MON = 'January February March April May June July August September October November December'.split()


def table(p, dates):
    d = pd.read_csv(p, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); return d


def value(co):
    R = table(H / f'revenue_{co}.csv', ['report_date']); return R, lambda fd: lambda k: float(R.actual[k]) if k in R.index and R.report_date[k] <= fd else nan


def from_zip(p):
    e = pd.read_csv(p, compression='zip', na_values='N/A')[['Date', 'USD', 'INR']]; e = e[e.Date >= '2025-01-01'].melt('Date', var_name='CURRENCY', value_name='OBS_VALUE').rename(columns={'Date': 'TIME_PERIOD'}); c = p.with_suffix('.csv'); e.to_csv(c, index=False); return c


def fx(p):
    e = pd.read_csv(p).dropna(subset=['OBS_VALUE']).pivot(index='TIME_PERIOD', columns='CURRENCY', values='OBS_VALUE').dropna(); X = e.INR / e.USD; return X.groupby(pd.PeriodIndex(X.index, freq='Q')).mean(), pd.Timestamp(X.index[-1])


def tvs(p, fd, M, X):
    r = value('tvs')[1](fd); G = M.groupby(M.index.asfreq('Q')); U = G[K].sum()[G.size() == 3]; l, y, z = p - 1, p - 4, p - 5; c = lambda k: U.loc[k, ['two_dom', 'two_exp', 'three']].sum()
    def W(k, f=1.0): u = U.loc[k]; return (u.two_dom - u.ev) + 1.8 * u.ev + u.two_exp * f + 2.2 * u.three
    return dict(form=r(l) * W(p, X[p] / X[l]) / W(l), F_units=r(l) * c(p) / c(l), F_nofx=r(l) * W(p) / W(l), F_yago=r(y) * W(p, X[p] / X[y]) / W(y) * (r(l) / r(z)) / (W(l, X[l] / X[z]) / W(z)), **T.simple(r, p))


def dom(p, fd, flats):
    r = value('dom')[1](fd); n = pd.read_csv(H / 'data/hpi_pl_new.csv').dropna(subset=['OBS_VALUE']); N = pd.Series(n.OBS_VALUE.values, index=pd.PeriodIndex(n.TIME_PERIOD.str.replace('-', ''), freq='Q'))
    L = [p - i for i in (1, 2, 3, 4)]; h = lambda k: float(flats[k]); a = lambda k: r(k) / h(k); base = h(p) * sum(map(r, L)) / sum(map(h, L))
    return dict(form=base * N[p - 6] / np.mean([N[p - i] for i in (7, 8, 9, 10)]), F_noprice=base, F_lastflat=h(p) * a(p - 1), F_yago=h(p) * a(p - 4) * a(p - 1) / a(p - 5), **T.simple(r, p))


def units():
    M = pd.read_csv(H / 'tvs_units.csv'); M.index = pd.PeriodIndex(M.month, freq='M'); M['ev'] = M.ev.fillna(0); return M


def flats():
    D = table(H / 'dom_flats.csv', ['date']); return D


def check():
    M, D, X = units(), flats(), fx(H / 'data/ecb_inr_usd.csv')[0]
    for co in ('tvs', 'dom'):
        P = pd.read_csv(H / f'out_{co}/periods.csv'); bad = n = 0
        for r in P.itertuples():
            q = pd.Period(r.quarter, freq='Q'); fd = pd.Timestamp(r.forecast_date); f = tvs(q, fd, M, X) if co == 'tvs' else dom(q, fd, D.flats)
            for c, v in f.items(): n += 1; bad += not abs(v / getattr(r, c) - 1) < 1e-4
        print(f'{co}: {len(P)} quarters rebuilt, {n} values, {bad} differ')


def get(url, dest, refresh=False):
    s, h, b = net.fetch(url, dest, refresh=refresh)
    if s in (401, 403, 418, 429): sys.exit(f'refused by the server ({s}): stop, do not retry. Nothing saved')
    if s != 200: sys.exit(f'{url} answered {s}; nothing saved')
    return b


def hrefs(b): return list(dict.fromkeys(up.unquote(html.unescape(x)).strip() for x in re.findall(r'href="([^"]+)"', b.decode('utf-8', 'replace'))))


def month_of(t):
    """The month a TVS release is about: the first 'units in <Month> <year>'. Quarter totals never match."""
    m = re.search(r'units,? (?:sold )?in (?:the month of )?(' + '|'.join(MON) + r'),? (20\d\d)', t); return pd.Period(f'{m[2]}-{MON.index(m[1]) + 1:02d}', freq='M') if m else None


def read_month(p, M):
    """Counts of one release, or None. They must add up, and the year-ago figures must match the table."""
    t = read_tvs.text(p); day = read_tvs.date(t); m = month_of(t); quarter = lambda x: re.search(r'quarter|nine months|half year', x, re.I) and not re.search(r'units,? (?:sold )?in (?:the month of )?(?:' + '|'.join(MON) + ')', x)
    t = ' '.join(x for x in re.split(r'(?<=\d{2}\.)\s+(?=[A-Z])', t) if not quarter(x)); r = read_tvs.read(t); g = lambda k, i=0: (r.get(k) or (None, None))[i]
    v = [g(k) for k in K]; ok = m is not None and None not in v and g('two') and abs(v[0] + v[2] - g('two')) <= 3 and any(abs(g('two') + v[3] - n) <= 3 for n in read_tvs.nums(t)) and v[1] < .4 * v[0]      # electric scooters were at most a sixth of home sales so far
    if ok and m - 12 in M.index:
        d = {k: (g(k, 1), M[k][m - 12]) for k in K if g(k, 1) is not None and abs(g(k, 1) - M[k][m - 12]) > 3}
        if d: print(f'NOTE {m}: year-ago figures differ from the table (release, table):', d); ok = ok and all(abs(x / y - 1) < .1 for x, y in d.values() if y)      # far apart: a misread figure
    return m, day, dict(zip(K, v)) if ok else None


def live_tvs(q, a, today):
    M = units(); want = [q.asfreq('M', 'start') + i for i in range(3)]
    if a.rehearse: J = pd.read_csv(H / 'data/tvs_rows.csv'); files = [H / 'data/tvs' / f for f in J.file[J.month.isin(map(str, want))]]; M = M[~M.index.isin(want)]; X, last = fx(H / 'data/ecb_inr_usd.csv')
    else:
        page = get('https://www.tvsmotor.com/media/press-release', LIVE / f'tvs_press_{today}.html', True); old = set(hrefs((H / 'data/tvs_press.html').read_bytes()))
        new = [x for x in hrefs(page) if re.search('press-release/', x, re.I) and (x not in old or re.search(r'sales-growth-(october|november)-2026$', x)) and re.search(r'sales|units|growth|revenue|profit|ebitda|highest|q[1-4]', x, re.I)]
        if len(new) > 10: sys.exit(f'{len(new)} new releases, more than expected: look at the list first. Nothing saved')
        files = []
        for x in new: f = LIVE / (re.sub(r'[^A-Za-z0-9._-]+', '_', x.split('/')[-1])[-110:] + '.html'); get(up.quote(up.urljoin('https://www.tvsmotor.com/', x), safe=":/,;()[]=&?'"), f); files.append(f)
    got = {}
    for f in files:
        t = read_tvs.text(f); d = read_tvs.date(t)
        if not a.rehearse and re.search(r'crore', t, re.I) and re.search(r'revenue', t, re.I) and pd.notna(d) and d > q.end_time: sys.exit(f'RESULTS ALREADY OUT ({d.date()}, {f.name}): too late, nothing saved')
        if month_of(t) in want: m, d, v = read_month(f, M); got.setdefault(m, (d, v, f.name))
    if a.december and want[2] in got: got[want[2]] = (got[want[2]][0], dict(zip(K, map(float, a.december.split(',')))), got[want[2]][2])
    if want[2] not in got: sys.exit(f'the release for {want[2]} is not out yet (or its month could not be read). Files looked at: ' + ', '.join(f.name for f in files[-6:] if not a.rehearse) + '. Nothing saved')
    miss = [str(m) for m in want if m not in got or got[m][1] is None]
    if miss: sys.exit(f'COULD NOT READ {miss}: open {[got[m][2] for m in want if m in got]} in data/live. December can be typed with --december. Nothing saved')
    L = pd.DataFrame([dict(month=str(m), date=str(got[m][0].date()), **got[m][1], source=got[m][2]) for m in want]); L.index = want; print(L.to_string(index=False)); fd = got[want[2]][0]
    if not a.rehearse:
        get('https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip', LIVE / f'ecb_{today}.zip', True); X, last = fx(from_zip(LIVE / f'ecb_{today}.zip'))   # same daily rates; the bank's data server bars AI agents since December 2026
    if last < q.end_time.normalize() - pd.Timedelta(days=5): sys.exit(f'exchange rates end on {last.date()}; nothing saved')
    A = pd.concat([M[M.index < want[0]], L]); A[K] = A[K].astype(float); s = A.groupby(A.index.asfreq('Q'))[K].sum(); print('quarter / last quarter:', (s.loc[q] / s.loc[q - 1]).round(3).to_dict(), '| / a year ago:', (s.loc[q] / s.loc[q - 4]).round(3).to_dict())
    if not a.rehearse: L.to_csv(H / f'live_units_{q}.csv', index=False)
    return fd, tvs(q, fd, A, X), 'typed in from the release' if a.december else 'read by script'


def live_dom(q, a, today):
    D = flats(); F = D.flats[D.index < q].astype(float); note = r'wst.{0,2}pna.{1,3}informacja.{1,3}o.{1,3}wynikach'; tag = rf'({q.quarter} ?Q|Q ?{q.quarter}|{["I", "II", "III", "IV"][q.quarter - 1]} ?kw)[^0-9]{{0,12}}{q.year}'
    if a.rehearse: f = next((x for x in sorted((H / 'data/dom_notice').glob('*.pdf')) if re.search(tag, x.name.replace('_', ' '), re.I)), None); f or sys.exit('rehearsal: notice not on disk')
    else:
        page = get('https://inwestor.domd.pl/pl/wydarzenia-korporacyjne', LIVE / f'dom_events_{today}.html', True); old = set(hrefs((H / 'data/dom_events.html').read_bytes())); new = [x for x in hrefs(page) if x not in old and '/file/' in x]; print('new files on the events page:', new)
        if [x for x in new if re.search(rf'(roczn|skons|sprawozdanie).*{q.year}|{q.year}.*(roczn|skons|sprawozdanie)', x, re.I)]: sys.exit('RESULTS MAY ALREADY BE OUT, see the list above; nothing saved')
        N = [x for x in new if re.search(note, x, re.I) and re.search(tag, x.replace('_', ' '), re.I)]
        if not N: sys.exit(f'the notice for {q} is not out yet; nothing saved')
        f = LIVE / (re.sub(r'[^A-Za-z0-9._-]+', '_', N[0].split('/')[-1])[-110:]); get(up.quote(up.urljoin('https://inwestor.domd.pl/', N[0]), safe=":/,;()[]=&?'"), f)
    t = re.sub(r'\s+', ' ', read_dom.pdf(f)); m = re.search(r'PRZEKAZANIA(.*?)(OCENA|KOMENTARZ|„)', t); s = m[1] if m else ''; d = re.search(r'Warszawa,?\s*(\d{1,2}) (\w+) (20\d\d)', t); PL = 'stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia'.split()
    if not d: sys.exit(f'no date found in {f.name}; nothing saved')
    fd = pd.Timestamp(int(d[3]), PL.index(d[2].lower()) + 1, int(d[1])); num = lambda x: float(re.sub(r'\D', '', x)); print('notice', fd.date(), f.name, '\n', s[:1300])
    if not q.end_time < fd < q.end_time + pd.Timedelta(days=45): sys.exit('the date is not in the weeks after the quarter; nothing saved')
    if a.flats: n, how = a.flats, 'typed in from the notice'
    else:
        x = re.search(r'przekazała (?:klientom|nabywcom)?\s?(?:detalicznym )?(\d[\d ]*) lokal', s); how = 'read by script'
        if not x: sys.exit('COULD NOT READ the notice: use --flats. Nothing saved')
        n = num(x[1])
        if re.search(r'PRS|instytucj', s, re.I): sys.exit(f'the notice names flats handed to an investor: read the text above and use --flats ({n:.0f} were read for ordinary buyers). Nothing saved')
        if q.quarter > 1:
            c = [num(z) for z in re.findall(r'(\d[\d ]*) lokal', s)]; y = n + F[F.index.year == q.year].sum(); print(f'year to date should be {y:.0f}:', 'printed' if y in c else 'NOT PRINTED')
            if y not in c: sys.exit('the quarter does not add up with the year to date: check and use --flats. Nothing saved')
    F[q] = float(n); print(f'flats {n:.0f}; last quarter {F[q - 1]:.0f}; a year ago {F[q - 4]:.0f}'); return fd, dom(q, fd, F), how


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('company', nargs='?', choices=['tvs', 'dom']); ap.add_argument('--check', action='store_true'); ap.add_argument('--december'); ap.add_argument('--flats', type=float); ap.add_argument('--rehearse', action='store_true'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter or not a.company: ap.error('give a quarter and a company')
    co, q, today = a.company, pd.Period(a.quarter, freq='Q'), dt.date.today()
    if not a.rehearse:
        if today <= q.end_time.date(): sys.exit(f'{q} has not ended; nothing saved')
        if q in value(co)[0].index: sys.exit(f'{q} is already in the reported figures; nothing saved')
        if OUT.exists() and any(r['quarter'] == str(q) and r['company'] == co for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{co} {q} is already saved; nothing changed')
        LIVE.mkdir(parents=True, exist_ok=True)
    fd, F, how = (live_tvs if co == 'tvs' else live_dom)(q, a, today); assert not any(np.isnan(v) for v in F.values()), F
    if a.rehearse: return print('REHEARSAL, nothing saved:', {k: round(float(v), 2) for k, v in F.items()})
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), company=co, notice_date=str(fd.date()), **{k: round(float(F[k]), 2) if k in F else '' for k in ['form'] + T.S + SIDES}, unit='Rs crore' if co == 'tvs' else 'PLN million', volumes=how); first = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as g: w = csv.DictWriter(g, list(row)); first and w.writeheader(); w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
