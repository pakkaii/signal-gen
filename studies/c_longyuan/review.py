"""Independent review of the China Longyuan test. Written from the words of frozen_choices.json before the first score, without importing score.py.
  review.py --toy   : arithmetic check on made-up revenue (prints no real figure)
  review.py         : the real score; refuses to run until out_first.txt exists."""
import csv, datetime as dt, pathlib, sys
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; PARTS = ('wind', 'coal', 'rest'); day = dt.date.fromisoformat
name = lambda i: f'{i // 4}Q{i % 4 + 1}'; idx = lambda s: int(s[:4]) * 4 + int(s[5]) - 1        # quarters as plain whole numbers

# ---- output of each quarter: first-printed year to date less the first-printed year to date one quarter earlier
ytd, when = {}, {}
for r in csv.DictReader(open(H / 'volumes.csv', encoding='utf-8')):
    i = int(r['month'][:4]) * 4 + int(r['month'][5:]) // 3 - 1; ytd.setdefault(i, {})[r['type']] = float(r['ytd_mwh']); when[i] = (day(r['notice_date']), r['time'])
OUT = {}
for i, y in ytd.items():
    if i % 4 == 0: OUT[i] = dict(y)
    elif i - 1 in ytd: OUT[i] = {k: y[k] - ytd[i - 1][k] for k in y}


def forecasts(i, REV):
    """All forecasts for quarter i with what was in print on the day of its notice. REV: quarter -> (date, {part: revenue})."""
    if i not in OUT or i not in REV: return None, 'no notice or no revenue'
    d0 = when[i][0]
    R = lambda k: REV[k][1] if k in REV and REV[k][0] <= d0 else None
    V = lambda k: OUT[k] if k in OUT and when[k][0] <= d0 else None
    if any(R(i - n) is None for n in (1, 4, 5)): return None, 'revenue one, four or five quarters back not in print'

    def rv(k, c):
        x = R(k); return None if x is None else (sum(x.values()) if c == 'total' else x[c])

    def vv(k, c): x = V(k); return None if x is None else x[c]

    def part(c, use_drift):
        now = vv(i, c)
        if now == 0: return 0.
        r4, v4, r1, v1, r5, v5 = rv(i - 4, c), vv(i - 4, c), rv(i - 1, c), vv(i - 1, c), rv(i - 5, c), vv(i - 5, c)
        if not r4 or not v4: return r1 / v1 * now
        d = 1.
        if use_drift and all(x is not None and x > 0 for x in (r1, v1, r5, v5)): d = (r1 / v1) / (r5 / v5)
        return r4 * now / v4 * d

    def ratio(c):
        now = vv(i, c); return 0. if now == 0 else rv(i - 1, c) / vv(i - 1, c) * now
    known = PARTS if i < idx('2024Q4') else ('wind', 'rest')              # the rivals know the coal plants are gone
    T = lambda k: None if R(k) is None else sum(R(k)[c] for c in known)
    f = dict(form=sum(part(c, True) for c in PARTS), last_ratio=sum(ratio(c) for c in PARTS), no_drift=sum(part(c, False) for c in PARTS), totals_only=part('total', True),
             S_last=T(i - 1), S_yearago=T(i - 4), S_growth=T(i - 4) * T(i - 1) / T(i - 5), S_avg2y=(T(i - 4) + T(i - 8)) / 2 if T(i - 8) is not None else None,
             S_parts=sum(R(i - 4)[c] * (R(i - 1)[c] / R(i - 5)[c] if R(i - 5)[c] > 0 else 1.) for c in known))
    return f, ''


def table(REV):
    P = []
    for i in range(idx('2012Q4'), idx('2026Q3') + 1):
        f, why = forecasts(i, REV)
        if f is None: print(name(i), 'not scored:', why); continue
        a = sum(REV[i][1].values()); P.append(dict(q=name(i), a=a, lead=(REV[i][0] - when[i][0]).days, fd=when[i][0], rd=REV[i][0], **f, m={k: abs(v / a - 1) * 100 for k, v in f.items() if v is not None}))
    return P


SIMPLE = ('S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_parts'); mean = lambda x: sum(x) / len(x) if x else float('nan')


def rec(D, s, f='form'):
    D = [p for p in D if s in p['m'] and f in p['m']]; w = sum(p['m'][f] < p['m'][s] and p['lead'] > 0 for p in D)
    return w, len(D), mean([p['m'][f] for p in D]), mean([p['m'][s] for p in D])


def verdict(C, L, s, f='form'):
    w, n, a, b = rec(C, s, f); wl, nl, la, lb = rec(L, s, f)
    v = 'too few quarters' if n < 12 else 'worth building' if w / n >= .7 and wl >= 5 and a < b and la < lb else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip'
    return f'{w}/{n} = {w/n:.0%}, miss {a:.2f} v {b:.2f} ({a/b-1:+.0%}); last 8 {wl}/{nl}, {la:.2f} v {lb:.2f} -> {v}'


