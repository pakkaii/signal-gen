"""Live forecast of CJ CGV's revenue in Korea for October to December 2026 (hundred million won), from the Korean Film Council's box office (KOBIS). Frozen form: score.py.
KOBIS pages are used with permission reported by the owner, 26 December 2026. They stay in data/.

  python forecast_live.py --check       rebuilds the scored test and one saved page; must say "0 differ"
  python forecast_live.py --fetch       asks KOBIS three times: takings by month for 2026 and 2025, and the chain table of 25 and 26 December
  python forecast_live.py 2026Q4        saves the forecast, once

MAIN = a year ago x growth in national takings x growth in CGV's share of showings (the tested form).
SIMPLE = a year ago x (1/3 + 2/3 x growth in takings) x last quarter's gap (N11, named beforehand as a rival; the closest in the test).
NO_BOX_OFFICE = half a year ago, half the average of last quarter and a year ago x latest growth (the hardest fair rival, found by the reviewer)."""
import datetime as dt, html, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z
Q = '2026Q4'; LIVE = H / 'data/live'; B = 'https://www.kobis.or.kr/kobis/business/stat/'; n = lambda s: int(s.replace(',', ''))
PAGES = {'month_2026.html': B + 'them/findMonthlyTotalList.do?loadVal=0&searchType=search&selectYear=2026', 'month_2025.html': B + 'them/findMonthlyTotalList.do?loadVal=0&searchType=search&selectYear=2025',
         'chain_2026-12-26.html': B + 'boxs/findDailyMultichainList.do?loadEnd=0&dmlMode=search&startDate=2026-12-25&endDate=2026-12-26'}


def cells(t): return [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', ' ', c))).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', t, re.S)]


def months(t):                                # as in make_signal.py: last two columns = all films, won and tickets
    o = {}
    for r in re.findall(r'<tr.*?</tr>', t, re.S):
        c = cells(r)
        if c and re.fullmatch(r'20\d\d-\d\d', c[0]): o[c[0]] = (float(n(c[13])), float(n(c[14])))
    return o


def chain(t):                                 # CGV's own sites, all CGV sites, all sites: showings by day
    o = {}
    for m in re.finditer(r'<h4>(\d{4})년 (\d\d)월 (\d\d)일', t):
        b = t[m.end():]; e = re.search(r'</table>', b); R = [cells(r) for r in re.findall(r'<tr.*?</tr>', b[:e.start()] if e else '', re.S)]; i = next((k for k, c in enumerate(R) if 'CGV' in c), None)
        if i is None: continue
        own, fr, tot = n(R[i][R[i].index('직영') + 2]), n(R[i + 1][2]), n(R[i + 2][2]); al = n(next(c for c in R[i:] if c and c[0] == '전체')[2])
        if own + fr != tot: sys.exit(f'{m.groups()}: own and franchise sites do not add up; nothing saved')
        o['-'.join(m.groups())] = (float(own), float(tot), float(al))
    return o


def forecast(q):
    f = z.forecasts(q); return dict(MAIN=f['MAIN'], SIMPLE=f['N11'], TAKINGS_THIRD=f['N5'], NO_BOX_OFFICE=(f['A2'] + f['A6']) / 2, half_half=f['A5'], year_ago=f['A2'], last_quarter=f['A1'])


a = sys.argv[1:]
if a == ['--check']:
    qs = [q for q in z.QS if q in z.R and z.back(q, 4) in z.R and not 2020 <= int(q[:4]) <= 2023 and z.RR[q]['target'] == 'yes']; F = {q: forecast(q) for q in qs}
    m = lambda k: 100 * sum(abs(F[q][k] / z.R[q] - 1) for q in qs) / len(qs); w = lambda k: sum(abs(F[q]['MAIN'] - z.R[q]) < abs(F[q][k] - z.R[q]) for q in qs); M = months((H / 'data/month/2025.html').read_text('utf-8')); C = chain((H / 'data/chain/2026-09-26.html').read_text('utf-8'))
    L.compare(dict(quarters=len(qs), MAIN=m('MAIN'), SIMPLE=m('SIMPLE'), rival_named=m('half_half'), rival_review=m('NO_BOX_OFFICE'), won_named=w('half_half'), won_review=w('NO_BOX_OFFICE'), months_read=sum(M[k] == z.W[k] for k in M), chain_read=C['2026-09-26'][0]),
              dict(quarters=22, MAIN=5.6, SIMPLE=3.4, rival_named=9.30, rival_review=8.5, won_named=17, won_review=12, months_read=12, chain_read=z.DAY['2026-09'][-1][0]), .06)
if a == ['--fetch']:
    if dt.date.today() < dt.date(2027, 1, 2): sys.exit('December 2026 is not over; nothing asked')
    for f, u in PAGES.items():
        s, b = L.fetch(net, u, LIVE / f)
        if s != 200: sys.exit(f'{f}: answer {s}; nothing saved, try tomorrow')
        print(f, len(b), 'bytes')
    sys.exit()
if a != [Q]: sys.exit(__doc__)
L.guard(H, Q, '2026-12-31', '2027-02-01', Q in z.R)
if not all((LIVE / f).exists() for f in PAGES): sys.exit('run --fetch first; nothing saved')
if dt.datetime.fromtimestamp((LIVE / 'month_2026.html').stat().st_mtime).date() < dt.date(2027, 1, 2): sys.exit('the 2026 page was saved before 2 January; run --fetch again; nothing saved')
M = {**months((LIVE / 'month_2025.html').read_text('utf-8')), **months((LIVE / 'month_2026.html').read_text('utf-8'))}
if not all(M.get(f'{y}-{m:02d}', (0,))[0] > 0 for y in (2025, 2026) for m in range(1, 13)): sys.exit('a month is missing or empty; nothing saved')
for k in M:
    if k < '2026-12' and k in z.W and abs(M[k][0] / z.W[k][0] - 1) > .01: print(f'NOTE: takings of {k} changed by {M[k][0] / z.W[k][0] - 1:+.1%} since the test')
z.W.update(M); D = {}
for f in sorted((H / 'data/chain').glob('2026-1*.html')) + [LIVE / 'chain_2026-12-26.html']: D.update({k: v for k, v in chain(f.read_text('utf-8')).items() if '2026-10' <= k[:7] <= '2026-12'})
for m in z.qm(Q): z.DAY[m] = [v for k, v in sorted(D.items()) if k[:7] == m]
print('sampled days a month:', {m: len(z.DAY[m]) for m in z.qm(Q)})
if any(len(z.DAY[m]) < 6 for m in z.qm(Q)): sys.exit('too few sampled days; nothing saved')
g = {m: M[m][0] / M[m.replace('2026', '2025')][0] - 1 for m in z.qm(Q)}; print('takings against a year ago:', {k: f'{v:+.1%}' for k, v in g.items()}, 'quarter', f"{z.won(Q) / z.won('2025Q4') - 1:+.1%}")
L.save(H, dict(period=Q, **forecast(Q)), z.R['2025Q4'], .5, 1.6)
