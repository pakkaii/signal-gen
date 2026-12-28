"""Independent review of the IDACORP hydropower test, 28 December 2026. Own code, written from frozen_choices.json; score.py is not imported.
Reads the local tables in data/. Prints averages, wins and checks, never the archive's, the forecast center's or the company's numbers by period."""
import csv, datetime as dt, hashlib, itertools, math, pathlib, re, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; avg = st.fmean

print('0. fingerprints'); bad = n = 0
for l in open(H / 'inputs_sha256.txt', encoding='utf-8'):
    s, f = l.split(maxsplit=1); n += 1; bad += hashlib.sha256((H / f.strip()).read_bytes()).hexdigest() != s
print(f'   {n} files, {bad} differ')

# a quarter is one running number: 4*year + quarter - 1
qn = lambda s: 4 * int(s[:4]) + int(s[-1]) - 1
yq = lambda t: (t // 4, t % 4 + 1)
rows = list(csv.DictReader(open(D / 'reported.csv', encoding='utf-8')))
rep = {qn(r['quarter']): float(r['value']) for r in rows}; rel = {qn(r['quarter']): dt.date.fromisoformat(r['release']) for r in rows}
rg = {qn(r['quarter']): (float(r['low']) * 1000, float(r['high']) * 1000) for r in csv.DictReader(open(D / 'outlook.csv', encoding='utf-8')) if r['low']}

g = {}
for f in (D / 'dart').glob('*.csv'):
    for l in open(f, encoding='utf-8'):
        c = l.strip().split(',')
        if len(c) == 7 and c[3] == 'flow_cfs' and c[6] != 'NA':
            m, d = c[1].split('-'); g[c[2], int(c[0]), int(m), int(d)] = float(c[6])
def out_of_dam(y, m, d):
    try: return g['13334300', y, m, d] - g['13317000', y, m, d] - g['13333000', y, m, d]
    except KeyError: return None
def cal(t):
    y, q = yq(t); a = dt.date(y, 3 * q - 2, 1); r = []
    while (a.month - 1) // 3 + 1 == q and a.year == y:
        if (a.month, a.day) != (2, 29): r.append((a.month, a.day))
        a += dt.timedelta(1)
    return r
def flow_ratio(t, cap=30000, now=1.0):
    y = yq(t)[0]; A = B = k = 0
    for md in cal(t):
        a, b = out_of_dam(y, *md), out_of_dam(y - 1, *md)
        if a is not None and b is not None: A += min(a * now, cap); B += min(b, cap); k += 1
    return A / B, k, len(cal(t))
own = {t: rep[t - 4] * flow_ratio(t)[0] for t in rep if t >= qn('2018Q1')}
C = sorted(t for t in own if not 2020 <= yq(t)[0] <= 2023)

# official forecasts, table read by column names; one table per issue date
def table(name):
    hd, o = None, {}
    for l in open(D / 'nwrfc' / name, encoding='utf-8', errors='replace'):
        c = l.strip().split(',')
        if c[0] == 'ID': hd = c
        if c[0] == 'BRNI1': o[c[2]] = dict(zip(hd, c))
    return o
def vol(T, q, col):
    v = lambda p: float(T[p][col])
    return {1: lambda: v('JAN-JUL') - v('APR-JUL'), 2: lambda: v('APR-JUL'), 3: lambda: v('APR-SEP') - v('APR-JUL'), 4: lambda: v('OCT-SEP') - v('JAN-SEP')}[q]()
T0 = {t: table(f'csv_{yq(t)[0]}-{3 * yq(t)[1] - 2:02d}-02.csv') for t in rep}
of = {t: vol(T0[t], yq(t)[1], '50%Fcst') for t in rep}; last = {t: vol(T0[t], yq(t)[1], 'PrevRO') for t in rep}; usual = {t: vol(T0[t], yq(t)[1], 'PeriodAvg') for t in rep}

def rivals(t):
    y, q = yq(t); F = rep; b, l = F[t - 4], F[t - 1]; gr = l / F[t - 5] if t - 5 in F else 1
    past = [F[k] for k in range(t - 1, min(F) - 1, -1)]; same = [F[k] for k in range(t - 4, min(F) - 1, -4)]
    A = {n: avg(past[:n]) for n in (3, 4, 6, 8)}
    R = {'last quarter': l, 'year ago': b, 'growth': b * gr, 'half growth': b * gr ** .5, 'mean year ago and growth': b * (1 + gr) / 2, 'mean year ago and last': (b + l) / 2,
         'same 2': avg(same[:2]), 'same 3': avg(same[:3]), 'same all': avg(same)}
    for n in A: R[f'last {n}'] = A[n]; R[f'year ago + last {n}'] = (b + A[n]) / 2
    fy = [z for z in range(2017, y)]; Y = lambda z: [F[4 * z + i] for i in range(4)]
    shares = [F[k] / avg(F[k - i] for i in range(4)) for k in range(t - 4, min(F) + 2, -4)]
    R['last 4 x season'] = A[4] * avg(shares) if shares else b
    an = l / avg([F[k] for k in range(t - 5, min(F) - 1, -4)] or [l]); R['same all x anomaly'] = avg(same) * an; R['same all x half anomaly'] = avg(same) * an ** .5
    r1, r2, r3 = of[t] / last[t], of[t] / of[t - 4], of[t] / usual[t]
    for n, r in (('volume', r1), ('forecast', r2)):
        for e in (1, .7, .5): R[f"official over last year's {n} ^{e}"] = b * r ** e
    R['same all x official over usual'] = avg(same) * r3; R['same all x official over usual ^0.5'] = avg(same) * r3 ** .5; R['last 4 x season x official ^0.5'] = R['last 4 x season'] * r3 ** .5
    ytd = sum(F[k] for k in range(4 * y, t)); sp = [Y(z)[q - 1] / sum(Y(z)[q - 1:]) for z in fy]; W = {}
    for w, nm in ((0, 'low'), (.25, 'quarter'), (.5, 'middle'), (1, 'high')):
        for s, sn in ((sp[-1], 'last split'), (avg(sp), 'mean split')):
            W[nm, sn] = ((rg[t][0] + w * (rg[t][1] - rg[t][0])) - ytd) * s if t in rg else b; R[f'company {nm}, {sn}'] = W[nm, sn]
    for nm in ('low', 'middle'):
        v = W[nm, 'last split']; R[f'company {nm} + year ago'] = (v + b) / 2; R[f'company {nm} + growth'] = (v + b * gr) / 2
        for n in A: R[f'company {nm} + last {n}'] = (v + A[n]) / 2
        R[f'official + company {nm}'] = (v + b * r1 ** .5) / 2
    R['official + growth'] = (b * r1 ** .5 + b * gr) / 2
    # added by the review: free of this quarter's flow
    N = {}; c = W['middle', 'last split'] / b; cl = W['low', 'last split'] / b
    for e in (.3, .5, .7): N[f'year ago x company middle over year ago ^{e}'] = b * max(c, .05) ** e; N[f'year ago x company low over year ago ^{e}'] = b * max(cl, .05) ** e
    for e in (.2, .3, .4): N[f"official over last year's forecast ^{e}"] = b * r2 ** e
    N['company middle, split by the official volumes'] = W['middle', 'mean split'] * r3 ** .5
    for e in (.3, .5): N[f'official ^{e} x growth ^{e}'] = b * r2 ** e * gr ** e; N[f'official ^{e} x company middle ^{e}'] = b * r2 ** e * max(c, .05) ** e
    N['mean of year ago, official half, company middle'] = (b + b * r2 ** .5 + W['middle', 'mean split']) / 3
    N['mean of official half, company middle, growth'] = (b * r2 ** .5 + W['middle', 'mean split'] + b * gr) / 3
    N['official half + company middle, mean split'] = (b * r2 ** .5 + W['middle', 'mean split']) / 2; N['official half + company low'] = (b * r2 ** .5 + W['low', 'last split']) / 2
    N['official half + same 3'] = (b * r2 ** .5 + avg(same[:3])) / 2; N['official half + last 4 x season'] = (b * r2 ** .5 + R['last 4 x season']) / 2
    if q == 4: N['fourth quarter: company middle less nine months, else official half'] = W['middle', 'last split']
    else: N['fourth quarter: company middle less nine months, else official half'] = b * r2 ** .5
    N['July on: company middle, else official half'] = W['middle', 'last split'] if q > 2 else b * r2 ** .5
    # the frozen text calls 'April to September less April to July' the forecast for July to September; it is August and September only. Tried instead: the whole April to September
    if q == 3:
        z = lambda k: float(T0[k]['APR-SEP']['50%Fcst']); x1, x2 = z(t) / float(T0[t]['APR-SEP']['PrevRO']), z(t) / z(t - 4)
    else: x1, x2 = r1, r2
    for e in (1, .7, .5, .3): N[f'summer by April to September: over volume ^{e}'] = b * x1 ** e; N[f'summer by April to September: over forecast ^{e}'] = b * x2 ** e
    return R, N
RV = {t: rivals(t) for t in own}

def loss(f, t, how, ps): return abs(f - rep[t]) / (rep[t] if how == 'own' else avg(rep[k] for k in ps)) * 100
def word(n, w, w8, a, h):
    if n < 12: return 'too few'
    if w / n >= .7 and w8 >= 5 and a < h: return 'worth building'
    return 'caution' if a <= .9 * h and 2 * w >= n else 'skip'
def judge(M, R, ps):
    o = []
    for how in ('average', 'own'):
        names = set.intersection(*(set(R[t]) for t in ps)); a = {k: avg(loss(R[t][k], t, how, ps) for t in ps) for k in names}; h = min(a, key=a.get)
        w = [abs(M[t] - rep[t]) < abs(R[t][h] - rep[t]) for t in ps]; m = avg(loss(M[t], t, how, ps) for t in ps)
        o.append((round(m, 1), round(a[h], 1), sum(w), sum(w[-8:]), word(len(ps), sum(w), sum(w[-8:]), m, a[h]), h))
    return o
RO = {t: RV[t][0] for t in RV}; RN = {t: RV[t][1] for t in RV}; RA = {t: {**RO[t], **RN[t]} for t in RV}

print('1. rebuilt: (our miss, hardest rival, won, won of last 8, word, rival), share of average quarter then of own quarter')
print('  ', len(C), 'quarters, days held at least', min(flow_ratio(t)[1] for t in C), ';', len(RO[C[0]]), 'rivals rebuilt of 64'); print('  ', judge(own, RO, C))
txt = (H / 'out_first.txt').read_text(encoding='utf-8'); d = []
for m in re.finditer(r'^(\d{4}Q\d) .*?main +([+-][\d.]+) +rival 1 +([+-][\d.]+)', txt, re.M):
    t = qn(m[1]); d.append(max(abs(100 * (own[t] / rep[t] - 1) - float(m[2])), abs(100 * (RO[t]["official over last year's forecast ^0.5"] / rep[t] - 1) - float(m[3]))))
print(f'   first output, quarter by quarter: {len(d)} compared, largest difference {max(d):.2f} points (rounding: 0.05)' if d else '   first output holds no quarter lines')
print('2. other turbine limits (hindsight; they never raise the word)')
for cap in list(range(15000, 40001, 2500)) + [21600, 34500]:
    r = judge({t: rep[t - 4] * flow_ratio(t, cap)[0] for t in C}, RO, C); print(f'   {cap}: {r[0][:5]} {r[1][:5]}')
w = 13; P = sum(math.comb(19, k) for k in range(w, 20)) / 2 ** 19; print(f'   chance of 13 or more of 19 by coin toss: {100 * P:.0f}%')
for how, h in zip(('average', 'own'), judge(own, RO, C)):
    print('   wins turned round, same misses:', how, {k: word(19, h[2] + k, h[3] + k, h[0], h[1]) for k in (1, -1, -2, -3, -4)})
c = {}
for x in C:
    ps = [t for t in C if t != x]; z = judge(own, RO, ps); k = ' / '.join(i[4] for i in z); c[k] = c.get(k, 0) + 1
print('   one quarter left out, words on the two measures:', c)
print('3. rivals added by the review'); print('   added:', len(RN[C[0]]), '; hardest of old and new:', judge(own, RA, C))
for how in ('average', 'own'):
    a = sorted((avg(loss(RA[t][k], t, how, C) for t in C), sum(abs(own[t] - rep[t]) < abs(RA[t][k] - rep[t]) for t in C), k) for k in RA[C[0]] if all(k in RA[t] for t in C)); print('  ', how, '; '.join(f'{x:.1f}% won {w} {k}' for x, w, k in a[:6]))
low = min((sum(abs(own[t] - rep[t]) < abs(RA[t][k] - rep[t]) for t in C), k) for k in RA[C[0]] if all(k in RA[t] for t in C)); print('   fewest wins against any single rival', low)
print('   issue dates of the official tables used:', sorted({(int(T0[t]['APR-JUL']['FcstDate'][5:7]), T0[t]['APR-JUL']['FcstDate'][8:]) for t in rep}))
q12 = [t for t in C if yq(t)[1] in (1, 2)]; L = {}
for t in q12:
    y, q = yq(t); T = table(f'csv_{y}-{3 * q + 1:02d}-02.csv'); L[t] = rep[t - 4] * vol(T, q, '50%Fcst') / vol(T, q, 'PrevRO')
print('   official table issued 2 days AFTER the quarter (it then holds this quarter\'s river), January to June quarters only,', len(q12), ':')
for how in ('average', 'own'): print('     ', how, f'{avg(loss(L[t], t, how, q12) for t in q12):.1f}% ; our rule {avg(loss(own[t], t, how, q12) for t in q12):.1f}%, won {sum(abs(own[t] - rep[t]) < abs(L[t] - rep[t]) for t in q12)}')
print('4. dates'); e = {t: dt.date(yq(t)[0] + (yq(t)[1] == 4), 3 * yq(t)[1] % 12 + 1, 2) for t in C}
v = {q: [(rel[t] - e[t]).days for t in C if yq(t)[1] == q] for q in (1, 2, 3, 4)}; print('   leads from the 2nd of the next month:', {q: (min(x), max(x)) for q, x in v.items()}, '; same-year-ago and last quarter in print by then:', all(rel[t - 1] <= e[t] or yq(t - 1)[0] in (2017, 2023) for t in C))
print('   all current flows wrong by one share, year-ago flows right:')
for s in (-.1, -.05, -.03, .03, .05): print(f'     {s:+.0%}', [x[:5] for x in judge({t: rep[t - 4] * flow_ratio(t, now=1 + s)[0] for t in C}, RO, C)])
print('5. years printed less nine months'); R = list(csv.DictReader(open(D / 'readings.csv', encoding='utf-8'))); G = {(r['quarter'], r['kind']): int(r['first_print']) for r in R}
print('   fourth quarters that match reported.csv:', sum(G[q, 'year'] - G[q, 'nine months'] == rep[qn(q)] for q, k in G if k == 'year'), 'of', sum(k == 'year' for q, k in G))

print('6. mean capped flow of five quarters by a plain second reading of the raw files (values not shown)')
bad = 0
for s in ('2018Q1', '2019Q2', '2024Q3', '2025Q1', '2026Q2'):
    y, q = int(s[:4]), int(s[5]); raw = {}
    for f in (D / 'dart').glob('*.csv'):
        for x in csv.reader(open(f, encoding='utf-8')):
            if len(x) == 7 and x[0] == str(y) and x[6] != 'NA' and (int(x[1].split('-')[0]) + 2) // 3 == q and x[1] != '2-29': raw.setdefault(x[1], {})[x[2]] = float(x[6])
    v = [min(30000, r['13334300'] - r['13317000'] - r['13333000']) for r in raw.values() if {'13334300', '13317000', '13333000'} <= set(r)]
    w = [min(30000, out_of_dam(y, *md)) for md in cal(qn(s)) if out_of_dam(y, *md) is not None]; bad += abs(avg(v) - avg(w)) > .01 or len(v) != len(w)
print('   quarters that differ:', bad, 'of 5')
