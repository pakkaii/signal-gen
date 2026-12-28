"""Later checks (written before the score was run; names in frozen_choices.json, 'later_checks_named_now', plus extra forecasts marked E). Prints percentages, never the table of reported figures."""
import sys
import numpy as np
import score as s
I, N, MAIN = s.I, s.N, s.MAIN


def line(t, O, V, R, ts):
    A = O[MAIN]; print('\n%s: %d quarters' % (t, len(ts)))
    for h in 'ab':
        k, w, w8, m, r, g = s.judge(A, V, R, ts, h); print('  %s ours %.2f%% | hardest %.2f%% (%s) | won %d, last 8: %d | %s' % (h, m, r, k, w, w8, g))


def extra(S, R, V, t):
    """forecasts without named farms added after the rules"""
    K = [i for i in sorted(R) if i < t and R[i]['free'] <= s.cutoff(t)]; T = lambda i: R[i]['total']; l, ya, o = K[-1], t-4, {}
    m = lambda e, i: s.MW[e][1 if i >= I('2021Q4') else 0]; cf = lambda e, i: S[i]['W_'+e]/S[i]['M_'+e]; own = lambda i: sum(cf(e, i)*m(e, i) for e in s.MW)
    v = lambda k: V[k][t]; A, B, C = 'N three states by own megawatts, ', 'N RN, ', 'N Brazil, '
    for a in ('mean of three share', 'four share', 'mean of last and year-ago share'):
        o['E mean of own-megawatt and RN total, '+a] = (v(A+a)+v(B+a))/2; o['E mean of own-megawatt, RN and Brazil total, '+a] = (v(A+a)+v(B+a)+v(C+a))/3
        for w in (.1, .4, .6, .9): o['E %d%% own-megawatt total, %s, rest year ago' % (100*w, a)] = w*v(A+a)+(1-w)*v('year ago')
    ks = [i for i in K if i in S][-8:]; o['E own-megawatt total x middle share of eight'] = own(t)*float(np.median([T(i)/own(i) for i in ks])); o['E own-megawatt total x average share of eight'] = own(t)*sum(map(T, ks))/sum(map(own, ks))
    o["E own-megawatt total x year-ago share x step of the last share"] = own(t)*T(ya)/own(ya)*((T(l)/own(l))/(T(l-4)/own(l-4)) if l-4 in R and l-4 in S else 1)
    for e in ('RN', 'CE'): q = lambda i: S[i]['W_'+e]; o['E %s total x average share of eight' % e] = q(t)*sum(map(T, ks))/sum(map(q, ks))
    return o


def main():
    D = s.load(); C, S, R, X = D; O, V, R = s.build(D); ts = s.COUNTED; A = O[MAIN]; q = lambda *k: [t for t in ts if t % 4+1 in k]
    line('ALL', O, V, R, ts); line('windy half, July to December', O, V, R, q(3, 4)); line('calm half, January to June', O, V, R, q(1, 2)); line('since 2024', O, V, R, [t for t in ts if t >= I('2024Q1')])
    line('2019', O, V, R, [t for t in ts if t < I('2024Q1')]); line('without the quarters before 27 May 2024', O, V, R, [t for t in ts if t >= I('2024Q2')]); line('since 2025', O, V, R, [t for t in ts if t >= I('2025Q1')])
    print('\nRATIO printed / counted, against its middle value, %'); r = {t: R[t]['total']/C[t]['own'] for t in sorted(C) if t in R}; md = np.median(list(r.values()))
    print('  '+', '.join('%s %+.1f' % (N(t), 100*(v/md-1)) for t, v in r.items())); print('  middle value %.3f; 2018-19 %.3f; since 2023 %.3f' % (md, np.median([v for t, v in r.items() if t < I('2020Q1')]), np.median([v for t, v in r.items() if t > I('2020Q1')])))
    print('\nRANDOM ERROR in the count of each quarter (500 draws): share of draws that keep each verdict'); g = np.random.default_rng(1); H = {h: s.hardest(V, R, ts, h) for h in 'ab'}
    for e in (1, 2, 3, 5, 8):
        z = {'a': [], 'b': []}
        for _ in range(500):
            Cn = {t: {k: v*f for k, v in x.items()} for t, x in C.items() for f in [1+g.normal(0, e/100)]}; An = {t: s.ours(Cn, R, t)[MAIN] for t in ts}
            for h in 'ab': k = H[h]; z[h].append(s.grade(len(ts), s.wins(An, V[k], R, ts), s.wins(An, V[k], R, ts[-8:]), s.miss(An, R, ts, h), s.miss(V[k], R, ts, h)))
        print('  %d%%: ' % e+' | '.join(h+' '+', '.join('%s %.0f%%' % (n, 100*z[h].count(n)/500) for n in sorted(set(z[h]))) for h in 'ab'))
    U = {}
    for t in ts:
        for k, v in extra(S, R, V, t).items(): U.setdefault(k, {})[t] = v
    print('\nEXTRA forecasts without named farms, added after the rules (%d)' % len(U))
    for h in 'ab':
        for k in sorted(U, key=lambda k: s.miss(U[k], R, ts, h))[:4]: print('  %s %.2f%%  won against %d, last 8: %d  %s' % (h, s.miss(U[k], R, ts, h), s.wins(A, U[k], R, ts), s.wins(A, U[k], R, ts[-8:]), k))
    line('against frozen and extra forecasts together', O, {**V, **U}, R, ts)
    print('\nWITHOUT HINDSIGHT: at each date the rival with the best record so far (from the second counted quarter)')
    for h in 'ab':
        P = {ts[j]: V[s.hardest(V, R, ts[:j], h)][ts[j]] for j in range(1, len(ts))}; print('  %s ours %.2f%% | such a rival %.2f%% | won %d of %d' % (h, s.miss(A, R, ts[1:], h), s.miss(P, R, ts[1:], h), s.wins(A, P, R, ts[1:]), len(ts)-1))
    kn = [k for k in V if s.wins(A, V[k], R, ts) < .7*len(ts)]; print('\nrivals against which the method won fewer than 70%% of the quarters: %d of %d' % (len(kn), len(V))); print('mean signed miss %.2f%%' % np.mean([100*(A[t]/R[t]['total']-1) for t in ts]))
    y = [t for t in ts if t >= I('2024Q1')]; a, b = [A[t]/R[t-4]['total']-1 for t in y], [R[t]['total']/R[t-4]['total']-1 for t in y]; print('change on the year since 2024: right direction in %d of %d; correlation %.2f' % (sum((i > 0) == (j > 0) for i, j in zip(a, b)), len(y), np.corrcoef(a, b)[0, 1]))


if __name__ == '__main__': main()
