"""Forward test: saves COSCO SHIPPING Holdings' quarterly revenue forecast once its subsidiary OOIL's own quarterly update is out, before the parent's results. Method: frozen_choices.json; nothing is fitted.
HKEXnews is read with the exchange's permission as reported by the project owner (21 December 2026).

    python forecast_live.py --check                               # rebuilds the 44 scored quarters from the saved files; must say "0 differ"
    python forecast_live.py 2026Q4                                # two HKEXnews title searches, one notice, the ECB rate file, then the forecast
    python forecast_live.py 2026Q4 --rev 3284779                  # if the notice cannot be read: OOCL's total liner revenue for the QUARTER in US$ thousand, typed from it
    python forecast_live.py 2026Q3 --rehearse 2026-10-12          # dry run on saved files as if on that day: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. RMB million. OOCL's revenue is not written there (exchange terms)."""
import argparse, csv, datetime as dt, html, io, json, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import numpy as np, pandas as pd
import net
OUT = H / 'live_forecasts.csv'; nan = np.nan; SITE = 'https://www1.hkexnews.hk'; ECB = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip'; Q = pd.Period; BULK, JOIN = Q('2016Q2'), Q('2018Q3')
COLS = ['share', 'form', 'F_all', 'F_addup', 'F_yearago', 'S_last', 'S_yearago', 'S_growth']


def rates(z):
    X = pd.read_csv(io.BytesIO(zipfile.ZipFile(z).open('eurofxref-hist.csv').read()), parse_dates=['Date']).set_index('Date').sort_index(); f = (X.CNY / X.USD).dropna(); return f.groupby(f.index.to_period('Q')).mean(), f.index.max()


def notices(extra=None):
    N = pd.read_csv(H / 'ooil_quarters.csv', parse_dates=['date'])
    if extra is not None: N = pd.concat([N[~N.quarter.isin(extra.quarter)], extra])
    N.index = pd.PeriodIndex(N.quarter, freq='Q'); return N


