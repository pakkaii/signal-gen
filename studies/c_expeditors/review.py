"""Independent rebuild of the Expeditors ocean score, written from frozen_choices.json (not from score.py).
Reads expeditors.csv and the local tables in data/. Prints scores only: no publisher figure and no forecast by quarter."""
import csv, itertools, math, pathlib, datetime as dt
H = pathlib.Path(__file__).resolve().parent
rows = lambda p: list(csv.DictReader(open(H / p, encoding='utf-8')))
num = lambda q: int(q[:4]) * 4 + int(q[5]) - 1                 # quarters as whole numbers
name = lambda k: f'{k // 4}Q{k % 4 + 1}'
rel, prints, oocl, odate, kn, kdate, fx = {}, {}, {}, {}, {}, {}, {}
for r in rows('expeditors.csv'):
    k = num(r['quarter']); rel[k] = r['release_date']
    prints.setdefault(k, []).append((rel[k], int(r['rev']), int(r['cost'])))
    prints.setdefault(k - 4, []).append((rel[k], int(r['rev_yearago']), int(r['cost_yearago'])))
for r in rows('data/oocl.csv'):
    k = num(r['quarter']); oocl[k] = tuple(float(r[c]) for c in ('teu', 'rev', 'teu_long', 'rev_long')); odate[k] = r['date']
for r in rows('data/kn.csv'):
    k = num(r['quarter']); kdate[k] = r['date']
    if r['gp']: kn[k] = float(r['gp'])
for r in rows('data/ecb.csv'): fx[num(r['quarter'])] = float(r['usd_per_chf'])

def known(k, day):
    """newest print of quarter k dated before 'day': (revenue, cost)"""
    c = [p for p in prints.get(k, []) if p[0] < day]
    return max(c)[1:] if c else None
def net(k, day): c = known(k, day); return c[0] - c[1] if c else None
first = {k: min(p)[1] - min(p)[2] for k, p in prints.items()}    # first print; 2012 only from the column a year later
long_price = lambda k: oocl[k][3] / oocl[k][2]
all_price = lambda k: oocl[k][1] / oocl[k][0]
long_box = lambda k: oocl[k][2] / oocl[k - 1][2]
all_box = lambda k: oocl[k][0] / oocl[k - 1][0]

def squeeze(k, day, late=.5):
    rev, cost = known(k - 1, day); sell = lambda j: (1 - late) * long_price(j) + late * long_price(j - 1)
    return (rev * sell(k) / sell(k - 1) - cost * long_price(k) / long_price(k - 1)) / (rev - cost) - 1
START = num('2012Q2')
def share(k, day, late=.5, drop=()):
    X = [(squeeze(j, day, late), first[j] / net(j - 1, day) / long_box(j) - 1) for j in range(START, k) if j not in drop and net(j, day)]
    return min(1, max(0, sum(a * b for a, b in X) / sum(a * a for a, b in X))), len(X)
def plain(k, day, price, box, lags=(0, 1, 2), drop=(), fixed=None):
    if fixed is not None: return (price(k) / price(k - 1)) ** fixed * (box(k) if box else 1), 0, fixed
    best = None; J = [j for j in range(num('2012Q3'), k) if j not in drop and net(j, day)]
    for L in lags:
        X = [(math.log(price(j - L) / price(j - L - 1)), math.log(first[j] / net(j - 1, day) / (box(j) if box else 1))) for j in J]
        b = sum(x * y for x, y in X) / sum(x * x for x, y in X); e = sum((y - b * x) ** 2 for x, y in X)
        if best is None or e < best[0]: best = (e, L, b)
    _, L, b = best
    return (price(k - L) / price(k - L - 1)) ** b * (box(k) if box else 1), L, b