if '--toy' in sys.argv:                 # made-up revenue: fixed price per MWh by part and season, rising 3% a year; the form must be exact, except around purchases (none here)
    price = dict(wind=.45, coal=.40, rest=.30); season = (1., .97, .94, 1.05)
    REV = {i: (when[i][0] + dt.timedelta(20), {c: OUT[i][c] / 1000 * price[c] * season[i % 4] * 1.03 ** (i // 4 - 2011) for c in PARTS}) for i in OUT}
    P = table(REV); print(len(P), 'toy quarters; largest miss of the form', round(max(p['m']['form'] for p in P if p['q'][5] != '1'), 6), '(quarters 2 to 4: exact by design) and', round(max(p['m']['form'] for p in P), 6), 'in all')
    sys.exit()
if not (H / 'out_first.txt').exists(): sys.exit('first score not committed yet: not run')

REV, stamp = {}, {}
for r in csv.DictReader(open(H / 'revenue.csv', encoding='utf-8')):
    i = idx(r['quarter']); REV[i] = (day(r['results_date']), {c: float(r[c]) for c in PARTS}); stamp[i] = r['time']
    if abs(sum(REV[i][1].values()) - float(r['actual'])) > .01: print('parts do not add up', r['quarter'])
P = table(REV); C = [p for p in P if not 2020 <= int(p['q'][:4]) <= 2023]; L = P[-8:]
print(len(P), 'quarters scored,', len(C), 'counted (outside 2020 to 2023)')
hm = {s: mean([p['m'][s] for p in C if s in p['m']]) for s in SIMPLE}; hard = min(hm, key=hm.get)
pre = [p for p in C if p not in L and all(s in p['m'] for s in SIMPLE)]; hp = {s: mean([p['m'][s] for p in pre]) for s in SIMPLE}; shared = min(hp, key=hp.get)
print('hardest on all counted quarters:', hard, {k: round(v, 2) for k, v in hm.items()}); print('hardest before the last 8      :', shared, {k: round(v, 2) for k, v in hp.items()})
print('\nVERDICT BAR, main formula')
for s in SIMPLE: print(f'{s:10}', verdict(C, L, s), '<- hardest' if s in (hard, shared) else '')
for s in dict.fromkeys((hard, shared)): print('\nSide versions against', s); [print(f'{f:12}', verdict(C, L, s, f)) for f in ('last_ratio', 'no_drift', 'totals_only')]
views = {'counted': C, 'last 8': L, 'counted before the last 8': [p for p in C if p not in L], 'without 2026Q3 (seen)': [p for p in C if p['q'] != '2026Q3'],
         'last 8 without 2026Q3': [p for p in L if p['q'] != '2026Q3'], '8 quarters to 2026Q2': P[-9:-1], 'without 2024Q3 to 2025Q3': [p for p in C if not '2024Q3' <= p['q'] <= '2025Q3'],
         '2012 to 2019': [p for p in C if p['q'] < '2020'], '2024 on': [p for p in P if p['q'] >= '2024'], '2025 on': [p for p in P if p['q'] >= '2025'], '2020 to 2023': [p for p in P if p not in C], 'all': P}
print('\nMain formula against', hard); [print(f'{k:28}{w:>3}/{n:<3} miss {a:6.2f} v {b:6.2f}') for k, D in views.items() for w, n, a, b in [rec(D, hard)]]
FREAK = ('2024Q4', '2025Q1', '2025Q4', '2026Q1')          # added after the score: 2024Q4 and the three later quarters whose forecast uses it (one, four, five quarters back)
for k, D in {'2024 on, without those four': [p for p in P if p['q'] >= '2024' and p['q'] not in FREAK], 'last 8, only those four': [p for p in L if p['q'] in FREAK], 'last 8, without those four': [p for p in L if p['q'] not in FREAK]}.items():
    for s in (hard, shared): w, n, a, b = rec(D, s); print(f'{k:28}{w:>3}/{n:<3} miss {a:6.2f} v {b:6.2f} {s} (seen after the score)')
print('\nDependence on single quarters: counted, against', hard)
g = sorted(C, key=lambda p: p['m'][hard] - p['m']['form'], reverse=True); show = lambda p: f"{p['q']} {p['m'][hard] - p['m']['form']:+.1f}"
print('largest gains', [show(p) for p in g[:4]], 'largest losses', [show(p) for p in g[-4:]])
for k in (1, 2): print(f'without the {k} best  ', verdict([p for p in C if p not in g[:k]], [p for p in L if p not in g[:k]], hard)); print(f'without the {k} worst ', verdict([p for p in C if p not in g[-k:]], [p for p in L if p not in g[-k:]], hard))
print('\nquarter   notice      results     lead  actual     form  form%  ' + hard + '%  won')
for p in P: print(f"{p['q']}   {p['fd']}  {p['rd']} {p['lead']:4}  {p['a']:8.1f} {p['form']:8.1f} {(p['form']/p['a']-1)*100:+6.1f} {(p[hard]/p['a']-1)*100:+7.1f}   {'yes' if p['m']['form'] < p['m'][hard] else ''}")
import statistics; b = sorted(p['lead'] for p in C); print('lead in days, counted: shortest', b[0], 'median', statistics.median(b), 'longest', b[-1])
