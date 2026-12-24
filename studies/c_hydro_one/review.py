"""Independent re-score of the Hydro One test, written from frozen_choices.json and frozen_amendment.json.
Does not import or copy score.py or trio_score.py. Reads the input tables, the grid operator's files and the held releases. Run: review.py"""
import csv, datetime as dt, glob, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = dt.date.fromisoformat

def rows(path):
    with open(path, encoding='utf-8-sig') as f: return list(csv.DictReader(l for l in f if not l.startswith('#')))
def qi(s): return int(s[:4]) * 4 + int(s[5]) - 1            # quarter number
def qs(i): return f'{i // 4}Q{i % 4 + 1}'
def mons(i): return [(i // 4, i % 4 * 3 + k) for k in (1, 2, 3)]
def qend(i): y, m = mons(i)[2]; return dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)

rev = {qi(r['quarter']): (float(r['actual']), D(r['results_date'])) for r in rows('revenue.csv')}
rates = [dict(eff=tuple(map(int, r['effective'].split('-'))), pub=D(r['public']), mw=float(r['mw_months']),
              **{k: float(r[k]) for k in ('networks', 'foregone_in_networks', 'hossm', 'b2m', 'nrlp', 'cllp')}) for r in rows('rates.csv')]
# monthly peaks taken straight from the hourly files, not from peaks.csv
day = {}
for f in sorted(glob.glob('data/demand/PUB_Demand_*.csv')):
    L = [l for l in open(f, encoding='utf-8-sig').read().splitlines() if not l.startswith('\\')]; h = L[0].split(',')
    a, b = h.index('Date'), h.index('Ontario Demand')
    for l in L[1:]:
        c = l.split(','); d = D(c[a]); day[d] = max(day.get(d, 0), float(c[b]))
peak = {}
for d, v in day.items(): peak[(d.year, d.month)] = max(peak.get((d.year, d.month), 0), v)
typed = {tuple(map(int, r['month'].split('-'))): float(r['peak_mw']) for r in rows('peaks.csv')}
print('peaks.csv against the hourly files: different months', [m for m in typed if typed[m] != peak.get(m)])

def setup(refund=True, latest=False, late_refund=False):
    def u(m, on):
        ok = [r for r in rates if r['eff'] <= m and (latest or r['pub'] <= on)]; r = max(ok, key=lambda r: (r['eff'], r['pub']))
        fore = r['foregone_in_networks']
        if r['eff'] == (2018, 1) and (not refund or (late_refund and on < dt.date(2018, 10, 26))): fore = 0
        return (r['networks'] - fore + (r['hossm'] if m >= (2016, 11) else 0) + r['b2m'] + r['nrlp'] + r['cllp']) / r['mw'] / 1e6
    return u

def run(catch='peaks', move=False, lag=3, restated=False, cut=0, **kw):
    u = setup(**kw); b3 = qi('2017Q3'); R = dict(rev)
    if restated: R[qi('2018Q4')] = (342., R[qi('2018Q4')][1])
    P = lambda i: [peak[m] for m in mons(i)]
    def now(i):                                                   # peaks of the quarter being forecast, last `cut` days unseen
        if not cut: return P(i)
        end = qend(i) - dt.timedelta(cut); g = [max((v for d, v in day.items() if (d.year, d.month) == m and d <= end), default=None) for m in mons(i)]
        if None in g: k = g.index(None); o = [x for x in g if x is not None]; y = P(i - 4); g[k] = sum(o) / 2 * y[k] / ((sum(y) - y[k]) / 2)
        return g
    if catch == 'peaks': t = [sum(P(b3 - k)) for k in (2, 1, 0)]; part = {b3 - 2: 55 * t[0] / sum(t), b3 - 1: 55 * t[1] / sum(t)}
    elif catch == 'thirds': part = {b3 - 2: 55 / 3, b3 - 1: 55 / 3}
    else: part = {}
    out = []
    for q in range(qi('2017Q1'), qi('2026Q3') + 1):
        fd = qend(q) + dt.timedelta(lag); b = q - 4
        r = lambda i: R[i][0] if R[i][1] <= fd else None
        def clean(i): v = r(i); return v - (sum(part.values()) if i == b3 else 0) + (part.get(i, 0) if move and R[b3][1] <= fd else 0)
        on = lambda i: fd if move and i in part else R[i][1]
        U = lambda i, d, w=True: sum(u(m, d) * (peak[m] if w else 1) for m in mons(i))
        Uq = sum(u(m, fd) * x for m, x in zip(mons(q), now(q))); f = clean(b) * Uq / U(b, on(b)); s = clean(b) * U(q, fd, 0) / U(b, on(b), 0)
        out.append(dict(q=qs(q), lead=(R[q][1] - fd).days, act=R[q][0], form=f, F_half=(f * s) ** .5,
            F_run=Uq * sum(clean(q - k) / U(q - k, on(q - k)) for k in (1, 2, 3, 4)) / 4,
            F_norates=r(b) * sum(P(q)) / sum(P(b)) * (r(q - 1) / sum(P(q - 1))) / (r(q - 5) / sum(P(q - 5))),
            S_last=r(q - 1), S_yearago=r(b), S_growth=r(b) * r(q - 1) / r(q - 5), S_avg2y=(r(b) + r(q - 8)) / 2, S_rate=s))
    return out

RIV = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_rate']
ms = lambda d, k: abs(d[k] / d['act'] - 1) * 100
avg = lambda ds, k: sum(ms(d, k) for d in ds) / len(ds)
outside = lambda d: not '2020' <= d['q'][:4] <= '2023'
def verdict(w, n, m, r, w8, m8, r8):
    if w / n >= .7 and n >= 12 and w8 >= 5 and m < r and m8 < r8: return 'pass'
    return 'caution' if m <= .9 * r and w / n >= .5 else 'skip'
def score(O, f='form', drop=(), riv=RIV, show=True, name='', keep=None):
    L8 = O[-8:]; pre = [d for d in O[:-8] if outside(d)]; hard = min(riv, key=lambda k: avg(pre, k))
    o = [d for d in O if outside(d) and d['q'] not in drop and (keep is None or keep(d))]; l = [d for d in L8 if d['q'] not in drop and (keep is None or keep(d))]
    W = lambda ds: sum(ms(d, f) < ms(d, hard) and d['lead'] > 0 for d in ds)
    w, w8 = W(o), W(l); v = verdict(w, len(o), avg(o, f), avg(o, hard), w8, avg(l, f), avg(l, hard)) if l else ''
    if show: print(f'{name or f:52} {w}/{len(o)} {avg(o, f):.2f} v {avg(o, hard):.2f}' + (f' | last 8 {w8}/{len(l)} {avg(l, f):.2f} v {avg(l, hard):.2f} | {hard} | {v}' if l else ''))
    return hard, w, len(o)

O = run()
print('\nsimple forecasts, miss before the last 8 / on all outside:', {k: (round(avg([d for d in O[:-8] if outside(d)], k), 2), round(avg([d for d in O if outside(d)], k), 2)) for k in RIV})
his = {r['quarter']: r for r in csv.DictReader(open('out/periods.csv'))}; mp = dict(act='actual')
worst = max((abs(d[k] / float(his[d['q']][mp.get(k, k)]) - 1), d['q'], k) for d in O for k in ['act', 'form', 'F_half', 'F_run', 'F_norates'] + RIV)
print('largest relative gap to out/periods.csv:', worst, '| leads equal:', all(d['lead'] == int(his[d['q']]['lead']) for d in O), '| periods', len(O), len(his))
print('\nrescored')
for f in ('form', 'F_half', 'F_run', 'F_norates'): score(O, f)
for d in O:
    if outside(d): print(f"   {d['q']} actual {d['act']:.0f} form {d['form']:.1f} ({d['form'] / d['act'] * 100 - 100:+.1f}%) S_rate {d['S_rate']:.1f} ({d['S_rate'] / d['act'] * 100 - 100:+.1f}%) {'won' if ms(d, 'form') < ms(d, 'S_rate') else ''} margin {ms(d, 'S_rate') - ms(d, 'form'):+.2f}")
print('\nalternatives')
score(O, riv=RIV[:4], name='only the usual four simple forecasts')
score(run(catch='none'), name='2017Q3 catch-up not taken out')
score(run(catch='thirds'), name='catch-up split in equal thirds')
score(run(move=True), name='catch-up moved to its quarters')
score(run(refund=False), name='2018 refund never used'); score(run(late_refund=True), name='2018 refund used only from 26 Oct 2018')
score(run(latest=True), name='newest rates whatever their date (look-ahead)')
score(run(restated=True), name='2018Q4 at the restated 342')
score(O, drop=['2017Q3', '2018Q3'], name='without 2017Q3, 2018Q3'); score(O, drop=['2017Q3'], name='without 2017Q3')
score(O, drop=['2025Q3', '2026Q3'], name='without quarters seen'); score(O, drop=['2025Q4'], name='without 2025Q4')
score(O, keep=lambda d: d['q'][5] != '4', name='without fourth quarters')
score(O, keep=lambda d: '2017Q3' > d['q'] or d['q'] > '2018Q2', name='without 2017Q3 to 2018Q2')
score(O, riv=RIV[:4], drop=['2017Q3', '2018Q3'], name='usual four, without 2017Q3 and 2018Q3')
for c in (3, 10, 31): score(run(cut=c), name=f'last {c} days of the quarter unseen')
for lag in (10, 20): score(run(lag=lag), name=f'forecast {lag} days after the quarter')
h, w, n = score(O, show=False)
for k in (1, 2, 3): print(f'{k} fewer wins: {w - k}/{n} = {(w - k) / n:.0%}', '-> caution' if (w - k) / n >= .5 else '-> skip')

pr = {qi(r['quarter']): float(r['peak_printed']) for r in rows('revenue.csv') if r['peak_printed']}; g = {qs(i): round(sum(peak[m] for m in mons(i)) / 3 - v, 1) for i, v in pr.items()}
print('average monthly peak against the printed one:', sum(abs(x) <= .5 for x in g.values()), 'of', len(g), 'equal; others', {k: v for k, v in g.items() if abs(v) > .5})
print('\nrevenue against the held releases (transmission line followed by its % change; own release, then a year later)')
found = {}
for f in glob.glob('data/R_*.txt'):
    t = open(f, encoding='utf8', errors='replace').read(); g = re.search(r'toronto[^A-Za-z]{0,8}(?:ON[^A-Za-z]{1,4})?([A-Z][a-z]+ \d+, 20\d\d)', t, re.I)
    if not g: print('  no date read in', os.path.basename(f)); continue
    d = dt.datetime.strptime(g[1], '%B %d, %Y').date(); q = next((i for i in rev if rev[i][1] == d), None)
    if q is None: print('  date in no row', f, d); continue
    pairs = [(int(m[1]), int(m[2])) for m in re.finditer(r'(?m)^ *Transmission(?: +\d)? +\W?? *([3-7]\d\d) +\W?? *([3-7]\d\d)\b', t)]
    found[q] = pairs
miss = []
for q in sorted(rev):
    v = rev[q][0]; own = any(p[0] == v for p in found.get(q, [])); nxt = any(p[1] == v for p in found.get(q + 4, []))
    if not (own or nxt): miss.append(qs(q))
print('  found in at least one:', len(rev) - len(miss), 'of', len(rev), '| not found by script:', miss)
