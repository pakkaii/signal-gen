"""Largo: scorer, fixed before the figures were collected. Reads data/*.csv (kept local), prints scores only.
figures.csv q,cur,sales,revenue,sales_ya,release   signals.csv q,fob,kg,sold,notice,sold_later,made,fx   benchmark.csv q,usd_lb
guide.csv q,tonnes,kind(sold|made)   revguide.csv q,value"""
import csv, itertools, sys
from statistics import mean, median
D = 'data/'
def rd(f): return {r['q']: r for r in csv.DictReader(open(D + f, encoding='utf8'))}
def num(x): return float(x) if x not in ('', None) else None
F, S, B, G, RG = rd('figures.csv'), rd('signals.csv'), rd('benchmark.csv'), rd('guide.csv'), rd('revguide.csv')
def add(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 + k
    return f'{n // 4}Q{n % 4 + 1}'
def day10(q): n = add(q, 1); return f"{n[:4]}-{ {'1': '01', '2': '04', '3': '07', '4': '10'}[n[5]]}-10"
fx = {q: num(r['fx']) or 1 for q, r in S.items()}
bench = {q: num(r['usd_lb']) for q, r in B.items() if num(r['usd_lb'])}
price = {q: num(r['fob']) / num(r['kg']) for q, r in S.items() if num(r['kg'])}
exp = {q: num(r['kg']) / 1000 for q, r in S.items() if num(r['kg'])}
FIG = 'sales'
def notice(q):
    r = S[q]
    return bool(num(r['sold'])) and r['notice'] <= F[q]['release'] and days(r['notice'], F[q]['release']) >= 5
def days(a, b):
    import datetime as d; return (d.date.fromisoformat(b) - d.date.fromisoformat(a)).days
def fdate(q): return max(day10(q), S[q]['notice']) if notice(q) else day10(q)
def actual(q):
    r = F[q]; return num(r[FIG])
def hist(q, i):
    """value of past quarter i in print on the forecast date of q, in the currency of q"""
    t = fdate(q); r = F.get(i)
    if r is None or r['release'] > t: return None
    v, later = None, F.get(add(i, 4))
    if FIG == 'sales':
        v = num(r['sales'])
        if v is None and later and later['release'] <= t: v = num(later['sales_ya'])
    if v is None: v = num(r['revenue'])
    if v is not None and r['cur'] != F[q]['cur']: v = v / fx[i] if r['cur'] == 'CAD' else v * fx[i]
    return v
def rate(q, i): return (fx[q], fx[i]) if F[q]['cur'] == 'CAD' else (1, 1)
def soldp(i): return num(S[i]['sold']) or num(S[i]['sold_later'])
def ratio(q, vol, pr, n=4):
    a = b = 0; k = 0
    for j in range(1, n + 1):
        i = add(q, -j)
        if i not in S: continue
        h, v, p = hist(q, i), vol(i), pr(i)
        if h is None or not v or not p: continue
        a += h; b += v * p * rate(q, i)[1]; k += 1
    return (a / b, k) if b else (None, 0)
def use_sold(q): return notice(q) and sum(1 for j in range(1, 5) if add(q, -j) in S and soldp(add(q, -j))) >= 2
def model(q, pr, n=4):
    f0 = rate(q, q)[0]
    if use_sold(q):
        r, k = ratio(q, soldp, pr, n)
        if r and pr(q): return num(S[q]['sold']) * pr(q) * f0 * r
    r, k = ratio(q, lambda i: exp.get(i), pr, n)
    return exp[q] * pr(q) * f0 * r if r and pr(q) and exp.get(q) else None
P = lambda i: price.get(i)
ONE = lambda i: 1.0
BM = lambda i: bench.get(i)
def lagP(q):
    return (lambda i: price.get(add(i, -1)) if i >= '2020Q2' else price.get(i))
def made(q, pr, n=4):
    r, k = ratio(q, lambda i: num(S[i]['made']), pr, n); m = num(S[q]['made'])
    return m * pr(q) * rate(q, q)[0] * r if r and m and pr(q) else None
def step(q, i, e, src=bench):
    if not e: return 1.0
    a, b = rate(q, i)
    return ((src[q] / src[i]) ** e if q in src and i in src else 1.0) * (a / b)
def past(q, j, e, src=bench):
    h = hist(q, add(q, -j)); return None if h is None else h * step(q, add(q, -j), e, src)
def avg(q, n, e, src=bench):
    x = [past(q, j, e, src) for j in range(1, n + 1)]; x = [v for v in x if v is not None]
    return mean(x) if x else None
def base(q, e):
    o = {'L1': past(q, 1, e), 'YA': past(q, 4, e)}
    for n in (3, 4, 6, 8): o[f'M{n}'] = avg(q, n, e)
    y5 = past(q, 5, e); o['YAG'] = o['YA'] * o['L1'] / y5 if o['YA'] and y5 else o['L1']
    g = G.get(q); o['GD'] = o['M4']
    if g and num(g['tonnes']):
        vol = soldp if g['kind'] == 'sold' else (lambda i: num(S[i]['made']))
        a = b = 0
        for j in range(1, 5):
            i = add(q, -j); h = past(q, j, e); v = vol(i) if i in S else None
            if h and v: a += h; b += v
        if b: o['GD'] = num(g['tonnes']) * a / b
    return o
def rivals(q):
    out = {}
    for e in (0, .5, 1):
        b = base(q, e)
        for k, v in b.items(): out[f'{k}|p{e}'] = v
        for x, y in itertools.combinations(b, 2):
            out[f'half {x} half {y}|p{e}'] = None if None in (b[x], b[y]) else (b[x] + b[y]) / 2
    for k, v in list(out.items()): out[k + '|guide'] = num(RG[q]['value']) if q in RG and num(RG[q]['value']) else v
    return out
def shorter(q):
    return {'B1 last ratio': model(q, P, 1), 'B2 tonnes only': model(q, ONE), 'B3 tonnes x benchmark': model(q, BM),
            'B4 customs price only': avg(q, 4, 1, price),
            'B5 customs value only': (lambda r: exp[q] * price[q] * rate(q, q)[0] * r if r else None)(ratio(q, lambda i: exp.get(i), P)[0]),
            'B6 made x per tonne': made(q, ONE), 'B7 made x customs price': made(q, P), 'B8 made x benchmark': made(q, BM),
            'B9 made x last per tonne': made(q, ONE, 1)}
def usd(q, v): return v / rate(q, q)[0]
def misses(fc, Q, m):
    A = {q: usd(q, actual(q)) for q in Q}; av = mean(A.values())
    return [abs(usd(q, fc[q]) - A[q]) / (av if m == 1 else A[q]) for q in Q]
def grade(a, b, last=8):
    n = len(a); w = [x < y - 1e-12 for x, y in zip(a, b)]; l8 = sum(w[-last:]); s = mean(a) < mean(b)
    if n < 12: v = 'too few'
    elif sum(w) / n >= .7 and l8 >= 5 and s: v = 'worth building'
    elif mean(a) <= .9 * mean(b) and sum(w) / n >= .5: v = 'caution'
    else: v = 'skip'
    return v, sum(w), n, l8, mean(a), mean(b), w
def line(t, g): print(f'{t:58s} {g[0]:15s} won {g[1]:2d}/{g[2]:2d} last8 {g[3]} miss {g[4]:6.1%} vs {g[5]:6.1%}')
def quarters(a, b):
    q = a
    while q <= b: yield q; q = add(q, 1)
def run(Q, label, detail=True):
    fc = {q: model(q, P) for q in Q}; Q = [q for q in Q if fc[q] and actual(q)]
    R = {q: rivals(q) for q in Q}; names = [k for k in R[Q[0]] if all(R[q][k] is not None for q in Q)]
    out = {}
    print(f'\n== {label}: {len(Q)} quarters, {len(names)} forecasts without the signal')
    for m in (1, 2):
        a = misses(fc, Q, m); T = sorted((mean(misses({q: R[q][k] for q in Q}, Q, m)), k) for k in names)
        h = T[0][1]; hb = misses({q: R[q][h] for q in Q}, Q, m); g = grade(a, hb); out[m] = (h, g, a, hb)
        line(f'measure {m}: main against hardest [{h}]', g)
        if not detail: continue
        print('   next hardest:', '; '.join(f'{k} {v:.1%}' for v, k in T[1:6]))
        vs = {}
        for v, k in T: x = grade(a, misses({q: R[q][k] for q in Q}, Q, m))[0]; vs[x] = vs.get(x, 0) + 1
        print('   verdicts if each named forecast were the judge:', vs)
        for v, w in (('plain, no price', '|p0'), ('full price', '|p1')):
            z = [(x, k) for x, k in T if k.endswith(w)]; print(f'   best {v}: {z[0][1]} {z[0][0]:.1%}')
        SF = {q: shorter(q) for q in Q}
        for k in SF[Q[0]]:
            QQ = [q for q in Q if SF[q][k]]
            if len(QQ) < 8: print('  ', k, 'only', len(QQ)); continue
            sub = {q: x for q, x in zip(Q, a)}
            s = misses({q: SF[q][k] for q in Q}, QQ, m) if len(QQ) == len(Q) else None
            if s is None: print(f'   {k}: {len(QQ)} quarters only, own miss', f"{mean(misses({q: SF[q][k] for q in QQ}, QQ, m)):.1%}"); continue
            line('   B: main against ' + k, grade(a, s)); line(f'        {k} against hardest', grade(s, hb))
        loo = {}
        for i in range(len(Q)):
            Z = [q for j, q in enumerate(Q) if j != i]; TT = min((mean(misses({q: R[q][k] for q in Z}, Z, m)), k) for k in names)[1]
            x = grade(misses(fc, Z, m), misses({q: R[q][TT] for q in Z}, Z, m))[0]
            loo.setdefault(x, []).append(Q[i])
        print('   leave one out:', {k: (v if len(v) < 6 else len(v)) for k, v in loo.items()})
        w = g[1] - 1; ok = w / g[2] >= .7 and g[3] - 1 >= 5
        print('   one win flipped still passes:', ok)
        print('   lost:', [q for q, x in zip(Q, g[6]) if not x])
    return out, Q, fc
if __name__ == '__main__':
    allq = [q for q in quarters('2018Q1', '2026Q3')]
    cnt = [q for q in allq if not '2020' <= q[:4] <= '2023']
    o, Q, fc = run(cnt, 'COUNTED (outside 2020 to 2023)')
    print('\nlead in days (forecast date to results):', (lambda L: (min(L), median(L), max(L)))([days(fdate(q), F[q]['release']) for q in Q]))
    print('tonnes from own notice:', [q for q in Q if use_sold(q)], 'from exports:', [q for q in Q if not use_sold(q)])
    print('signed miss, measure 2, average:', f"{mean((usd(q, fc[q]) / usd(q, actual(q)) - 1) for q in Q):.1%}")
    for t, z in (('2018 to 2019', [q for q in Q if q < '2020']), ('2024 to 2026', [q for q in Q if q > '2024']),
                 ('without the two quarters with a revenue guide', [q for q in Q if q not in ('2018Q2', '2019Q1')])):
        run(z, t, False)
        for m in (1, 2): line(f'   same judge as in the count, measure {m}', grade(misses(fc, z, m), misses({q: rivals(q)[o[m][0]] for q in z}, z, m)))
    run(allq, 'ALL incl. 2020 to 2023', False)
    print('\nSIDE VERSIONS (never decide)')
    for t, f in (('S1 last ratio', lambda q: model(q, P, 1)), ('S2 customs price one quarter earlier', lambda q: model(q, lagP(q)))):
        for m in (1, 2): line(f'{t}, measure {m}', grade(misses({q: f(q) for q in Q}, Q, m), o[m][3]))
    FIG = 'revenue'
    run([q for q in quarters('2017Q1', '2026Q3') if not '2020' <= q[:4] <= '2023'], 'S3 total revenue', False)