def forecasts(k, late=.5, weight=.5, drop=()):
    r = rel[k]; assert odate[k] < r
    use_kn = k in kn and k - 1 in kn and kdate[k] < r and kdate[k - 1] < r
    last_input = max(odate[k], kdate[k]) if use_kn else odate[k]
    day = (dt.date.fromisoformat(last_input) + dt.timedelta(1)).isoformat()
    n = lambda i: net(k - i, day); b, m = share(k, day, late, drop); f = {}
    f['A'] = n(1) * long_box(k) * min(2, max(.5, 1 + b * squeeze(k, day, late)))
    f['B'] = n(1) * kn[k] * fx[k] / (kn[k - 1] * fx[k - 1]) if use_kn else None
    f['MAIN'] = (1 - weight) * f['A'] + weight * f['B'] if use_kn else f['A']
    f['boxes only'] = n(1) * long_box(k)
    f['last quarter'] = n(1); f['year ago'] = n(4); f['average of last four'] = sum(map(n, (1, 2, 3, 4))) / 4
    f['last plus last change'] = 2 * n(1) - n(2); f['year ago x latest growth'] = n(4) * n(1) / n(5); f['same quarter, two years'] = (n(4) + n(8)) / 2
    for t, p, v in (('OOCL price', all_price, None), ('OOCL price with boxes', all_price, all_box), ('long-route price with boxes', long_price, long_box)):
        x, L, s = plain(k, day, p, v, drop=drop); f[t] = n(1) * x; f['lag ' + t] = L; f['slope ' + t] = s
    # rivals nobody named
    f['halfway last and four-quarter average'] = (n(1) + f['average of last four']) / 2
    f['average of last two'] = (n(1) + n(2)) / 2; f['average of last three'] = (n(1) + n(2) + n(3)) / 3
    f['halfway last and year ago'] = (n(1) + n(4)) / 2; f['last plus half its change'] = 1.5 * n(1) - .5 * n(2)
    f['middle of last four'] = sum(sorted(map(n, (1, 2, 3, 4)))[1:3]) / 2
    f['last x usual season, two years'] = n(1) * math.sqrt(n(4) / n(5) * n(8) / n(9)) if net(k - 9, day) else None
    f['OOCL sales growth, nothing fitted'] = n(1) * oocl[k][1] / oocl[k - 1][1]
    f['OOCL price x boxes, half the price move'] = n(1) * plain(k, day, all_price, all_box, fixed=.5)[0]
    f['OOCL price with boxes, same quarter only'] = n(1) * plain(k, day, all_price, all_box, lags=(0,))[0]
    f['halfway OOCL rule and four-quarter average'] = (f['OOCL price with boxes'] + f['average of last four']) / 2
    f['_day'] = last_input; f['_b'] = b; f['_m'] = m; return f
OWN = ['last quarter', 'year ago', 'average of last four', 'last plus last change', 'year ago x latest growth', 'same quarter, two years']
NAMED = OWN + ['OOCL price', 'OOCL price with boxes', 'long-route price with boxes']
NEW_OWN = ['halfway last and four-quarter average', 'average of last two', 'average of last three', 'halfway last and year ago', 'last plus half its change', 'middle of last four', 'last x usual season, two years']
NEW_OOCL = ['OOCL sales growth, nothing fitted', 'OOCL price x boxes, half the price move', 'OOCL price with boxes, same quarter only', 'halfway OOCL rule and four-quarter average']
Q = [k for k in sorted(rel) if k >= num('2015Q1')]; F = {k: forecasts(k) for k in Q}
C = [k for k in Q if not num('2020Q1') <= k <= num('2023Q4')]
err = lambda k, w, G=F: abs(G[k][w] / first[k] - 1) * 100
def judge(S, who='MAIN', rivals=NAMED, G=F):
    S = [k for k in S if G[k][who] is not None]; avg = lambda w: sum(err(k, w, G) for k in S) / len(S)
    R = [r for r in rivals if all(G[k][r] is not None for k in S)]; h = min(R, key=avg)
    won = [err(k, who, G) < err(k, h, G) for k in S]; a, b = avg(who), avg(h); n, w, w8 = len(S), sum(won), sum(won[-8:])
    word = 'too few' if n < 12 else 'worth building' if w >= .7 * n and w8 >= 5 and a < b else 'caution' if a <= .9 * b and w >= .5 * n else 'skip'
    return word, f'{n} quarters, {a:.2f}% against {b:.2f}% ({h}), won {w}, last 8 won {w8} -> {word}'
def spread(sets, **kw):
    c = {}
    for S in sets: v = judge(S, **kw)[0]; c[v] = c.get(v, 0) + 1
    return c
