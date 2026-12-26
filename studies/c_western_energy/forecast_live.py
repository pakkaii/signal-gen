"""Live forecast of Western Energy Services' operating days in Canada, October to December 2026, from Alberta's daily drilling list (ST49). Frozen form: frozen_choices.json.

  python forecast_live.py --check       rebuilds the scored test, old and new way of matching names; must say "0 differ"
  python forecast_live.py --fetch       asks the regulator's list page once and downloads the November and December bundles if they are there
  python forecast_live.py --look        counts so far, names seen, days missing; saves nothing
  python forecast_live.py 2026Q4        saves the forecast, once, if every day from 1 October to 31 December is covered

MAIN = the same quarter a year ago x growth in Western's rig-days on the list (the tested form). ALBERTA_QTR = last quarter x change in all Alberta's rig-days (the hardest rival, I8).
ALBERTA_YEAR = a year ago x growth in all Alberta's rig-days.

Why names are matched differently now: from 2 November 2026 the contractor's name is typed freely ("Horizon Drilling", "Ensign 535", "ensign drilling"). The test looked for the exact name
"Horizon Drilling Inc.", which would find almost nothing. Now a name counts by its first real word, and a rig by its digits. On the old lists both ways give the same Western count.
Daily lists come from ../daily_sources (the regulator keeps each for a week). Lists stay local. Source: Alberta Energy Regulator, ST49; not an official version."""
import collections, csv, datetime as dt, gzip, io, pathlib, re, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z
Q = '2026Q4'; DAILY = H.parent / 'daily_sources/data/alberta_drilling'; NEW = ('2026-11.zip', '2026-12.zip'); D = dt.date
MON = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
day = lambda s: D(int(s.split()[2]), MON[s.split()[1][:3].title()], int(s.split()[0]))


def firm(name):
    """first real word of the contractor's name: 'A08C Savanna Drilling' -> savanna"""
    w = [x for x in re.findall(r"[A-Za-z&'0-9]+", name) if not re.search(r'\d', x) and len(x) > 1]
    return w[0].lower() if w else name.strip().lower()


def rig(no, name):
    d = re.findall(r'\d+', no) or re.findall(r'(?<![A-Za-z0-9])\d+(?![A-Za-z0-9])', name); return str(int(d[-1])) if d else no.strip().lower()


def texts(blob):
    x = zipfile.ZipFile(io.BytesIO(blob))
    for n in sorted(x.namelist()):
        if n.lower().endswith('.zip'): yield from texts(x.read(n))
        elif n.lower().endswith('.txt'): yield x.read(n).decode('latin1')


def fresh():
    """notices of the lists the test did not have: later bundles and the daily files. Returns notices, run dates, unread lines."""
    T = [t for n in NEW if (H / 'data/aer' / n).exists() for t in texts((H / 'data/aer' / n).read_bytes())]
    T += [gzip.open(f).read().decode('latin1') for f in sorted(DAILY.glob('*.txt.gz'))]; got, runs, bad = {}, set(), []
    for t in T:
        m = re.search(r'Run Date:\s*(\d\d \w{3} \d{4})', t); cut = None
        if not m: bad.append('no run date'); continue
        run = day(m[1]); runs.add(run)
        for l in t.splitlines():
            if re.match(r'-{10,}\s+-{10,}', l): cut = [x.span() for x in re.finditer(r'-+', l)]; continue
            when = re.search(r'\d\d \w{3} \d{4} \d\d:\d\d:\d\d [AP]M', l)
            if not when: continue
            c = [l[a:b].strip() for a, b in cut] if cut else []
            if len(c) != 12 or not re.match(r'\d\d \w{3} \d{4} ', c[6]): bad.append(l[:150]); continue
            k = (when[0], c[4], c[5], c[11], c[0], c[2]); got[k] = min(got.get(k, run), run)
    return [(r, day(k[0][:11]), k[1], k[2], k[4], k[3]) for k, r in got.items()], runs, bad


def old_rows():
    for r in csv.DictReader(open(H / 'data/notices.csv', encoding='utf-8')): yield D.fromisoformat(r['run']), D.fromisoformat(r['act'][:10]), r['contractor'], r['rig'], r['well'], r['type']


def load(rows):
    """hands the scorer the notices with plain names; same rule for odd dates as in the test"""
    z.N[:] = [(run, run if (act - run).days > 1 or (run - act).days > 45 else act, firm(con), rig(no, con), well) for run, act, con, no, well, _ in rows]


OWN = [['horizon', None]]


