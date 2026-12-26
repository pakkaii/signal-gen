"""Live forecast of Eternit's export tonnes, October to December 2026. Frozen form: customs kilos of the three months, in tonnes (frozen_choices.json).

  python forecast_live.py --check     reproduces the scored test from figures.csv and customs.csv (no web request)
  python forecast_live.py --fetch     asks Brazil's trade service twice: which month is newest, and the 2026 months of code 2524; keeps the answers in data/live/<day>/
  python forecast_live.py 2026Q4      works out the forecast from the newest kept answers and saves one row in live_forecasts.csv, once

Unit: thousand tonnes. MAIN decides. GAP was named after the test and before any October to December 2026 result: it starts its own count here."""
import csv, datetime as dt, json, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; LIVE = H / 'data' / 'live'; API = 'https://api-comexstat.mdic.gov.br'
rd = lambda n: list(csv.DictReader(open(H / n, encoding='utf-8')))
F = {r['quarter']: float(r['tonnes_k']) for r in rd('figures.csv') if r['tonnes_k']}
C = {r['month']: float(r['kg']) / 1e6 for r in rd('customs.csv')}
QS = [f'{y}Q{q}' for y in range(2011, 2028) for q in range(1, 5)]
back = lambda q, n: QS[QS.index(q) - n]
months = lambda q: [f'{q[:4]}-{m:02d}' for m in range(3 * int(q[5]) - 2, 3 * int(q[5]) + 1)]
total = lambda q, C: sum(C.get(m, 0) for m in months(q))


def forecast(q, C):
    b = [back(q, i) for i in range(6)]; f = lambda i: F[b[i]]; m = months(q)
    return dict(MAIN=total(q, C), GAP=total(q, C) + f(1) - total(b[1], C),
                S2_four_ratio=total(q, C) * sum(f(i) for i in range(1, 5)) / sum(total(b[i], C) for i in range(1, 5)),
                S3_half_month_later=.5 * C.get(months(b[1])[2], 0) + C.get(m[0], 0) + C.get(m[1], 0) + .5 * C.get(m[2], 0),
                half_half=(f(1) + f(4)) / 2, growth=f(4) * f(1) / f(5), last_quarter=f(1), year_ago=f(4), last_four=sum(f(i) for i in range(1, 5)) / 4, budget_45=45.0)


def check():
    cq = [q for q in QS if q in F and (('2015' <= q < '2019') or q > '2024')]; T = {q: forecast(q, C) for q in cq}
    avg = lambda k: sum(abs(T[q][k] / F[q] - 1) for q in cq) / len(cq) * 100
    won = lambda k: sum(abs(T[q]['MAIN'] - F[q]) < abs(T[q][k] - F[q]) for q in cq)
    # what out_first.txt printed: miss, and in how many of 27 ours was closer
    want = {'MAIN': (9.06, None), 'S2_four_ratio': (9.86, 21), 'S3_half_month_later': (8.90, 12), 'half_half': (18.16, 17), 'growth': (18.42, 17), 'last_quarter': (20.48, 20), 'year_ago': (21.99, 18), 'last_four': (20.07, 17)}
    bad = len(cq) != 27
    for k, (m, w) in want.items():
        ok = round(avg(k), 2) == m and w in (None, won(k)); bad += not ok; print(f'{k:20} {avg(k):6.2f}%  {won(k)} of {len(cq)}', '' if ok else 'DIFFERS')
    print(f'{len(cq)} quarters, {int(bad)} differ'); sys.exit(1 if bad else 0)


def ask(url, body, dest):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={'User-Agent': 'research-script/1.0', 'Content-Type': 'application/json'})
    try: b = urllib.request.urlopen(r, timeout=90).read(); st = 200
    except urllib.error.HTTPError as e: b, st = b'', e.code
    except Exception as e: b, st = b'', type(e).__name__
    with open(H / 'requests_log.csv', 'a', encoding='utf-8', newline='') as f:
        csv.writer(f).writerow([dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), url.split('/')[2], 'POST' if body else 'GET', url, st, len(b), '', dest.relative_to(H).as_posix() if b else ''])
    if st in (401, 403, 418, 429): sys.exit(f'refused by the server ({st}); nothing saved. Do not try again.')
    if st != 200: sys.exit(f'no usable answer ({st}); nothing saved, try tomorrow')
    j = json.loads(b); dest.write_bytes(b); return j


def fetch():
    d = LIVE / dt.date.today().isoformat(); d.mkdir(parents=True, exist_ok=True)
    if (d / '2524_2026.json').exists(): sys.exit('already fetched today')
    print('newest month in the service:', ask(API + '/general/dates/updated', None, d / 'updated.json')['data']); time.sleep(12)
    j = ask(API + '/cities', {'flow': 'export', 'monthDetail': True, 'period': {'from': '2026-01', 'to': '2026-12'}, 'filters': [{'filter': 'heading', 'values': ['2524']}], 'details': ['city', 'heading'], 'metrics': ['metricKG', 'metricFOB']}, d / '2524_2026.json')
    if not j.get('success'): (d / '2524_2026.json').rename(d / 'failed.json'); sys.exit('the service answered without success; nothing saved, try tomorrow')
    print(len(j['data']['list']), 'rows kept in', d.relative_to(H).as_posix())


def live(q):
    if q != '2026Q4': sys.exit('this script is for 2026Q4 only')
    out = H / 'live_forecasts.csv'
    if out.exists() and any(r['quarter'] == q for r in csv.DictReader(open(out, encoding='utf-8'))): sys.exit(f'{q} already saved; not overwritten')
    if q in F: sys.exit('the result is already in figures.csv: too late, nothing saved')
    days = sorted(p for p in LIVE.glob('20*') if (p / '2524_2026.json').exists())
    if not days: sys.exit('nothing fetched yet: run --fetch first')
    up = json.load(open(days[-1] / 'updated.json', encoding='utf-8'))['data']; newest = f"{up['year']}-{int(up['monthNumber']):02d}"
    if newest < '2026-12': sys.exit(f'not complete yet: the newest month is {newest}, updated {up["updated"]}; nothing saved')
    new, other = {}, {}
    for x in json.load(open(days[-1] / '2524_2026.json', encoding='utf-8'))['data']['list']:
        m = f"{x['year']}-{int(x['monthNumber']):02d}"; t = float(x['metricKG']) / 1e6
        (new if x['noMunMinsgUf'].startswith('Mina') else other)[m] = t
    if other: print('NOTE: rows from another town, left out as in the test:', other)
    for m in sorted(k for k in C if k[:4] == '2026'):
        if abs(new.get(m, 0) - C[m]) > .0005: print(f'NOTE: {m} was revised from {C[m]:.3f} to {new.get(m, 0):.3f} thousand tonnes')
    if '2026-12' not in new: print('NOTE: no December row although the service has December: counted as zero shipments. Tell the owner.')
    v = forecast(q, {**{k: t for k, t in C.items() if k[:4] != '2026'}, **new})
    row = {'run_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), 'quarter': q, 'service_updated': up['updated'], **{m: round(new.get(m, 0), 3) for m in months(q)}, **{k: round(t, 3) for k, t in v.items()}}
    first = not out.exists()
    with open(out, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(row)); first and w.writeheader(); w.writerow(row)
    for k, t in row.items(): print(f'{k:22} {t}')
    print('SAVED to', out.name)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--check']: check()
    elif a == ['--fetch']: fetch()
    elif len(a) == 1: live(a[0])
    else: sys.exit(__doc__)
