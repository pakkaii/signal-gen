"""Later checks, written before the first score was run and run after it was committed. They do not change the verdict."""
import collections, itertools, math, random, sys
from score import *
sys.stdout.reconfigure(encoding='utf-8')
ALL = [p for p in P if p >= (2018, 1) and p in F]
RA = {p: grade_a(p) for p in ALL}; S = flows(); M, Z, B = {}, {}, {}
for p in ALL:
    m, n, z, b = grade_b(p, S)
    if m: M[p], Z[p], B[p] = m, z, b
C = [p for p in ALL if p in M and out(p)]; order = ['too few', 'skip', 'build with caution', 'worth building']
def grade(X, R, ps, name=None):
    o = []
    for how in ('average', 'own'):
        h, hm, m, w, _ = compare(X, R, ps, how, name); w8 = [p for p in w if p in ps[-8:]]
        o.append((round(m, 1), round(hm, 1), len(w), len(w8), verdict(len(w), len(ps), len(w8), 8, m, hm), h))
    return o
print('1. days above the 30,000 limit in the counted quarters, share of days held')
for lab, f in (('all', lambda p: True), ('April to June', lambda p: p[1] == 2), ('January to March', lambda p: p[1] == 1), ('July to December', lambda p: p[1] > 2)):
    v = [S['H'][(p[0], *x)] for p in C if f(p) for x in days(p) if (p[0], *x) in S['H']]; print(f'   {lab}: {sum(x > CAP for x in v)} of {len(v)} days ({100 * sum(x > CAP for x in v) / len(v):.0f}%)')
print('2. other limits: ours, hardest rival, won, last 8')
for cap in (21600, 25000, 28000, 32000, 34500, None):
    X = {p: F[prev(p, 4)] * ratio(S['H'], p, prev(p, 4), cap=cap)[0] for p in C}; print('  ', cap, grade(X, RA, C))
print('3. rivals made of any two grade A rivals, half and half (hindsight)')
nm2 = list(RA[C[0]]); R2 = {p: {f'{a} + {b}': (RA[p][a] + RA[p][b]) / 2 for a, b in itertools.combinations(nm2, 2)} for p in C}
print('   pairs', len(R2[C[0]])); print('  ', grade(M, R2, C))
print('4. side versions and shorter forms against the hardest grade A rival')
for lab, G in (('side', Z), ('shorter', B)):
    for r in G[C[0]]:
        ps = [p for p in C if r in G[p]]; print('  ', lab, r, len(ps), grade({p: G[p][r] for p in ps}, RA, ps))
print('5. main rule corrected by last quarter\'s own miss, in full and by half (hindsight)')
for b in (1, .5):
    X = {p: M[p] * (F[prev(p)] / M[prev(p)]) ** b if prev(p) in M else M[p] for p in C}; print('  ', b, grade(X, RA, C))
print('6. how strongly output follows the flow: slope of log changes from a year before')
for lab, ps in (('counted', C), ('January to June', [p for p in C if p[1] < 3]), ('July to December', [p for p in C if p[1] > 2]), ('2020 to 2023', [p for p in M if not out(p)])):
    x = [math.log(M[p] / F[prev(p, 4)]) for p in ps]; y = [math.log(F[p] / F[prev(p, 4)]) for p in ps]
    r = sum(a * b for a, b in zip(x, y)) / math.sqrt(sum(a * a for a in x) * sum(b * b for b in y)); print(f'   {lab}: slope {sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x):.2f}, correlation through zero {r:.2f}, n {len(ps)}')
print('7. strength of the flow ratio fitted on earlier quarters only (hindsight idea)')
X = {}
for p in C:
    T = [(math.log(M[k] / F[prev(k, 4)]), math.log(F[k] / F[prev(k, 4)])) for k in M if k < p]
    s = sum(a * b for a, b in T) / sum(a * a for a, b in T) if len(T) >= 6 else 1
    X[p] = F[prev(p, 4)] * (M[p] / F[prev(p, 4)]) ** s
print('  ', grade(X, RA, C))
print('8. leaving out two quarters at a time: verdicts'); c = collections.Counter()
for a, b in itertools.combinations(C, 2):
    ps = [p for p in C if p not in (a, b)]; c[min([g[4] for g in grade(M, RA, ps)], key=order.index)] += 1
print('  ', dict(c))
print('9. release dates and leads (days from two days after quarter end)')
import datetime as dt
for r in csv.DictReader(open(D / 'reported.csv', encoding='utf-8')):
    p = (int(r['quarter'][:4]), int(r['quarter'][5]))
    if p in C:
        e = dt.date(p[0] + (p[1] == 4), 1 if p[1] == 4 else 3 * p[1] + 1, 1); print('  ', r['quarter'], r['release'], (dt.date.fromisoformat(r['release']) - e).days - 1, end=';')
print()
print('10. gauge at the dam itself (13290450) against the subtraction, days when both exist')
raw = collections.defaultdict(dict)
for f in sorted((D / 'dart').glob('dart_*.csv')):
    for l in f.read_text(encoding='utf-8', errors='replace').splitlines():
        q = l.strip().split(',')
        if len(q) == 7 and q[0].isdigit() and q[2] == '13290450' and q[6] not in ('NA', ''): raw[(int(q[0]), *map(int, q[1].split('-')))] = float(q[6])
for y in sorted({k[0] for k in raw}):
    k = [x for x in raw if x[0] == y and x in S['H']]
    if k: print(f'   {y}: {len(k)} days, subtraction over gauge {100 * (sum(S["H"][x] for x in k) / sum(raw[x] for x in k) - 1):+.1f}%')