def forecast(q, last):
    X = z.Lists(last, floor=(2017, 2018) if q == '2018Q1' else None); R = z.REP['Western']; b = z.qn
    S = lambda x: X.days(x, OWN); I = lambda x: X.days(x, None); Y = z.Lists(last) if q == '2018Q1' else X      # Q1 2018: last quarter needs the 2017 lists, as the review worked it out
    return dict(MAIN=R[b(q, -4)] * S(q) / S(b(q, -4)), ALBERTA_QTR=R[b(q, -1)] * Y.days(q, None) / Y.days(b(q, -1), None), ALBERTA_YEAR=R[b(q, -4)] * I(q) / I(b(q, -4)), year_ago=R[b(q, -4)], last_quarter=R[b(q, -1)]), X


def look(rows, runs, bad):
    names = collections.Counter(r[2] for r in rows); wells = lambda q: [(r[4], r[1]) for r in rows if firm(r[2]) == 'horizon' and z.bounds(q)[0] <= r[1] < z.bounds(q)[1]]
    print('names counted as Western:', {n: c for n, c in names.items() if firm(n) == 'horizon'}); near = [n for n in names if firm(n) != 'horizon' and re.search(r'h[aeiou]?r[aeiou]?z|western|weste', n, re.I)]
    if near: print('NOTE: names that look close but are not counted:', near)
    for q in ('2025Q4', Q):
        w = wells(q); print(f'{q}: Western notices {len(w)}, wells {len({x[0] for x in w})}, notices per well {len(w) / max(1, len({x[0] for x in w})):.2f}; all Alberta notices {sum(z.bounds(q)[0] <= r[1] < z.bounds(q)[1] for r in rows)}')
    print('unread lines:', len(bad), bad[:3])


def main(a):
    old = list(old_rows())
    if a == ['--check']:
        qs = z.COUNTED['Western']; A = z.REP['Western']; ex = {q: z.forecast('Western', q)[0]['MAIN'] for q in qs}; load(old)
        F = {q: forecast(q, z.REL['Western'][q] - 2 * z.ONE)[0] for q in qs}; m = lambda k: 100 * sum(abs(F[q][k] / A[q] - 1) for q in qs) / len(qs)
        L.compare(dict(quarters=len(qs), MAIN=m('MAIN'), hardest_rival=m('ALBERTA_QTR'), won=sum(abs(F[q]['MAIN'] - A[q]) < abs(F[q]['ALBERTA_QTR'] - A[q]) for q in qs), biggest_gap_old_and_new_names=100 * max(abs(F[q]['MAIN'] / ex[q] - 1) for q in qs)),
                  dict(quarters=19, MAIN=6.2, hardest_rival=10.5, won=13, biggest_gap_old_and_new_names=0), .06)
    if a == ['--fetch']:
        import html
        s, b = L.fetch(net, 'https://www.aer.ca/data-and-performance-reports/statistical-reports/st49', H / f'data/live/st49_{D.today()}.html')
        if s != 200: sys.exit(f'the list page answered {s}; try tomorrow')
        t = html.unescape(b.decode('utf-8', 'replace'))
        for n in NEW:
            if (H / 'data/aer' / n).exists(): print(n, 'already here'); continue
            u = re.findall(rf'href="([^"]*spud{n[:7]}\.zip)"', t, re.I)
            if not u: print(n, 'is not on the page yet'); continue
            u = u[0] if u[0].startswith('http') else 'https://www.aer.ca' + u[0]
            if not u.startswith('https://www.aer.ca/'): sys.exit('the bundle is on another site; nothing downloaded')
            s, b = L.fetch(net, u, H / 'data/aer' / n)
            if s != 200 or b[:2] != b'PK': (H / 'data/aer' / n).unlink(missing_ok=True); sys.exit(f'{n}: no usable file (answer {s})')
            print(n, len(b), 'bytes')
        return
    if a not in (['--look'], [Q]): sys.exit(__doc__)
    new, runs, bad = fresh(); seen = {(r[1], r[2], r[3], r[4], r[5]) for r in old}; rows = old + [r for r in new if (r[1], r[2], r[3], r[4], r[5]) not in seen]; runs |= {r[0] for r in old}; load(rows); look(rows, runs, bad)
    need = [D(2026, 10, 1) + dt.timedelta(i) for i in range(94)]; gone = [d.isoformat() for d in need if d not in runs]; print('days without a list, 1 October to 2 January:', len(gone), gone if len(gone) < 12 else gone[:3] + ['...'] + gone[-3:])
    f, X = forecast(Q, max(runs)); print({k: round(v) for k, v in f.items()})
    if a == ['--look']: print('LOOK ONLY, nothing saved'); return
    L.guard(H, Q, '2026-12-31', '2027-02-22', Q in z.REP['Western'])
    if len(gone) > 6: sys.exit('too many days missing (a few empty weekend days are normal); nothing saved')
    if len(bad) > 5: sys.exit('too many lines could not be read; nothing saved')
    L.save(H, dict(period=Q, lists_to=max(runs).isoformat(), days_missing=len(gone), **f), z.REP['Western']['2025Q4'])


if __name__ == '__main__': main(sys.argv[1:])
