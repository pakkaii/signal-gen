"""Live forecast of Airports of Thailand's passenger service charge revenue, October to December 2026 (million baht). Rules: forward_test.json.

  python forecast_live.py --check       reproduces the past scores of the forms used here (no web request)
  python forecast_live.py --early       prints an early look: December assumed to grow like October and November. Never saved
  python forecast_live.py 2026Q4        reads dashboard.csv, which must hold 2026-10, 2026-11 and 2026-12, and saves one row in live_forecasts.csv, once

dashboard.csv is typed by hand from the company's public traffic dashboard (Grand Total and Departure columns, International and Domestic apart).
S2 = the same quarter a year ago x the same signal (the form under test). DEP = the same on departing passengers alone (named after the scores; its own count). M = the main formula. HALFWAY, INTL_YEAR_AGO, R7b, R6 = the simple forecasts to beat."""
import csv, datetime as dt, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import score as s
P, A, B = dt.date(2026, 12, 31), dt.date(2026, 9, 30), dt.date(2025, 12, 31)
rd = lambda n: list(csv.DictReader(open(H / n, encoding='utf-8')))

def forms(p, a, b, i, o):
    t = i + o; r7b = s.R[a] * t / s.T[a] * s.mixcharge(p, a); r6 = s.R[b] * t / s.T[b] * s.mixcharge(p, b)
    return dict(S2=s.R[b] * s.C(p, i, o) / s.C(b), M=s.R[a] * s.C(p, i, o) / s.C(a), HALFWAY=(r7b + r6) / 2,
                INTL_YEAR_AGO=s.R[b] * i / s.I[b] * s.avg(s.INTL, p) / s.avg(s.INTL, b), R7b=r7b, R6=r6)

def check():
    T = []
    for p in sorted(s.R):   # the counted quarters of score.py
        if p < dt.date(2013, 12, 31) or 2020 <= p.year <= 2023 or p not in s.pax or not s.pax[p]['forecast_date']: continue
        a, b = s.pe(p, 1), s.pe(p, 4); fd = dt.date.fromisoformat(s.pax[p]['forecast_date'])
        if s.forecasts(p)['M'] is None or (dt.date.fromisoformat(s.psc[p]['results_date']) - fd).days < 5 or dt.date.fromisoformat(s.psc[a]['results_date']) >= fd: continue
        T.append((p, forms(p, a, b, s.I[p], s.O[p])))
    want, bad = dict(S2=1.09, M=2.40, HALFWAY=2.38, INTL_YEAR_AGO=1.35, R7b=3.05, R6=3.19), 0
    for k, w in want.items():
        v = 100 * sum(abs(f[k] / s.R[p] - 1) for p, f in T) / len(T); ok = f'{v:.2f}' == f'{w:.2f}'; bad += not ok
        print(f'{k:14} {v:.2f}%', '' if ok else f'DIFFERS from {w:.2f}')
    print(len(T), 'quarters,', bad, 'differ'); sys.exit(1 if bad or len(T) != 35 else 0)

def departures(i, o):   # second form under forward test: departing passengers only, transfers left out
    d = {r['period']: r for r in rd('dashboard.csv')}['2025Q4']
    return s.R[B] * s.C(P, 2 * i, 2 * o) / s.C(B, 2 * float(d['intl_departing']), 2 * float(d['dom_departing']))

K = ['intl_all', 'dom_all', 'intl_departing', 'dom_departing']
def main(q):
    rows = {r['period']: r for r in rd('dashboard.csv')}; have = [m for m in ('2026-10', '2026-11', '2026-12') if m in rows]
    x = {k: sum(float(rows[m][k]) for m in have) for k in K}
    if q == '--early':
        if len(have) != 2: sys.exit('the early look is only for October and November')
        g = dict(intl_all=1 - .0272, dom_all=1 - .0589); y = {k: float(rows['2025Q4'][k]) * g[k] for k in g}   # growth of the two months as the dashboard prints it
        print('EARLY LOOK, December assumed; not saved:', {k: round(v) for k, v in forms(P, A, B, y['intl_all'], y['dom_all']).items()}); return
    if q != '2026Q4': sys.exit('this script is for 2026Q4 only')
    out = H / 'live_forecasts.csv'
    if out.exists() and any(r['quarter'] == q for r in rd(out.name)): sys.exit(f'{q} already saved; not overwritten')
    if P in s.R: sys.exit('the result is already in psc.csv: too late, nothing saved')
    if dt.date.today() > dt.date(2027, 2, 7): sys.exit('fewer than 5 days before the results: nothing saved')
    if len(have) != 3: sys.exit(f'not complete yet: only {have}; nothing saved')
    if dt.date.fromisoformat(rows['2026-12']['dashboard_last_updated']) < P: sys.exit('the December row was updated before December ended: nothing saved')
    for k in K:
        z = float(rows['2026-12'][k]) / (x[k] / 3)
        if not .8 < z < 1.3: sys.exit(f'{k} for December looks wrong ({z:.2f} of the monthly average): check the typing; nothing saved')
    row = {'run_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), 'quarter': q, 'dashboard_last_updated': rows['2026-12']['dashboard_last_updated'], **{k: int(v) for k, v in x.items()},
           **{k: round(v, 1) for k, v in forms(P, A, B, x['intl_all'], x['dom_all']).items()}, 'DEP': round(departures(x['intl_departing'], x['dom_departing']), 1), 'last_quarter': s.R[A], 'year_ago': s.R[B]}
    first = not out.exists()
    with open(out, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(row)); first and w.writeheader(); w.writerow(row)
    for k, v in row.items(): print(f'{k:24} {v}')
    print('SAVED to', out.name)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--check']: check()
    elif len(a) == 1: main(a[0])
    else: sys.exit(__doc__)