def forecast(q, N, FX, fd):
    """The same sums as score.py, for one quarter."""
    R = pd.read_csv(H / 'revenue_amended.csv', parse_dates=['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); SH = pd.read_csv(H / 'shares.csv', parse_dates=['public']).sort_values('public')
    O = N.rev / 1e3 * FX.reindex(N.index); oy = N.rev_yearago[q] / 1e3 * FX[q - 4] if q - 4 in FX.index else nan
    def v(k):
        if k not in R.index or R.release_date[k] > fd or (q > BULK and k < BULK): return nan
        return float(R.value[k]) + (float(O[k]) if k < JOIN <= q else 0)
    s = SH[SH.public <= fd]; a = float(s.container.iloc[-1] / s.total.iloc[-1]); g = O[q] / O[q - 1]; r1, r4, r5 = v(q - 1), v(q - 4), v(q - 5)
    f = dict(share=a, form=r1 * (a * g + 1 - a), F_all=r1 * g, F_addup=r1 + O[q] - O[q - 1] if q > JOIN else nan, F_yearago=r4 * O[q] / oy * (r1 / O[q - 1]) / (r5 / O[q - 5]) if r5 == r5 and q - 5 in O.index else nan,
             S_last=r1, S_yearago=r4 if r4 == r4 else r1, S_growth=r4 * r1 / r5 if r4 == r4 and r5 == r5 else r1)
    return f, g, O[q] / oy, s.public.iloc[-1]


def check():
    N = notices(); FX = rates(next(H.glob('data/eurofxref-hist*.zip')))[0]; P = pd.read_csv(H / 'periods_amended_public.csv'); n = bad = 0
    for r in P.itertuples():
        f = forecast(Q(r.quarter, freq='Q'), N, FX, pd.Timestamp(r.notice))[0]
        for c in COLS: w = getattr(r, c); n += 1; bad += not (np.isnan(f[c]) and np.isnan(w) or abs(f[c] / w - 1) < 1e-5)
    print(f'{len(P)} quarters rebuilt, {n} values, {bad} differ')


def read(pdf, x, d):
    """Runs the study's own reader (read_ooil.py, unchanged) on this one notice in a scratch folder. Clean only if it lists no problem."""
    import logging, pdfplumber
    logging.disable(logging.WARNING)
    with pdfplumber.open(pdf) as p: text = '\n'.join(f'#### page {i}\n' + (g.extract_text() or '[no text]') for i, g in enumerate(p.pages, 1))
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / 'data/ooil').mkdir(parents=True); (t / 'data/txt').mkdir(); shutil.copy(H / 'read_ooil.py', t); shutil.copy(pdf, t / 'data/ooil'); (t / f'data/txt/ooil_{pdf.stem}.txt').write_text(text, encoding='utf-8')
        with open(t / 'documents.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerow(['ooil', f'{d:%Y-%m-%d}', f'{d:%H:%M}', x['t'], x['FILE_LINK'], f'ooil/{pdf.name}'])
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(t / 'read_ooil.py')], capture_output=True, text=True, encoding='utf-8'); f = t / 'ooil_quarters.csv'
        E = pd.read_csv(f, parse_dates=['date']) if r.returncode == 0 and f.exists() else None; clean = E is not None and len(E) == 1 and r.stdout.strip().endswith('problems:') and E[['rev', 'rev_yearago']].notna().all().all()
        return (E if clean else None), r.stdout + r.stderr[-300:]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('--check', action='store_true'); ap.add_argument('--rev', type=float); ap.add_argument('--rehearse'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter: ap.error('give a quarter')
    q = Q(a.quarter, freq='Q'); today = dt.date.fromisoformat(a.rehearse) if a.rehearse else dt.date.today(); start = (q.end_time + pd.Timedelta(days=1)).date(); when = lambda x: dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M')
    if today < start: sys.exit(f'{q} has not ended; nothing saved')
    if not a.rehearse and OUT.exists() and any(r['quarter'] == str(q) for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{q} is already saved; nothing changed')
    def get(url, dest, **k):
        s, h, b = net.fetch(url, dest, **k)
        if s in (401, 403, 418, 429): sys.exit(f'refused by the server ({s}): stop, do not retry. Nothing saved')
        if s != 200 or not b: sys.exit(f'{url} answered {s}; nothing saved')
        return b
    def titles(who, i):
        if a.rehearse: b = (H / f'data/list_{who}.json').read_bytes()
        else: b = get(f'{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate={start:%Y%m%d}&toDate={today:%Y%m%d}&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', H / f'data/live/list_{who}_{today}.json', refresh=True)
        L = [x for x in json.loads(json.loads(b.decode('utf-8'))['result'] or '[]') or [] if start <= when(x).date() <= today]
        for x in L: x['t'] = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])).strip()
        print(who, len(L), 'titles since the quarter ended'); return L
    show = lambda X: [f"{x['DATE_TIME']} {x['t'][:120]} {SITE}{x['FILE_LINK']}" for x in X]; word = ('first', 'second', 'third', 'fourth')[q.quarter - 1]
    N = sorted([x for x in titles('ooil', 558) if re.search('quarterly operational update', x['t'], re.I) and re.search(rf'\b{word} quarter ended\b.*\b{q.year}\b', x['t'], re.I) and x['FILE_LINK'].lower().endswith('.pdf')], key=when)
    if not N: sys.exit(f"OOIL's update for the {word} quarter of {q.year} is not out yet; nothing saved")
    L = titles('parent', 9217); res = [x for x in L if re.search(r'(first|third) quarterly report|annual results for the year|announcement of 20.. interim results|(annual|interim) results announcement|preliminary results', x['t'], re.I) and not re.search('date of|board meeting|briefing', x['t'], re.I)]
    if res: print('RESULTS ALREADY OUT:', *show(res), sep='\n  '); sys.exit('too late, nothing saved')
    al = [x for x in L if re.search(r'estimate|profit (alert|warning)|expected year-on-year|business update|supplemental|reply|inquiry', x['t'], re.I)]
    if al: print('OPEN AND JUDGE, does it print group revenue?', *show(al), sep='\n  ')
    if len(N) > 1: print('MORE THAN ONE NOTICE, the first is used:', *show(N), sep='\n  ')
    x = N[0]; d = when(x); f = H / f"data/ooil/{d:%Y%m%d}_{x['FILE_LINK'].rsplit('/', 1)[1]}"
    if a.rehearse and not f.exists(): sys.exit(f'rehearsal: {f.name} is not on disk')
    get(SITE + x['FILE_LINK'], f); print('notice:', *show([x])); how = 'read by script'; old = notices(); E, log = read(f, x, d)
    if a.rev: E = pd.DataFrame([dict(quarter=str(q), date=pd.Timestamp(d.date()), rev=a.rev, rev_yearago=float(old.rev[q - 4]))]); how = 'typed in from the notice'
    else:
        print(log.strip())
        if E is None or E.quarter[0] != str(q): sys.exit(f'COULD NOT READ the notice cleanly: open data/ooil/{f.name} and use --rev (top of this file). Nothing saved')
        if E.rev_yearago[0] != old.rev[q - 4]: print('NOTE: the notice changed the year-ago figure; this does not enter the main forecast')
        if a.rehearse: print('same as the tested row:', E.rev[0] == old.rev[q] and E.rev_yearago[0] == old.rev_yearago[q])
    z = next(H.glob('data/eurofxref-hist*.zip')) if a.rehearse else H / f'data/live/eurofxref-hist-{today}.zip'
    if not a.rehearse: get(ECB, z)
    FX, last = rates(z)
    if last.date() < start: sys.exit(f'the exchange rate file stops on {last.date()}, inside the quarter; nothing saved')
    fd = pd.Timestamp(d.date()); F, g, gy, src = forecast(q, notices(E), FX, fd); assert not any(np.isnan(list(F.values()))), F
    print(f"OOCL revenue in yuan, quarter against last quarter {g - 1:+.1%}, against a year ago {gy - 1:+.1%}; container shipping is {F['share']:.1%} of the parent's sales (results of {src.date()})")
    if not .4 < g < 2.5: sys.exit('the change in revenue looks impossible: check the notice. Nothing saved')
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), notice_date=str(fd.date()), notice_time_hk=f'{d:%H:%M}', **{k: round(v, 4 if k == 'share' else 1) for k, v in F.items()}, unit='RMB million', oocl=how, alert_before=' ; '.join(y['t'][:80] for y in al), source=SITE + x['FILE_LINK'])
    if a.rehearse: return print('REHEARSAL, nothing saved:', row)
    first = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as h: w = csv.DictWriter(h, list(row)); first and w.writeheader(); w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
