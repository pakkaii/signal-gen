"""Independent review of studies/c_evergreen_marine. Own code, written from frozen_choices.json; score.py is not imported.
Inputs: figures.csv, shares.csv, periods.csv (only for the comparison), data/ (oil, currency), ../daily_sources (monthly revenue file)."""
import csv, datetime as dt, gzip, glob, html, json, math, re
import openpyxl
D = dt.date.fromisoformat
rows = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
MON = dict(zip('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(), range(1, 13)))

class Q(int):                                   # quarter number: 4 x year + (quarter - 1)
    @classmethod
    def of(c, s): return c(int(s[:4]) * 4 + int(s[-1]) - 1)
    def __sub__(a, n): return Q(int(a) - n)
    def __str__(a): return f'{int(a) // 4}Q{int(a) % 4 + 1}'
    def months(a): return [(int(a) // 4, int(a) % 4 * 3 + k) for k in (1, 2, 3)]
    def fdate(a): n = int(a) + 1; return dt.date(n // 4, n % 4 * 3 + 1, 11)
    def year(a): return int(a) // 4

# --- oil and currency, read again from the source files
oil = {}
for r in openpyxl.load_workbook('data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True):
    m = re.match(r'^(\d{4})M(\d\d)$', str(r[0]))
    if m: oil[int(m[1]), int(m[2])] = float(r[1])
def oilq(q, lag=1):
    y, m = q.months()[2]; k = y * 12 + m - 1 - lag
    return sum(oil[(k - i) // 12, (k - i) % 12 + 1] for i in range(3)) / 3
txt = html.unescape(re.sub(r'<[^>]+>', ' ', open('data/h10_twd.htm', encoding='utf-8', errors='replace').read()))
rate = {}
for d, m, y, v in re.findall(r'(\d{1,2})-([A-Z]{3})-(\d\d)\s+([\d.]+)', txt):
    y = int(y) + (1900 if int(y) > 60 else 2000); rate.setdefault((y, (MON[m] + 2) // 3), []).append(float(v))
usd = lambda q: sum(rate[q.year(), int(q) % 4 + 1]) / len(rate[q.year(), int(q) % 4 + 1])

# --- fuel share. LATE: two decks filed under March dates hold April data (see review.md), so they were not in print on 11 April
SH = [(D(r['printed']), float(r['fuel_share_pct']) / 100, r['source']) for r in rows('shares.csv')]
LATE = {'2024-03-15': '2024-04-16', '2026-03-15': '2026-04-16'}
SHfix = [(D(LATE.get(d.isoformat(), d.isoformat())), s, w) for d, s, w in SH]
def share(q, table):
    f = max(q.fdate(), dt.date(2014, 4, 11)); own = [x for x in table if x[2] == 'evergreen' and x[0] < f]
    return sorted(own or [x for x in table if x[0] < f])[-1][1]

FIG = {}
for r in rows('figures.csv'):
    FIG.setdefault(r['company'], {})[Q.of(r['period'])] = dict(R=float(r['revenue']), C=float(r['cost']), pr=D(r['printed']), first=r['kind'] == 'first print')
b0 = lambda xy: sum(x * y for x, y in xy) / sum(x * x for x, _ in xy)
L = math.log

def forecasts(co, table=SH, oil_lag=1, drop_breaks=False, bfix=None):
    f = FIG[co]; G = lambda q: 100 * (1 - f[q]['C'] / f[q]['R']); out = {}
    ms = lambda q, s: f[q - 1]['C'] * usd(q) / usd(q - 1) * (1 + s * (oilq(q, oil_lag) / oilq(q - 1, oil_lag) - 1))
    for q in sorted(f):
        p = q - 1
        if not (f[q]['first'] and p in f and f[p]['first']): continue
        assert f[p]['pr'] < q.fdate(), f'{co} {q}: last report not in print'
        R, s, o = f[q]['R'], share(q, table), {}
        mg = lambda c: 100 * (1 - c / R)
        o['MAIN'] = mg(ms(q, s)); o['S2_dollar_only'] = mg(ms(q, 0)); o['S1_fuel_only'] = mg(ms(q, s) * usd(p) / usd(q))
        past = [h for h in f if h < q and h - 1 in f]              # every pair ends at last quarter or before
        assert all(h <= p for h in past)
        use = [h for h in past if not (drop_breaks and str(h) == '2019Q1')]
        if len(past) >= 4:
            o['b'] = b0([(L(f[h]['R'] / f[h - 1]['R']), L(f[h]['C'] / f[h - 1]['C'])) for h in use])
            bs = b0([(L(f[h]['R'] / usd(h) / f[h - 1]['R'] * usd(h - 1)), L(f[h]['C'] / ms(h, share(h, table)))) for h in use])
            o['part_moving'] = mg(f[p]['C'] * (R / f[p]['R']) ** (o['b'] if bfix is None else bfix))
            o['S3_volume'] = mg(ms(q, s) * (R / usd(q) / f[p]['R'] * usd(p)) ** bs)
        o['last_quarter'] = G(p); o['obvious'] = mg(f[p]['C'])
        if q - 4 in f: o['year_ago'] = G(q - 4)
        if q - 2 in f: o['last_plus_change'] = 2 * G(p) - G(q - 2)
        # reviewer's own simple forecasts
        if all(q - k in f for k in (1, 2, 3, 4)): o['r_avg4_margin'] = sum(G(q - k) for k in (1, 2, 3, 4)) / 4       # no early revenue
        if q - 2 in f: o['r_avg2_margin'] = (G(p) + G(q - 2)) / 2                                                   # no early revenue
        if all(q - k in f for k in (1, 2)): o['r_avg2_cost'] = mg((f[p]['C'] + f[q - 2]['C']) / 2)                   # known revenue
        o['r_half_moving'] = mg(f[p]['C'] * (R / f[p]['R']) ** .5)                                                   # known revenue, no fit
        o['r_mid_last_obvious'] = (o['last_quarter'] + o['obvious']) / 2                                             # known revenue, no fit
        o['actual'] = G(q); o['lead'] = (f[q]['pr'] - q.fdate()).days; o['s'] = s; out[q] = o
    return out

def cmp(F, qs, a, b):
    qs = [q for q in qs if a in F[q] and b in F[q]]; e = lambda q, n: abs(F[q][n] - F[q]['actual'])
    if not qs: return None
    return len(qs), sum(e(q, a) for q in qs) / len(qs), sum(e(q, b) for q in qs) / len(qs), sum(e(q, a) < e(q, b) for q in qs)
def show(name, x): print(f'  {name:44s}' + ('none' if x is None else f'n={x[0]:2d}  miss {x[1]:5.2f} against {x[2]:5.2f}   won {x[3]}'))
sets = lambda F: [q for q in F if not 2020 <= q.year() <= 2023 and str(q) != '2019Q1']
RIV = ['last_quarter', 'year_ago', 'last_plus_change', 'obvious', 'part_moving']

print('1. REBUILD against periods.csv')
P = {(r['company'], r['period']): r for r in rows('periods.csv')}; n = bad = 0; lost = []
for co in FIG:
    F = forecasts(co)
    for q, o in F.items():
        r = P.pop((co, str(q)))
        for a, b in [('actual_margin_pct', 'actual'), ('lead_days', 'lead')] + [(k, k) for k in ['MAIN', 'S1_fuel_only', 'S2_dollar_only', 'S3_volume'] + RIV]:
            if (r[a] == '') != (b not in o): lost.append((co, str(q), a)); continue
            if r[a] != '': n += 1; bad += abs(float(r[a]) - o[b]) > .00501
print(f'  {n} values compared, {bad} differ, {len(lost)} present on one side only, {len(P)} rows not rebuilt')

E = forecasts('evergreen'); C = sets(E); SEEN = {Q.of(x) for x in json.load(open('frozen_choices.json', encoding='utf-8'))['seen_sets_for_the_scorer']['evergreen']}
GRP = [('counted', C), ('last 8', C[-8:]), ('2014 to 2019', [q for q in C if q.year() < 2020]), ('2024 on', [q for q in C if q.year() > 2023]), ('unseen', [q for q in C if q not in SEEN]),
       ('2020 to 2023, not counted', [q for q in E if 2020 <= q.year() <= 2023])]
print('\n2. EVERGREEN, main formula against each rival (all counted quarters)')
for r in RIV: show(r, cmp(E, C, 'MAIN', r))
print('  against part_moving, by group')
for g, qs in GRP: show('  ' + g, cmp(E, qs, 'MAIN', 'part_moving'))
for co in ('wan_hai', 'yang_ming'):
    F = forecasts(co)
    for r in ('obvious', 'part_moving'): show(f'{co}, {r}', cmp(F, sets(F), 'MAIN', r))

print('\n3. THE RIVAL ITSELF (information only): costs partly moving with KNOWN revenue, against forecasts without early revenue')
for r in ('last_quarter', 'year_ago', 'last_plus_change', 'r_avg2_margin', 'r_avg4_margin'):
    print(' ', r)
    for g, qs in GRP: show('  ' + g, cmp(E, qs, 'part_moving', r))
print('  main formula and the obvious version against last_quarter')
for a in ('MAIN', 'obvious', 'S3_volume'):
    for g, qs in GRP[:4]: show(f'  {a}, {g}', cmp(E, qs, a, 'last_quarter'))
for co in ('wan_hai', 'yang_ming'):
    F = forecasts(co)
    for r in ('last_quarter', 'year_ago'): show(f'{co}: part_moving against {r}', cmp(F, sets(F), 'part_moving', r))
print('  slope b used: ' + ' '.join(f'{q}:{E[q]["b"]:.2f}' for q in C))
A = [abs(E[q]['part_moving'] - E[q]['actual']) - abs(E[q]['last_quarter'] - E[q]['actual']) for q in C]
print('  part_moving against last_quarter, leave one out: miss gap', f'{min((sum(A) - a) / 32 for a in A):.2f} to {max((sum(A) - a) / 32 for a in A):.2f};', 'wins of 32:', sorted({sum(x < 0 for x in A) - (a < 0) for a in A}))

print('\n4. HARDER SIMPLE FORECASTS nobody named, main formula against each')
for r in ('r_half_moving', 'r_mid_last_obvious', 'r_avg2_cost', 'r_avg2_margin', 'r_avg4_margin'): show(r, cmp(E, C, 'MAIN', r))

print('\n5. LEASE CHANGE (January to March 2019)')
show('with 2019Q1 counted', cmp(E, sorted(C + [Q.of('2019Q1')]), 'MAIN', 'part_moving'))
F2 = forecasts('evergreen', drop_breaks=True); show('2019Q1 pair left out of the slopes', cmp(F2, C, 'MAIN', 'part_moving'))
show('  same, volume version', cmp(F2, C, 'S3_volume', 'part_moving'))
yr = [Q.of(x) for x in ('2019Q2', '2019Q3', '2019Q4')]
show('without 2019Q2 to Q4 as well', cmp(E, [q for q in C if q not in yr], 'MAIN', 'part_moving'))
hk = [Q.of('2018Q4')]; show('without 2018Q4 (purchase of Hatsu HK)', cmp(E, [q for q in C if q not in hk], 'MAIN', 'part_moving'))
o = E[Q.of('2019Q1')]; f = FIG['evergreen'][Q.of('2019Q1')]
print(f"  2019Q1: actual {o['actual']:.2f}, main {o['MAIN']:.2f}, part_moving {o['part_moving']:.2f}. Rise in finance costs on a year before (1,334,684 less 380,014) = {100 * (1334684 - 380014) / f['R']:.1f} points of revenue")

print('\n6. FUEL SHARES NOT IN PRINT ON THE DAY (two decks moved to 16 April)')
for co in FIG:
    X, Y = forecasts(co), forecasts(co, SHfix); ch = [q for q in X if X[q]['s'] != Y[q]['s']]
    for q in ch: print(f"  {co} {q}: share {X[q]['s']:.2f} to {Y[q]['s']:.2f}, main {X[q]['MAIN']:.2f} to {Y[q]['MAIN']:.2f}, actual {X[q]['actual']:.2f}")
    show(f'{co}, corrected, against part_moving', cmp(Y, sets(Y), 'MAIN', 'part_moving')); show(f'{co}, corrected, against obvious', cmp(Y, sets(Y), 'MAIN', 'obvious'))
Y = forecasts('evergreen', SHfix); show('evergreen last 8, corrected', cmp(Y, C[-8:], 'MAIN', 'part_moving')); show('evergreen volume version, corrected', cmp(Y, C, 'S3_volume', 'part_moving'))

print('\n7. FRAGILITY')
e = lambda q, n: abs(E[q][n] - E[q]['actual'])
def word(F, qs, a='MAIN', b='part_moving'):
    k, m, r, w = cmp(F, qs, a, b); l8 = cmp(F, qs[-8:], a, b)[3]
    return 'worth building' if k >= 12 and w >= .7 * k and l8 >= 5 and m < r else 'caution' if m <= .9 * r and w >= k / 2 else 'skip'
W = [word(E, [q for q in C if q != x]) for x in C]; print('  leave one out, verdict words:', {w: W.count(w) for w in set(W)}, ' smallest gap', f"{min(sum(e(q, 'MAIN') - e(q, 'part_moving') for q in C if q != x) / 32 for x in C):.2f}", 'points behind')
print('  leave two out:', {w: k for w, k in __import__('collections').Counter(word(E, [q for q in C if q not in (x, y)]) for i, x in enumerate(C) for y in C[:i]).items()})
for lag in (0, 1, 2, 3): show(f'oil lag {lag} months (0 needs a later print)', cmp(forecasts('evergreen', oil_lag=lag), C, 'MAIN', 'part_moving'))
for k in (.5, .75, 1.25, 1.5):
    T = [(d, s * k, w) for d, s, w in SH]; show(f'fuel share x {k}', cmp(forecasts('evergreen', T), C, 'MAIN', 'part_moving'))
for b in (.1, .2, .3, .4, .5, .6): show(f'rival with b fixed at {b}', cmp(forecasts('evergreen', bfix=b), C, 'MAIN', 'part_moving'))
print('  verdict word for the frozen side versions against the same rival:', {a: word(E, C, a) for a in ('S1_fuel_only', 'S2_dollar_only', 'S3_volume')})
print('  word part_moving would have earned against the forecasts without early revenue (AFTER the fact, not a verdict):', {r: word(E, C, 'part_moving', r) for r in ('last_quarter', 'year_ago', 'last_plus_change', 'r_avg2_margin')})

print('\n8. MONTHLY REVENUE against reported revenue')
want = {'2603': 'evergreen', '2609': 'yang_ming', '2615': 'wan_hai'}
for f in sorted(glob.glob('../daily_sources/data/taiwan_monthly_revenue/*.gz')):
    for r in json.loads(gzip.open(f).read().decode('utf-8-sig')):
        v = list(r.values())
        if len(v) > 11 and v[2] in want:
            co = want[v[2]]; nine = int(v[10]) - int(v[5]) - int(v[6]); rep = sum(FIG[co][Q.of(f'2026Q{k}')]['R'] for k in (1, 2, 3))
            ly = int(v[11]) - int(v[7]); r9 = sum(FIG[co][Q.of(f'2025Q{k}')]['R'] for k in (1, 2, 3))
            print(f'  {f[-18:-8]} {co:10s} month {v[1]}: Jan-Nov less Oct and Nov {nine:,} against reported nine months {rep:,.0f}, gap {nine - rep:,.0f}.'
                  f' Last year: Jan-Oct {ly:,} less reported nine months leaves October {ly - r9:,.0f}; full year less Jan-Nov leaves December {sum(FIG[co][Q.of(f"2025Q{k}")]["R"] for k in (1, 2, 3, 4)) - int(v[11]):,.0f}')

print('\n9. DATES')
ld = {q: E[q]['lead'] for q in C}; print('  leads Jan-Sep', min(v for q, v in ld.items() if q % 4 != 3), max(v for q, v in ld.items() if q % 4 != 3), ' Oct-Dec', min(v for q, v in ld.items() if q % 4 == 3), max(v for q, v in ld.items() if q % 4 == 3))
ev = [r for r in rows('figures.csv') if r['company'] == 'evergreen' and r['kind'] == 'first print']
print('  dates marked as read in the report:', [r['period'] for r in ev if r['date_note'].startswith('date read')])
print('  report dates that fall on a weekend:', [(r['company'], r['period'], r['printed']) for r in rows('figures.csv') if D(r['printed']).weekday() > 4 and r['kind'] == 'first print'])
print('  latest H.10 year/quarter read', max(rate), ' latest oil month', max(oil))
