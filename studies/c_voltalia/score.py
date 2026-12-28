"""Scores the rules of frozen_choices.json. Reads counted.csv and state.csv (ONS sums, count.py) and, from data/ (kept local), reported.csv (quarter,total,wind,solar,hybrid,group,printed,...),
fy2018.csv, capacity.csv, curtailed.csv, plan.csv. Prints misses in percent, never the table of reported figures."""
import csv, datetime as dt, sys
import numpy as np
from net import DATA, HERE
sys.stdout.reconfigure(encoding='utf-8')
I = lambda s: int(s[:4])*4+int(s[5])-1
N = lambda i: '%dQ%d' % (i//4, i % 4+1)
COUNTED = [I(x) for x in '2019Q1 2019Q2 2019Q3 2019Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3'.split()]
UNSEEN = [I(x) for x in '2019Q2 2019Q3'.split()]
KIND = ('wind', 'solar', 'hybrid')
f = lambda s: float(s) if s not in ('', None) else None


def cutoff(t):
    e = dt.date(t//4+(t % 4 == 3), (t % 4*3+3) % 12+1, 1)-dt.timedelta(days=1); return e+dt.timedelta(days=14)


def rd(n): return list(csv.DictReader(open(DATA/n, encoding='utf-8')))


def load():
    C = {I(r['quarter']): {k: float(v) for k, v in r.items() if k != 'quarter'} for r in csv.DictReader(open(HERE/'counted.csv'))}
    S = {I(r['quarter']): {k: float(v) for k, v in r.items() if k != 'quarter'} for r in csv.DictReader(open(HERE/'state.csv'))}
    R = {I(r['quarter']): {**{k: f(r[k]) for k in ('total',)+KIND}, 'printed': dt.date.fromisoformat(r['printed'])} for r in rd('reported.csv')}
    y = rd('fy2018.csv')[0]; fy = {k: float(y[k]) for k in ('total',)+KIND}; fy['printed'] = dt.date.fromisoformat(y['printed'])
    g = [float(y['group_q%d' % i]) for i in (1, 2, 3, 4)]
    for i in range(4): R[I('2018Q1')+i] = {k: fy[k]*g[i]/sum(g) for k in ('total',)+KIND} | {'printed': fy['printed']}      # stand-ins (group quarter x Brazil's part of the year), rivals only
    M = {I(r['quarter']): {'wind': float(r['wind']), 'solar': float(r['solar'])} for r in rd('capacity.csv')}
    X = {I(r['quarter']): (float(r['gwh']), dt.date.fromisoformat(r['printed'])) for r in rd('curtailed.csv')}
    L = {I(r['quarter']): (float(r['group_plan']), float(r['group_done']), float(r['share'])) for r in rd('plan.csv')}
    return C, S, R, M, X, L


def window(R, t, n=4):
    """quarters whose printed output may be used: newest four in print; in 2019 the whole of 2018 (one yearly figure) and what followed"""
    k = [i for i in sorted(R) if i < t and R[i]['printed'] <= cutoff(t)]
    if t//4 == 2019: return [i for i in k if i >= I('2018Q1')]
    return k[-n:]


def ours(C, R, t):
    w = window(R, t); cs = lambda i: C[i]['wind']+C[i]['solar']; T = lambda i: R[i]['total']; c = cs(t); o = {}
    r4 = sum(map(T, w))/sum(map(cs, w))
    o['MAIN count x ratio of the last four quarters'] = c*r4
    parts = 0
    for k in ('wind', 'solar'):
        d = sum(C[i][k] for i in w); parts += C[t][k]*sum(R[i][k] for i in w)/d if d > 0 else 0
    o['S1 wind and solar each with its own ratio'] = parts+sum(R[i]['hybrid'] for i in w)/len(w)
    ya = t-4; seas = R[ya]['total']/cs(ya) if ya in w or (ya in R and ya in C) else r4
    o['S2 ratio of the same quarter a year ago'] = c*(r4 if t//4 == 2019 else seas)
    o['S3 without the last 3 days'] = (C[t]['wind_less3']+C[t]['solar_less3'])*r4
    o['B plain count'] = c
    o['B count + average difference of the last four'] = c+(sum(map(T, w))-sum(map(cs, w)))/len(w)
    l = w[-1]; lr = T(l)/cs(l) if l >= I('2019Q1') else r4
    o["B count x last quarter's ratio"] = c*lr
    o['B count + last quarter\'s difference'] = c+(T(l)-cs(l) if l >= I('2019Q1') else (sum(map(T, w))-sum(map(cs, w)))/len(w))
    o['B year ago x growth of the count'] = o['S2 ratio of the same quarter a year ago']
    o['B without the last 10 days'] = (C[t]['wind_less10']+C[t]['solar_less10'])*r4
    o['B two months only'] = (C[t]['wind_two']+C[t]['solar_two'])*r4
    o['B wind farms only, rest as in the last four'] = C[t]['wind']*sum(R[i]['wind'] for i in w)/sum(C[i]['wind'] for i in w)+sum(R[i]['solar']+R[i]['hybrid'] for i in w)/len(w)
    return o


def rivals(S, R, M, X, L, t):
    w = window(R, t); K = [i for i in sorted(R) if i < t and R[i]['printed'] <= cutoff(t)]; T = lambda i: R[i]['total']; o = {}
    l, ya = K[-1], t-4; last = T(l); y = T(ya); mw = lambda i: M[i]['wind']+M[i]['solar']
    av = {n: float(np.mean([T(i) for i in K[-n:]])) for n in (2, 3, 4, 6, 8)}
    o['last quarter'], o['year ago'] = last, y
    for n in av: o['average of last %d' % n] = av[n]
    two = (y+T(t-8))/2 if t-8 in R else y; o['same quarter, two years'] = two
    gr = last/T(l-4) if l-4 in R else 1.0; o['year ago x latest growth'] = y*gr; o['year ago x half growth'] = y*(1+gr)/2
    o["last x last year's season"] = last*y/T(l-4) if l-4 in R else last
    cy = y*mw(t)/mw(ya); o['year ago x announced capacity'] = cy; o['last x announced capacity'] = last*mw(t)/mw(l)
    c4 = sum(T(i) for i in w)/sum(mw(i) for i in w)*mw(t); o['four quarters per megawatt x capacity'] = c4
    c2 = (y/mw(ya)+(T(t-8)/mw(t-8) if t-8 in R and t-8 in M else y/mw(ya)))/2*mw(t); o['same quarter, two years, per megawatt'] = c2
    ck = sum((R[ya][k]*(M[t][k]/M[ya][k] if M[ya][k] else 1) for k in ('wind', 'solar')), R[ya]['hybrid']); o['year ago x capacity, wind and solar apart'] = ck
    xs = [i for i in K if i in X and X[i][1] <= cutoff(t)]
    if ya in xs:
        z = xs[-4:]; cut = sum(X[i][0] for i in z)/sum(T(i)+X[i][0] for i in z); o['year ago before grid cuts x usual cut'] = (y+X[ya][0])*(1-cut)
        o['year ago before grid cuts x last cut'] = (y+X[ya][0])*(1-X[xs[-1]][0]/(T(xs[-1])+X[xs[-1]][0]))
    else: o['year ago before grid cuts x usual cut'] = o['year ago before grid cuts x last cut'] = cy
    p = (L[t][0]-L[t][1])*L[t][2] if t in L else av[4]; o["company's yearly plan less done, else average of four"] = p
    base = {'last': last, 'year ago': y, 'year ago x capacity': cy, 'two years per megawatt': c2, 'average of 3': av[3], 'average of 4': av[4], 'average of 6': av[6], 'average of 8': av[8]}
    b = list(base.items())
    for i in range(len(b)):
        for j in range(i+1, len(b)): o['half %s, half %s' % (b[i][0], b[j][0])] = (b[i][1]+b[j][1])/2
    for n, v in b: o['half plan, half %s' % n] = (p+v)/2
    s = {}
    for r in ('RN', 'RNBA', 'NE', 'BR'):
        for nm, tot in (('wind', lambda i: S[i]['W_'+r]), ('wind and solar', lambda i: S[i]['W_'+r]+S[i]['S_'+r])):
            z = {'four': sum(map(T, w))/sum(map(tot, w)), 'last': last/tot(l), 'year-ago': y/tot(ya)}
            z['per-megawatt four'] = sum(map(T, w))/sum(tot(i)*mw(i) for i in w)*mw(t)
            z['per-megawatt year-ago'] = y/tot(ya)/mw(ya)*mw(t)
            for a, q in z.items(): s['%s %s x %s share' % (r, nm, a)] = tot(t)*q
    for r in ('RN', 'RNBA', 'NE', 'BR'):
        for u in ('RN', 'NE', 'BR'):
            for a, ks in (('four', w), ('last', [l]), ('year-ago', [ya])):
                for per in (0, 1):
                    e = sum(R[i]['hybrid'] for i in ks)/len(ks)
                    for k, col in (('wind', 'W_'+r), ('solar', 'S_'+u)):
                        g = (lambda i: M[i][k] or 1.0) if per else (lambda i: 1.0); d = sum(S[i][col]*g(i) for i in ks)
                        e += S[t][col]*g(t)*sum(R[i][k] for i in ks)/d if d and not (per and M[t][k] == 0) else 0
                    s['%s wind + %s solar, %s shares%s' % (r, u, a, ' per megawatt' if per else '')] = e
    fall = s['RN wind + RN solar, four shares per megawatt']
    for u in ('RN', 'NE'):
        tr = [i for i in K if i >= I('2022Q1')]
        for nm, x in (('', lambda i: [S[i]['W_'+u], S[i]['S_'+u]]), (' x own megawatts', lambda i: [S[i]['W_'+u]*M[i]['wind'], S[i]['S_'+u]*M[i]['solar']])):
            for c in (0, 1):
                g = lambda i: x(i)+[1000.0]*c
                s['line on %s wind and solar%s%s' % (u, nm, ', constant' if c else '')] = float(np.dot(np.linalg.lstsq(np.array([g(i) for i in tr])/1000, np.array([T(i) for i in tr]), rcond=None)[0], np.array(g(t))/1000)) if len(tr) >= 8 else fall
    for k, v in s.items():
        o['N '+k] = v
        for n in ('last', 'year ago', 'year ago x capacity', 'average of 4', 'average of 8'): o['N half %s, half %s' % (k, n)] = (v+base[n])/2
        o['N half %s, half plan' % k] = (v+p)/2
    return o


def miss(F, R, ts, how):
    e = [abs(F[t]-R[t]['total']) for t in ts]
    return 100*sum(e)/sum(R[t]['total'] for t in ts) if how == 'a' else float(np.mean([100*x/R[t]['total'] for x, t in zip(e, ts)]))


def wins(A, B, R, ts): return sum(abs(A[t]-R[t]['total']) < abs(B[t]-R[t]['total'])-1e-9 for t in ts)


def grade(n, w, w8, m, r):
    if n < 12: return 'too few'
    if w >= .7*n and w8 >= 5 and m < r: return 'worth building'
    if m <= .9*r and w >= n/2: return 'build with caution'
    return 'skip'


def hardest(V, R, ts, how): return min((k for k in V if all(t in V[k] for t in ts)), key=lambda k: miss(V[k], R, ts, how))


def judge(A, V, R, ts, how):
    k = hardest(V, R, ts, how); w, w8 = wins(A, V[k], R, ts), wins(A, V[k], R, ts[-8:]); m, r = miss(A, R, ts, how), miss(V[k], R, ts, how)
    return k, w, w8, m, r, grade(len(ts), w, w8, m, r)


def build(noise=None):
    C, S, R, M, X, L = load(); O, V = {}, {}
    if noise: C = {t: {k: v*noise.get(t, 1) for k, v in c.items()} for t, c in C.items()}
    for t in COUNTED:
        for k, v in ours(C, R, t).items(): O.setdefault(k, {})[t] = v
        for k, v in rivals(S, R, M, X, L, t).items(): V.setdefault(k, {})[t] = v
    return O, V, R


def show(title, O, V, R, ts):
    A = O['MAIN count x ratio of the last four quarters']; print('\n== %s: %d quarters' % (title, len(ts)))
    for how, nm in (('a', 'share of the average quarter'), ('b', 'share of the quarter itself')):
        k, w, w8, m, r, g = judge(A, V, R, ts, how); print('  %-30s ours %.2f%% | hardest %.2f%% (%s) | won %d of %d, last 8: %d | %s' % (nm, m, r, k, w, len(ts), w8, g))


def main():
    O, V, R = build(); ts = COUNTED; A = O['MAIN count x ratio of the last four quarters']
    print('rivals', len(V)); show('COUNTED (grade A)', O, V, R, ts); show('last 8', O, V, R, ts[-8:]); show('since 2024', O, V, R, [t for t in ts if t >= I('2024Q1')])
    show('2019', O, V, R, [t for t in ts if t < I('2020Q1')]); show('not seen before the freeze', O, V, R, UNSEEN)
    for how in 'ab':
        print('\nten hardest rivals, measure', how)
        for k in sorted(V, key=lambda k: miss(V[k], R, ts, how))[:10]: print('   %.2f%%  won against %d, last 8: %d  %s' % (miss(V[k], R, ts, how), wins(A, V[k], R, ts), wins(A, V[k], R, ts[-8:]), k))
        F = {k: v for k, v in V.items() if not k.startswith('N ')}; k = hardest(F, R, ts, how); print("   company's own past only: %.2f%% %s" % (miss(F[k], R, ts, how), k))
        B = {k: v for k, v in O.items() if not k.startswith('MAIN')}; k, w, w8, m, r, g = judge(A, B, R, ts, how); print('   GRADE B: ours %.2f%% against %.2f%% (%s), won %d, last 8: %d: %s' % (m, r, k, w, w8, g))
    print('\nour forms: miss by both measures, wins of the main formula against them')
    for k, v in O.items(): print('   %5.2f%% %5.2f%%  %2d  %s' % (miss(v, R, ts, 'a'), miss(v, R, ts, 'b'), wins(A, v, R, ts), k))
    print('\nquarter by quarter: our miss and that of the two hardest rivals, % of the quarter')
    ka, kb = hardest(V, R, ts, 'a'), hardest(V, R, ts, 'b')
    for t in ts:
        z = R[t]['total']; print('   %s cut-off %s printed %s lead %d  ours %+.1f  A %+.1f  B %+.1f' % (N(t), cutoff(t), R[t]['printed'], (R[t]['printed']-cutoff(t)).days, 100*(A[t]/z-1), 100*(V[ka][t]/z-1), 100*(V[kb][t]/z-1)))
    print('\nwithout one quarter: worst grade and which')
    for how in 'ab': print('  ', how, sorted({judge(A, V, R, [u for u in ts if u != t], how)[5] for t in ts}))
    for how in 'ab':
        k, w, w8, m, r, g = judge(A, V, R, ts, how); print('   one win turned into a loss,', how, grade(len(ts), w-1, w8-1, m, r))


if __name__ == '__main__': main()