if __name__ == '__main__':
    print('REBUILD, counted quarters:', judge(C)[1])
    for w in ('A', 'B', 'boxes only'): print(f'  {w}:', judge(C, w)[1])
    for r in NAMED: print(f'    rival {r}: {sum(err(k, r) for k in C) / len(C):.2f}%, MAIN won {sum(err(k, "MAIN") < err(k, r) for k in C)}')
    print('  price passed on: first', round(F[C[0]]['_b'], 2), 'highest', round(max(f['_b'] for f in F.values()), 2), name(max(F, key=lambda k: F[k]['_b'])), 'last', round(F[C[-1]]['_b'], 2), 'fitted on', F[C[0]]['_m'], 'to', F[C[-1]]['_m'])
    g = {k: forecasts(k, drop=(num('2013Q1'),)) for k in Q}; print('  same, leaving January to March 2013 out of the fit, as score.py does:', judge(C, G=g)[1])
    theirs = {r['quarter']: r for r in rows('data/periods.csv')}
    m = {'MAIN': 'MAIN', 'A': 'A alone', 'B': 'B alone', 'OOCL price with boxes': 'plain OOCL price with boxes', 'last quarter': 'last quarter'}
    for lab, G in (('mine', F), ('mine without 2013Q1', g)):
        print(f'  largest gap to the tester\'s forecasts, {lab}, percent:', {a: round(max(abs(G[k][a] / float(theirs[name(k)][b]) - 1) * 100 for k in Q if theirs[name(k)][b]), 3) for a, b in m.items()})
    s = C
    for lab, S in (('2015 to 2019', [k for k in C if k < num('2020Q1')]), ('2024 on', [k for k in C if k >= num('2024Q1')]), ('2020 to 2023', [k for k in Q if k not in C]), ('without 2026Q3', C[:-1]), ('all 47', Q), ('last 8 alone', C[-8:])): print(f'  {lab}:', judge(S)[1])
    print('WITHOUT ANY OUTSIDE REPORT IN THE RIVALS'); print('  MAIN:', judge(C, rivals=OWN)[1]); print('  MAIN, my new own-history rivals added:', judge(C, rivals=OWN + NEW_OWN)[1])
    print('PLAIN OOCL RULE, hindsight only, no verdict'); P = 'OOCL price with boxes'
    print('  against last quarter alone:', judge(C, P, ['last quarter'])[1]); print('  against six named without OOCL:', judge(C, P, OWN)[1]); print('  my new own-history rivals added:', judge(C, P, OWN + NEW_OWN)[1])
    for lab, G in (('the tester\'s fit (January to March 2013 left out)', g),):
        print(f'  {lab}, against last quarter:', judge(C, P, ['last quarter'], G)[1]); print(f'  {lab}, my new own-history rivals added:', judge(C, P, OWN + NEW_OWN, G)[1]); print(f'  {lab}, each quarter left out:', spread([[k for k in C if k != x] for x in C], who=P, rivals=OWN, G=G), '; MAIN, each quarter left out:', spread([[k for k in C if k != x] for x in C], G=G))
    print('  without 2026Q3, against last quarter:', judge(C[:-1], P, ['last quarter'])[1]); print('  each quarter left out:', spread([[k for k in C if k != x] for x in C], who=P, rivals=OWN), '; with new rivals:', spread([[k for k in C if k != x] for x in C], who=P, rivals=OWN + NEW_OWN))
    print('  2015 to 2019, against six named:', judge([k for k in C if k < num('2020Q1')], P, OWN)[1])
    print('RIVALS NOBODY NAMED, counted quarters')
    for r in NEW_OWN + NEW_OOCL:
        T = [k for k in C if F[k][r] is not None]; print(f'    {r}: {sum(err(k, r) for k in T) / len(T):.2f}% on {len(T)}, MAIN won {sum(err(k, "MAIN") < err(k, r) for k in T)}, word for MAIN {judge(T, rivals=[r])[0]}')
    print('  MAIN against every rival, named and new:', judge(C, rivals=NAMED + NEW_OWN + NEW_OOCL)[1])
    print('FRAGILITY OF THE VERDICT, whole rule and hardest rival chosen again each time')
    for lab, rv in (('all named rivals', NAMED), ('rivals without outside reports', OWN)):
        print(f'  {lab}: one quarter out', spread([[k for k in C if k != x] for x in C], rivals=rv), '; any two out', spread([[k for k in C if k not in x] for x in itertools.combinations(C, 2)], rivals=rv), '; one year out', spread([[k for k in C if k // 4 != y] for y in {k // 4 for k in C}], rivals=rv))
    for late in (0, .25, .5, .75, 1):
        for w in (0, .25, .5, .75, 1):
            G = {k: forecasts(k, late, w) for k in C}; print(f'  customer price delay {late}, Kuehne+Nagel share {w}:', judge(C, G=G)[1])
    lead = sorted((dt.date.fromisoformat(rel[k]) - dt.date.fromisoformat(F[k]['_day'])).days for k in C); lo = sorted((dt.date.fromisoformat(rel[k]) - dt.date.fromisoformat(odate[k])).days for k in C)
    print('LEAD in days, counted: MAIN', lead[0], lead[len(lead) // 2], lead[-1], '; OOCL alone', lo[0], lo[len(lo) // 2], lo[-1])
    d = [abs(max(p)[1] - max(p)[2] - first[k]) for k, p in prints.items() if len(p) > 1]; print('largest gap between first print and reprint a year later, US$ thousand:', max(d), 'over', len(d), 'quarters')
    print('own history in order: every release after the one before', all(rel[a] < rel[b] for a, b in zip(sorted(rel), sorted(rel)[1:])))
