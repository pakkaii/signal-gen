"""Scores the rules of frozen_choices.json. Reads counted.csv and state.csv (count.py) and, from data/ (kept local), reported.csv (quarter,wind,printed,rivals_from) and cuts.csv (quarter,share,printed).
Prints misses in percent, never the table of reported figures."""
import csv, datetime as dt, sys
import numpy as np
from net import DATA, HERE
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
I = lambda s: int(s[:4])*4+int(s[5])-1
N = lambda i: '%dQ%d' % (i//4, i % 4+1)
COUNTED = [I(x) for x in '2019Q3 2019Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3'.split()]
MAIN = 'MAIN count x ratio of the last four quarters'
MW = {'RN': (759.96, 841.61), 'CE': (428.6, 428.6), 'RS': (120.0, 120.0)}      # CPFL's megawatts by state, before and after Gameleira (2021); Ceara = the printed total less the other two
f = lambda s: float(s) if s not in ('', None) else None


def cutoff(t):
    e = dt.date(t//4+(t % 4 == 3), (t % 4*3+3) % 12+1, 1)-dt.timedelta(days=1); return e+dt.timedelta(days=14)


def load():
    C = {I(r['quarter']): {k: float(v) for k, v in r.items() if k != 'quarter'} for r in csv.DictReader(open(HERE/'counted.csv'))}
    S = {I(r['quarter']): {k: float(v) for k, v in r.items() if k != 'quarter'} for r in csv.DictReader(open(HERE/'state.csv'))}
    R = {I(r['quarter']): {'total': float(r['wind']), 'printed': dt.date.fromisoformat(r['printed']), 'free': dt.date.fromisoformat(r['rivals_from'] or r['printed'])} for r in csv.DictReader(open(DATA/'reported.csv', encoding='utf-8'))}
    X = {I(r['quarter']): (float(r['share']), dt.date.fromisoformat(r['printed'])) for r in csv.DictReader(open(DATA/'cuts.csv', encoding='utf-8'))}
    return C, S, R, X


def ours(C, R, t):
    """only figures really in print on the day"""
    k = [i for i in sorted(R) if i < t and R[i]['printed'] <= cutoff(t) and i in C]; w = k[-4:]; T = lambda i: R[i]['total']; c = C[t]['own']; o = {}
    sr = lambda col: sum(map(T, w))/sum(C[i][col] for i in w)
    o[MAIN] = c*sr('own'); l = w[-1]; ya = t-4 if t-4 in w else l
    o['S1 ratio of the same quarter a year ago'] = c*T(ya)/C[ya]['own']
    o['S2 count, Ceara raised to all its megawatts, no ratio'] = C[t]['RN']+C[t]['RS']+C[t]['CE']*428.6/344.3
    o['S3 without the last 3 days'] = C[t]['less3']*sr('own')
    o['B plain count'] = c
    o['B count + average difference of the last four'] = c+sum(T(i)-C[i]['own'] for i in w)/len(w)
    o["B count x last quarter's ratio"] = c*T(l)/C[l]['own']
    o["B count + last quarter's difference"] = c+T(l)-C[l]['own']
    o['B year ago x half the growth of the count'] = T(ya)*(1+c/C[ya]['own'])/2
    o['B without the last 10 days'] = C[t]['less10']*sr('own')
    o['B two months only'] = C[t]['two']*sr('own')
    o['B farms in Rio Grande do Norte only'] = C[t]['RN']*sr('RN')
    o['B whole clusters, the other owner\'s farm left in'] = C[t]['whole']*sr('whole')
    return o


def rivals(S, R, X, t):
    """everything free without named farms; may use figures of 2018 and early 2019 from the date rivals_from, before we can prove their print, which helps them"""
    K = [i for i in sorted(R) if i < t and R[i]['free'] <= cutoff(t)]; T = lambda i: R[i]['total']; w = K[-4:]; l, ya = K[-1], t-4; o = {}
    last, y = T(l), T(ya); av = {n: float(np.mean([T(i) for i in K[-n:]])) for n in (2, 3, 4, 6, 8)}
    o['last quarter'], o['year ago'] = last, y
    for n in av: o['average of last %d' % n] = av[n]
    for n in (2, 3): o['same quarter, %d years' % n] = float(np.mean([T(t-4*j) for j in range(1, n+1) if t-4*j in R]))
    gr = last/T(l-4) if l-4 in R else 1.0; o['year ago x latest growth'] = y*gr; o['year ago x half growth'] = y*(1+gr)/2
    pv = [i for i in w if i-4 in R]; g4 = sum(map(T, pv))/sum(T(i-4) for i in pv) if pv else 1.0; o['year ago x growth of last four'] = y*g4
    two = o['same quarter, 2 years']; o['two years x growth of last four'] = two*g4
    if ya in X and X[ya][1] <= cutoff(t):
        z = [i for i in sorted(X) if i < t and X[i][1] <= cutoff(t)]; p = y/(1-X[ya][0]); o['year ago before grid cuts x last cut'] = p*(1-X[z[-1]][0]); o['year ago before grid cuts x usual cut'] = p*(1-float(np.mean([X[i][0] for i in z[-4:]])))
    else: o['year ago before grid cuts x last cut'] = o['year ago before grid cuts x usual cut'] = y
    base = {'last': last, 'year ago': y, 'year ago x growth': y*gr, 'year ago x growth of four': y*g4, 'two years': two, 'average of 3': av[3], 'average of 4': av[4], 'average of 6': av[6], 'average of 8': av[8]}
    b = list(base.items())
    for i in range(len(b)):
        for j in range(i+1, len(b)): o['half %s, half %s' % (b[i][0], b[j][0])] = (b[i][1]+b[j][1])/2
    m = lambda e, i: MW[e][1 if i >= I('2021Q4') else 0]; cf = lambda e, i: S[i]['W_'+e]/S[i]['M_'+e]
    tot = {'RN': lambda i: S[i]['W_RN'], 'CE': lambda i: S[i]['W_CE'], 'RS': lambda i: S[i]['W_RS'], 'RN+CE': lambda i: S[i]['W_RN']+S[i]['W_CE'], 'RN+CE+RS': lambda i: S[i]['W_RN']+S[i]['W_CE']+S[i]['W_RS'], 'north-east': lambda i: S[i]['W_NE'], 'Brazil': lambda i: S[i]['W_BR'],
           'output per megawatt RN': lambda i: cf('RN', i)*sum(m(e, i) for e in MW), 'output per megawatt CE': lambda i: cf('CE', i)*sum(m(e, i) for e in MW), 'output per megawatt Brazil': lambda i: S[i]['W_BR']/S[i]['M_BR']*sum(m(e, i) for e in MW),
           'three states by own megawatts': lambda i: sum(cf(e, i)*m(e, i) for e in MW), 'RN and CE by own megawatts': lambda i: sum(cf(e, i)*m(e, i) for e in ('RN', 'CE')), 'three states, totals x own megawatts': lambda i: sum(S[i]['W_'+e]*m(e, i) for e in MW)}
    s = {}
    for nm, q in tot.items():
        z = {'four': sum(map(T, w))/sum(map(q, w)), 'last': last/q(l), 'year-ago': y/q(ya)}; z['mean of three'] = sum(z.values())/3; z['mean of last and year-ago'] = (z['last']+z['year-ago'])/2
        z['same quarter two years'] = (z['year-ago']+(T(t-8)/q(t-8) if t-8 in R and t-8 in S else z['year-ago']))/2
        for a, v in z.items(): s['%s, %s share' % (nm, a)] = v*q(t)
    s['three states by own megawatts, no share'] = tot['three states by own megawatts'](t)
    tr = [i for i in K if i in S][-12:]
    for nm, x in (('RN and CE totals', lambda i: [S[i]['W_RN'], S[i]['W_CE']]), ('three states per megawatt', lambda i: [1000*cf(e, i) for e in MW]), ('own-megawatt total and constant', lambda i: [tot['three states by own megawatts'](i), 1000.0])):
        s['line on '+nm] = float(np.dot(np.linalg.lstsq(np.array([x(i) for i in tr])/1000, np.array([T(i) for i in tr]), rcond=None)[0], np.array(x(t))/1000)) if len(tr) >= 8 else s['three states by own megawatts, four share']
    for k, v in s.items():
        o['N '+k] = v
        for n in base: o['N half %s, half %s' % (k, n)] = (v+base[n])/2; o['N three quarters %s, one quarter %s' % (k, n)] = .75*v+.25*base[n]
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


def hardest(V, R, ts, how): return min(V, key=lambda k: miss(V[k], R, ts, how))


def judge(A, V, R, ts, how):
    k = hardest(V, R, ts, how); w, w8 = wins(A, V[k], R, ts), wins(A, V[k], R, ts[-8:]); m, r = miss(A, R, ts, how), miss(V[k], R, ts, how)
    return k, w, w8, m, r, grade(len(ts), w, w8, m, r)


def build(data=None):
    C, S, R, X = data or load(); O, V = {}, {}
    for t in COUNTED:
        for k, v in ours(C, R, t).items(): O.setdefault(k, {})[t] = v
        for k, v in rivals(S, R, X, t).items(): V.setdefault(k, {})[t] = v
    assert all(len(v) == len(COUNTED) for v in list(O.values())+list(V.values()))
    return O, V, R


def show(title, O, V, R, ts):
    A = O[MAIN]; print('\n== %s: %d quarters' % (title, len(ts)))
    for how, nm in (('a', 'share of the average quarter'), ('b', 'share of the quarter itself')):
        k, w, w8, m, r, g = judge(A, V, R, ts, how); print('  %-30s ours %.2f%% | hardest %.2f%% (%s) | won %d of %d, last 8: %d | %s' % (nm, m, r, k, w, len(ts), w8, g))


def main(data=None):
    O, V, R = build(data); ts = COUNTED; A = O[MAIN]
    print('rivals', len(V)); show('COUNTED (grade A)', O, V, R, ts); show('last 8', O, V, R, ts[-8:])
    for how in 'ab':
        print('\nten hardest rivals, measure', how)
        for k in sorted(V, key=lambda k: miss(V[k], R, ts, how))[:10]: print('   %.2f%%  won against %d, last 8: %d  %s' % (miss(V[k], R, ts, how), wins(A, V[k], R, ts), wins(A, V[k], R, ts[-8:]), k))
        F = {k: v for k, v in V.items() if not k.startswith('N ')}; k = hardest(F, R, ts, how); print("   company's own past only: %.2f%% %s, won %d" % (miss(F[k], R, ts, how), k, wins(A, F[k], R, ts)))
        B = {k: v for k, v in O.items() if k != MAIN}; k, w, w8, m, r, g = judge(A, B, R, ts, how); print('   GRADE B: ours %.2f%% against %.2f%% (%s), won %d, last 8: %d: %s' % (m, r, k, w, w8, g))
    print('\nour forms: miss by both measures, wins of the main formula against them')
    for k, v in O.items(): print('   %5.2f%% %5.2f%%  %2d  %s' % (miss(v, R, ts, 'a'), miss(v, R, ts, 'b'), wins(A, v, R, ts), k))
    print('\nquarter by quarter: our miss and that of the two hardest rivals, % of the quarter'); ka, kb = hardest(V, R, ts, 'a'), hardest(V, R, ts, 'b')
    for t in ts:
        z = R[t]['total']; print('   %s cut-off %s printed %s lead %d  ours %+.1f  A %+.1f  B %+.1f' % (N(t), cutoff(t), R[t]['printed'], (R[t]['printed']-cutoff(t)).days, 100*(A[t]/z-1), 100*(V[ka][t]/z-1), 100*(V[kb][t]/z-1)))
    print('\nwithout one quarter: grades met')
    for how in 'ab': print('  ', how, sorted({judge(A, V, R, [u for u in ts if u != t], how)[5] for t in ts}))
    for how in 'ab':
        k, w, w8, m, r, g = judge(A, V, R, ts, how); print('   one win turned into a loss,', how, grade(len(ts), w-1, w8-1, m, r))


if __name__ == '__main__': main()
