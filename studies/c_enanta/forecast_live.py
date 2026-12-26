"""Live forecast of Enanta's royalty for October to December 2026 (US$ million), from AbbVie's Mavyret sales and the contract's steps. Frozen form: score.py.

  python forecast_live.py --check               rebuilds the scored test; must say "0 differ"
  python forecast_live.py 2026Q4 YYYY-MM-DD     asks AbbVie's news site once for the results release of that day, then saves the forecast, once
  python forecast_live.py 2026Q4 --rehearse     dry run with last quarter's sales repeated; nothing is asked or saved

MAIN = the contract sum, the tested form. S2 = the same x the recent ratio of real royalty to that sum (side version named before the test; the closest).
SALES_FLAT = what the contract gives if sales stay where Enanta's last royalty puts them (the hardest rival)."""
import datetime as dt, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, score as z, net
from text import body
Q = '2026Q4'; NAMES = dict(MAIN='MAIN', S2='S2', SALES_FLAT='A9', year_ago='A2', last_quarter='A1')


def rows(lines, name):                      # as in make_abbvie.py: the product's rows; first table = quarter, second = year to date
    out = []
    for i, l in enumerate(lines):
        if re.fullmatch(re.escape(name) + r'\s*(\([a-z]\)|\*+|[a-z])?', l.strip('| '), re.I):
            v = []
            for x in lines[i + 1:i + 30]:
                x = x.strip('| ')
                if not x: continue
                if re.search(r'[A-Za-z]{3}', x) or len(v) == 9: break
                v.append(x)
            out.append(v)
    return out


num = lambda s: float(s.replace(',', '').strip('()$ '))


def forecast(sales, year, day):
    z.AB[Q] = dict(quarter=Q, release_date=day, mavyret_q=sales, mavyret_ytd=year, viekira_q=None, viekira_ytd=None, mavyret_q_yearago=None)
    f = z.forecasts(Q); return {k: f[v] for k, v in NAMES.items()}


a = sys.argv[1:]
if a == ['--check']:
    qs = [q for q in z.QS if '2018Q3' <= q <= '2026Q3' and q in z.R and q in z.AB and q not in ('2019Q4', '2022Q4') and not 2020 <= int(q[:4]) <= 2023]
    F = {q: z.forecasts(q) for q in qs}; m = lambda k: 100 * sum(abs(F[q][k] / z.R[q] - 1) for q in qs) / len(qs)
    r = body(H / 'data/abbv_2025Q4.html'); t = rows(r, 'Mavyret')
    L.compare(dict(quarters=len(qs), MAIN=m('MAIN'), S2=m('S2'), A9=m('A9'), won=sum(abs(F[q]['MAIN'] - z.R[q]) < abs(F[q]['A9'] - z.R[q]) for q in qs), sales_2025Q4=num(t[0][2]), year_2025=num(t[1][2])),
              dict(quarters=16, MAIN=2.47, S2=.88, A9=10.73, won=14, sales_2025Q4=z.AB['2025Q4']['mavyret_q'], year_2025=z.AB['2025Q4']['mavyret_ytd']))
if len(a) != 2 or a[0] != Q: sys.exit(__doc__)
if a[1] == '--rehearse':
    s = z.AB['2026Q3']; print('REHEARSAL, sales repeated, nothing saved:', {k: round(v, 2) for k, v in forecast(s['mavyret_q'], s['mavyret_ytd'] + s['mavyret_q'], '2027-02-03').items()}); sys.exit()
d = dt.date.fromisoformat(a[1]); L.guard(H, Q, '2026-12-31', '2027-02-07', Q in z.R)
if not dt.date(2027, 1, 20) <= d <= dt.date.today(): sys.exit('the release date must be between 20 January 2027 and today')
f = H / 'data/live/abbv_2026Q4.html'
s, b = L.fetch(net, f'https://news.abbvie.com/{d}-AbbVie-Reports-Full-Year-and-Fourth-Quarter-2026-Financial-Results', f, refresh=False)
if s != 200: sys.exit(f'the release is not at the usual address (answer {s}); nothing saved')
t = rows(body(f), 'Mavyret')
if len(t) < 2: f.rename(f.with_suffix('.unread')); sys.exit('no Mavyret row for the quarter and the year; nothing saved')
q, y = num(t[0][2]), num(t[1][2]); print('Mavyret, worldwide, US$ million: quarter', q, ' year', y)
if abs(y - q - z.AB['2026Q3']['mavyret_ytd']) > 2: sys.exit(f"year less quarter should be about {z.AB['2026Q3']['mavyret_ytd']}: check the table by eye. Nothing saved")
v = forecast(q, y, d.isoformat()); L.save(H, dict(period=Q, abbvie_release=d.isoformat(), mavyret_sales=q, mavyret_year=y, **v), z.R['2025Q4'])
