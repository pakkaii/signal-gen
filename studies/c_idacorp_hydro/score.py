"""Scores the rule fixed in frozen_choices.json: Idaho Power's hydropower output by quarter (thousand MWh) from river flow at Hells Canyon.
Reads data/reported.csv, data/outlook.csv, data/dart/*.csv, data/nwrfc/*.csv (all local). Prints shares and wins, never the company's or the archive's tables.
score.py          full score
score.py --rivals grade A rivals only (no river flow is read)"""
import collections, csv, math, pathlib, random, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
CAP = 30000.0
P = [(y, q) for y in range(2017, 2027) for q in (1, 2, 3, 4) if (y, q) <= (2026, 3)]
prev = lambda p, n=1: ((p[0] * 4 + p[1] - 1 - n) // 4, (p[0] * 4 + p[1] - 1 - n) % 4 + 1)
nm = lambda p: f'{p[0]}Q{p[1]}'
mean = lambda v: sum(v) / len(v)

# ---------- reported figures and the company's own outlook ----------
F = {}
for r in csv.DictReader(open(D / 'reported.csv', encoding='utf-8')): F[int(r['quarter'][:4]), int(r['quarter'][5])] = float(r['value'])
OUT = {}      # quarter forecast -> newest range for the year and the average year in print on the forecast date, million MWh
for r in csv.DictReader(open(D / 'outlook.csv', encoding='utf-8')):
    OUT[int(r['quarter'][:4]), int(r['quarter'][5])] = tuple(float(r[c]) if r[c] else None for c in ('low', 'high', 'average_year'))

# ---------- official seasonal forecasts, as issued on the 2nd of the quarter's first month ----------
def official():
    o = {}
    for f in sorted((D / 'nwrfc').glob('csv_*.csv')):
        y, m, d = f.stem[4:].split('-')
        if m not in ('01', '04', '07', '10') or int(d) > 5: continue
        t = {}; I = (5, 10, 9)
        for l in f.read_text(encoding='utf-8', errors='replace').splitlines():
            if l.startswith('ID,Location'):       # amendment 1: columns by name, the table got more columns in later years
                hd = l.strip().split(','); I = (hd.index('50%Fcst'), hd.index('PrevRO'), hd.index('PeriodAvg'))
            if 'BRNI1,' in l:
                c = l[l.index('BRNI1,'):].split(',')
                try: t[c[2]] = tuple(float(c[i]) for i in I)       # middle forecast, same period last year, usual volume
                except ValueError: pass
        q = (int(m) - 1) // 3 + 1
        a, b = {1: ('JAN-JUL', 'APR-JUL'), 2: ('APR-JUL', None), 3: ('APR-SEP', 'APR-JUL'), 4: ('OCT-SEP', 'JAN-SEP')}[q]
        if a in t and (b is None or b in t):
            o[int(y), q] = tuple(t[a][i] - (t[b][i] if b else 0) for i in range(3))
    return o
O = official()

# ---------- grade A rivals: nothing of this quarter's river flow ----------
def grade_a(p):
    y = F[prev(p, 4)]; l = F[prev(p)]; n5 = F.get(prev(p, 5)); g = l / n5 if n5 else 1.0
    past = [F[prev(p, i)] for i in range(1, 60) if prev(p, i) in F]
    same = [F[k] for k in ((p[0] - i, p[1]) for i in range(1, 12)) if k in F]
    R = {'last quarter': l, 'year ago': y, 'year ago x last growth': y * g, 'year ago x half last growth': y * math.sqrt(g)}
    R['half year ago, half with growth'] = (y + y * g) / 2; R['half year ago, half last quarter'] = (y + l) / 2
    R['same quarter, last 2 years'] = mean(same[:2]); R['same quarter, last 3 years'] = mean(same[:3]); R['same quarter, all years'] = seas = mean(same)
    A = {n: mean(past[:n]) for n in (3, 4, 6, 8)}
    for n in A: R[f'average of last {n}'] = A[n]; R[f'half year ago, half average of last {n}'] = (y + A[n]) / 2
    sh = [F[k] / mean([F[prev(k, i)] for i in range(4)]) for k in ((p[0] - i, p[1]) for i in range(1, 12)) if k in F and prev(k, 3) in F]
    R['average of last 4 x season'] = A[4] * mean(sh) if sh else y
    ps = [F[k] for k in ((prev(p)[0] - i, prev(p)[1]) for i in range(1, 12)) if k in F]
    an = l / mean(ps) if ps else 1.0
    R['all years x last anomaly'] = seas * an; R['all years x half last anomaly'] = seas * math.sqrt(an)
    # the company's own range for the year, newest in print, less the year to date
    lo, hi, avg = OUT.get(p, (None, None, None))
    ytd = sum(F[p[0], j] for j in range(1, p[1]))
    yrs = [z for z in range(p[0] - 1, 2016, -1) if all((z, j) in F for j in (1, 2, 3, 4))]
    rest = lambda z: F[z, p[1]] / sum(F[z, j] for j in range(p[1], 5))
    s1 = rest(yrs[0]); s2 = mean([rest(z) for z in yrs])
    rng = {}
    for w, t in ((0, 'low'), (.25, 'lower quarter'), (.5, 'middle'), (1, 'high')):
        for s, u in ((s1, "last year's split"), (s2, 'average split')):
            v = ((lo + w * (hi - lo)) * 1000 - ytd) * s if lo else y
            rng[t, u] = v; R[f"company range, {t}, {u}"] = v
    for t in ('low', 'middle'):
        v = rng[t, "last year's split"]
        R[f'half company range {t}, half year ago'] = (v + y) / 2; R[f'half company range {t}, half with growth'] = (v + y * g) / 2
        for n in A: R[f'half company range {t}, half average of last {n}'] = (v + A[n]) / 2
    if avg: R["company's average year x season"] = avg * 1000 * mean([F[z, p[1]] / sum(F[z, j] for j in (1, 2, 3, 4)) for z in yrs])
    else: R["company's average year x season"] = y
    # official forecast of the river's volume, issued as the quarter starts
    o = O.get(p); oy = O.get(prev(p, 4))
    r1 = o[0] / o[1] if o else 1.0; r2 = o[0] / oy[0] if o and oy else 1.0; r3 = o[0] / o[2] if o else 1.0
    for r, t in ((r1, 'over last year\'s volume'), (r2, 'over last year\'s forecast')):
        for b, u in ((1, 'full'), (.7, '0.7'), (.5, 'half')): R[f'year ago x official forecast {t}, {u}'] = y * r ** b
    R['all years x official forecast over usual'] = seas * r3; R['all years x official forecast over usual, half'] = seas * math.sqrt(r3)
    R['average of last 4 x season x official over usual, half'] = R['average of last 4 x season'] * math.sqrt(r3)
    of = y * math.sqrt(r1); R['half official (half strength), half with growth'] = (of + y * g) / 2
    R['half official (half strength), half company middle'] = (of + rng['middle', "last year's split"]) / 2
    R['half official (half strength), half company low'] = (of + rng['low', "last year's split"]) / 2
    for b, u in ((1, 'full'), (.5, 'half')):
        for k in ('year ago', 'half year ago, half with growth', "company range, middle, last year's split", "company range, low, last year's split"):
            R[f'official ({u}) in April to June, else {k}'] = y * r1 ** b if p[1] == 2 else R[k]
    # strengths fitted on earlier quarters only
    T = []
    for k in P:
        if k < p and prev(k, 4) in F and k in O:
            f5 = F.get(prev(k, 5)); T.append((math.log(F[k] / F[prev(k, 4)]), math.log(O[k][0] / O[k][1]), math.log(F[prev(k)] / f5) if f5 else 0.0))
    def slope(i): return sum(t[0] * t[i] for t in T) / sum(t[i] ** 2 for t in T)
    b1 = slope(1) if len(T) >= 6 else .5; b2 = slope(2) if len(T) >= 6 else .5
    R['year ago x official forecast, fitted'] = y * r1 ** b1; R['year ago x last growth, fitted'] = y * g ** b2
    if len(T) >= 8:
        a11 = sum(t[1] ** 2 for t in T); a22 = sum(t[2] ** 2 for t in T); a12 = sum(t[1] * t[2] for t in T)
        c1 = sum(t[0] * t[1] for t in T); c2 = sum(t[0] * t[2] for t in T); det = a11 * a22 - a12 ** 2
        u1, u2 = (c1 * a22 - c2 * a12) / det, (c2 * a11 - c1 * a12) / det
    else: u1 = u2 = .35
    R['year ago x official and last growth, fitted'] = y * r1 ** u1 * g ** u2
    return R

# ---------- river flow ----------
def flows():
    raw = collections.defaultdict(dict)
    for f in sorted((D / 'dart').glob('dart_*.csv')):
        for l in f.read_text(encoding='utf-8', errors='replace').splitlines():
            c = l.strip().split(',')
            if len(c) == 7 and c[0].isdigit() and c[6] not in ('NA', ''):
                m, d = map(int, c[1].split('-')); raw[int(c[0]), m, d][c[2]] = float(c[6])
    s = collections.defaultdict(dict)
    for k, v in raw.items():
        if all(x in v for x in ('13334300', '13317000', '13333000')): s['H'][k] = v['13334300'] - v['13317000'] - v['13333000']
        for n, x in (('W', '13269000'), ('S', '13317000'), ('A', '13334300')):
            if x in v: s[n][k] = v[x]
    return s

QL = {1: 90, 2: 91, 3: 92, 4: 92}; MD = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def days(p):      # calendar days of the quarter without 29 February
    return [(m, d) for m in range(3 * p[1] - 2, 3 * p[1] + 1) for d in range(1, MD[m - 1] + 1)]
def ratio(s, p, k, cap=CAP, first=None, drop=0):
    ds = days(p); ds = ds[:len(ds) - drop] if drop else ds
    if first: ds = [x for x in ds if x[0] < 3 * p[1] - 2 + first]
    ds = [x for x in ds if (p[0], *x) in s and (k[0], *x) in s]
    c = lambda v: min(v, cap) if cap else v
    return (sum(c(s[(p[0], *x)]) for x in ds) / sum(c(s[(k[0], *x)]) for x in ds), len(ds)) if ds else (None, 0)
def level(s, p, cap=CAP):
    v = [min(s[(p[0], *x)], cap) if cap else s[(p[0], *x)] for x in days(p) if (p[0], *x) in s]
    return mean(v) if len(v) >= .75 * QL[p[1]] else None

def grade_b(p, S):
    y = F[prev(p, 4)]; k = prev(p, 4); r, n = ratio(S['H'], p, k)
    if n < .75 * QL[p[1]]: return None, n, {}, {}
    main = y * r; Z = {}; B = {}
    Z['damped: 0.3 steady + 0.7 by the flow'] = y * (.3 + .7 * r)
    w = ratio(S['W'], p, k)[0]
    if w: Z['0.7 Hells Canyon + 0.3 Weiser gauge'] = y * (.7 * r + .3 * w); B['Weiser gauge only'] = y * w
    B['no turbine limit'] = y * ratio(S['H'], p, k, cap=None)[0]
    B['Anatone gauge as it stands, no limit'] = y * ratio(S['A'], p, k, cap=None)[0]
    B['Salmon river next door, no limit'] = y * ratio(S['S'], p, k, cap=None)[0]
    a = level(S['H'], p); b = level(S['H'], prev(p))
    if a and b: B['last quarter x flow over last quarter'] = F[prev(p)] * a / b
    L = [(F[prev(p, i)], level(S['H'], prev(p, i))) for i in range(1, 5)]
    if a and all(x[1] for x in L): B['output per flow of the last 4 quarters x flow'] = a * sum(x[0] for x in L) / sum(x[1] for x in L)
    B['first month only'] = y * ratio(S['H'], p, k, first=1)[0]; B['first two months only'] = y * ratio(S['H'], p, k, first=2)[0]
    B['last 3 days left out'] = y * ratio(S['H'], p, k, drop=3)[0]; B['last 10 days left out'] = y * ratio(S['H'], p, k, drop=10)[0]
    return main, n, Z, B

# ---------- scoring ----------
def miss(f, p, ps, how): return abs(f - F[p]) / (F[p] if how == 'own' else mean([F[k] for k in ps])) * 100
def verdict(w, n, w8, n8, m, h):
    if n < 12: return 'too few'
    if w >= .7 * n and w8 >= 5 and m < h: return 'worth building'
    return 'build with caution' if m <= .9 * h and w >= n / 2 else 'skip'
def compare(M, R, ps, how, name=None):
    """M: quarter->forecast; R: quarter->{rival: forecast}; hardest = smallest average miss on ps"""
    names = [name] if name else [r for r in R[ps[0]] if all(r in R[p] for p in ps)]
    av = {r: mean([miss(R[p][r], p, ps, how) for p in ps]) for r in names}
    h = min(av, key=av.get); wins = [p for p in ps if abs(M[p] - F[p]) < abs(R[p][h] - F[p])]
    return h, av[h], mean([miss(M[p], p, ps, how) for p in ps]), wins, av
def show(t, M, R, ps, name=None):
    if not ps: return print(t, 'no quarters')
    for how in ('average', 'own'):
        h, hm, m, w, _ = compare(M, R, ps, how, name); l8 = ps[-8:]
        print(f'{t:44s} n={len(ps):2d}  share of {how + " quarter":16s} ours {m:5.1f}%  hardest {hm:5.1f}%  won {len(w):2d}  last 8: {len([p for p in w if p in l8])}  [{h}]')

out = lambda p: not 2020 <= p[0] <= 2023
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ALL = [p for p in P if p >= (2018, 1) and p in F and prev(p, 4) in F and prev(p) in F]
    RA = {p: grade_a(p) for p in ALL}; C0 = [p for p in ALL if out(p)]
    if '--rivals' in sys.argv:
        for how in ('average', 'own'):
            av = {r: mean([miss(RA[p][r], p, C0, how) for p in C0]) for r in RA[C0[0]]}
            print(f'\ngrade A rivals on {len(C0)} quarters, share of {how} quarter')
            for r in sorted(av, key=av.get): print(f'  {av[r]:5.1f}%  {r}')
        sys.exit()
    S = flows(); M, Z, B, N = {}, {}, {}, {}
    for p in ALL:
        m, n, z, b = grade_b(p, S); N[p] = n
        if m: M[p], Z[p], B[p] = m, z, b
    C = [p for p in C0 if p in M]
    print('counted quarters', len(C), '; left out for missing flow days:', [nm(p) for p in C0 if p not in M]); print('grade A rivals:', len(RA[C[0]]))
    print('\n== GRADE A: main rule against the hardest forecast without river flow ==')
    V = []
    for how in ('average', 'own'):
        h, hm, m, w, av = compare(M, RA, C, how); w8 = [p for p in w if p in C[-8:]]
        v = verdict(len(w), len(C), len(w8), 8, m, hm); V.append(v)
        flip = verdict(len(w) - 1, len(C), len(w8) - 1, 8, m, hm)
        print(f'share of {how} quarter: ours {m:.1f}%, hardest {hm:.1f}% [{h}], won {len(w)} of {len(C)}, last 8 {len(w8)}: {v}; with one win of the last 8 turned round: {flip}')
        print('   next hardest: ' + '; '.join(f'{r} {av[r]:.1f}%' for r in sorted(av, key=av.get)[1:6]))
        print('   fewest wins against any rival:', min((len([p for p in C if abs(M[p] - F[p]) < abs(RA[p][r] - F[p])]), r) for r in av))
    order = ['too few', 'skip', 'build with caution', 'worth building']; low = min(V, key=order.index)
    print('LOWER VERDICT:', low, '; after the cap for quarters seen beforehand:', 'build with caution' if low == 'worth building' else low)
    print('\n== GRADE B: main rule against its shorter forms, which use river flow =='); 
    for how in ('average', 'own'):
        h, hm, m, w, av = compare(M, B, C, how); w8 = [p for p in w if p in C[-8:]]
        print(f'share of {how} quarter: ours {m:.1f}%, hardest {hm:.1f}% [{h}], won {len(w)} of {len(C)}, last 8 {len(w8)}: {verdict(len(w), len(C), len(w8), 8, m, hm)}')
        for r in sorted(av, key=av.get): print(f'      {av[r]:5.1f}%  {r}; main rule won {len([p for p in C if abs(M[p]-F[p]) < abs(B[p][r]-F[p])])}')
    print('\nside versions (never decide)')
    for r in Z[C[0]]:
        ps = [p for p in C if r in Z[p]]; show(r, {p: Z[p][r] for p in ps}, RA, ps)
    print('\n== quarter by quarter: main rule and the hardest rivals, miss in % of the quarter (+ = forecast too high) ==')
    ha, ho = compare(M, RA, C, 'average')[0], compare(M, RA, C, 'own')[0]; print('rival 1:', ha, '| rival 2:', ho)
    for p in ALL:
        if p in M: print(f'{nm(p)} {"counted" if p in C else "2020-23"} days {N[p]:2d}  main {100*(M[p]/F[p]-1):+6.1f}  rival 1 {100*(RA[p][ha]/F[p]-1):+6.1f}  rival 2 {100*(RA[p][ho]/F[p]-1):+6.1f}  year ago {100*(F[prev(p,4)]/F[p]-1):+6.1f}')
    print('\n== other views (hardest rival picked again on each set; sets under 12 decide nothing) ==')
    SEEN = {(y, q) for y in (2018, 2019, 2024, 2025, 2026) for q in (1, 2, 3)} | {(2024, 4), (2025, 4)}; SEEN.discard((2026, 3))
    show('2020 to 2023, not counted', M, RA, [p for p in ALL if p in M and not out(p)]); show('all quarters', M, RA, [p for p in ALL if p in M])
    show('since 2024', M, RA, [p for p in C if p[0] >= 2024]); show('2018 and 2019', M, RA, [p for p in C if p[0] < 2020])
    show('April to June', M, RA, [p for p in C if p[1] == 2]); show('January to June', M, RA, [p for p in C if p[1] < 3]); show('July to December', M, RA, [p for p in C if p[1] > 2])
    show('without fourth quarters', M, RA, [p for p in C if p[1] != 4]); show('without April to June', M, RA, [p for p in C if p[1] != 2])
    show('not seen beforehand', M, RA, [p for p in C if p not in SEEN])
    print('\nleave one out: verdicts'); c = collections.Counter()
    for x in C:
        ps = [p for p in C if p != x]; vs = []
        for how in ('average', 'own'):
            h, hm, m, w, _ = compare(M, RA, ps, how); vs.append(verdict(len(w), len(ps), len([p for p in w if p in ps[-8:]]), 8, m, hm))
        c[min(vs, key=order.index)] += 1
    print(dict(c))
    d = [p for p in C if F[p] != F[prev(p)]]
    print('direction against last quarter right:', sum((M[p] > F[prev(p)]) == (F[p] > F[prev(p)]) for p in d), 'of', len(d), '; against a year ago:', sum((M[p] > F[prev(p, 4)]) == (F[p] > F[prev(p, 4)]) for p in C), 'of', len(C))
    random.seed(1)
    for e in (.03, .05):
        c = collections.Counter()
        for _ in range(500):
            X = {p: M[p] * random.gauss(1, e) for p in C}; vs = []
            for how, h in (('average', ha), ('own', ho)):
                _, hm, m, w, _ = compare(X, RA, C, how, h); vs.append(verdict(len(w), len(C), len([p for p in w if p in C[-8:]]), 8, m, hm))
            c[min(vs, key=order.index)] += 1
        print(f'random error of {e:.0%} in the flow ratio, 500 trials:', dict(c))
