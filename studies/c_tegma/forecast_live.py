"""Live forecast of Tegma's vehicle logistics revenue for October to December 2026 (R$ thousand), from Brazil's counts of cars sold and exported. Frozen form: score.py.

  python forecast_live.py --check       rebuilds the scored test; must say "0 differ"
  python forecast_live.py --fetch       downloads three monthly counts from the central bank's open data service
  python forecast_live.py 2026Q4        saves the forecast, once, if December is in all three counts

MAIN = a year ago x growth in cars x latest growth in revenue per car (the tested form). SIMPLE = last quarter x change in cars (the plainest form).
GROWTH_DIESEL = a year ago x latest growth, with a step for diesel prices (the hardest rival); diesel comes from the fuel regulator's file kept in ../c_vibra."""
import csv, datetime as dt, json, pathlib, sys
import openpyxl
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z
Q = '2026Q4'; LIVE = H / 'data/live'; CODES = (7384, 7385, 1380); A13, B3 = 'A13 A3 with diesel', 'B3 last quarter x change in cars'


def forecast(q):
    m, A, B, S, an, x = z.forecasts(q); return dict(MAIN=m, SIMPLE=B[B3], GROWTH_DIESEL=A[A13], growth=A['A3 year ago x latest growth'], year_ago=A['A2 year ago'], last_quarter=A['A1 last quarter'])


a = sys.argv[1:]
if a == ['--check']:
    qs = [q for q in z.qs if '2013Q2' <= q <= '2026Q3' and not '2020' <= q[:4] <= '2023']; F = {q: forecast(q) for q in qs}; m = lambda k: 100 * sum(abs(F[q][k] / z.R[q] - 1) for q in qs) / len(qs)
    L.compare(dict(quarters=len(qs), MAIN=m('MAIN'), SIMPLE=m('SIMPLE'), hardest_rival=m('GROWTH_DIESEL'), won=sum(abs(F[q]['MAIN'] - z.R[q]) < abs(F[q]['GROWTH_DIESEL'] - z.R[q]) for q in qs)),
              dict(quarters=38, MAIN=5.65, SIMPLE=6.0, hardest_rival=8.51, won=27), .05)
if a == ['--fetch']:
    for c in CODES:
        s, b = L.fetch(net, f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{c}/dados?formato=json&dataInicial=01/01/2024&dataFinal=31/12/2026', LIVE / f'sgs_{c}.json')
        if s != 200 or b[:1] != b'[': (LIVE / f'sgs_{c}.json').unlink(missing_ok=True); sys.exit(f'series {c}: no usable answer ({s}); try tomorrow')
        print(c, 'newest month', json.loads(b)[-1]['data'][3:])
    sys.exit()
if a != [Q]: sys.exit(__doc__)
L.guard(H, Q, '2026-12-31', '2027-03-05', Q in z.R)
if not all((LIVE / f'sgs_{c}.json').exists() for c in CODES): sys.exit('run --fetch first; nothing saved')
S = [{r['data'][6:] + '-' + r['data'][3:5]: float(r['valor']) for r in json.loads((LIVE / f'sgs_{c}.json').read_text())} for c in CODES]
if not all('2026-12' in s for s in S): sys.exit('December is not in all three counts yet; nothing saved')
for m in sorted(S[0]):
    if not all(m in s for s in S): continue
    new = tuple(s[m] for s in S)
    if m in z.CM and abs(sum(new) / sum(z.CM[m]) - 1) > .005: print('NOTE: month revised by more than half a percent:', m, sum(z.CM[m]), '->', sum(new))
    z.CM[m] = new; z.MK.setdefault(m, sum(new))      # the scorer also works out a side version from Tegma's own market table, which stops in September; it is not used here
for f in sorted(H.parent.glob('c_vibra/data/live/*/mensal_brasil.xlsx')):
    w = openpyxl.load_workbook(f, data_only=True).worksheets[0]
    for r in w.iter_rows(min_row=18, values_only=True):
        if r[1] == 'OLEO DIESEL' and r[4]: z.DM[r[0].strftime('%Y-%m')] = float(r[4])
d = [m for m in z.months(Q) if m in z.DM]; print('diesel months in hand:', d)
if '2026-12' not in d: print("NOTE: December's diesel price is missing; the rival uses the months in hand, as in the test")
print('cars, this quarter over a year ago:', f"{z.C(Q) / z.C('2025Q4') - 1:+.1%}", ' over last quarter:', f"{z.C(Q) / z.C('2026Q3') - 1:+.1%}")
L.save(H, dict(period=Q, **forecast(Q)), z.R['2025Q4'])
