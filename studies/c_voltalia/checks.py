"""Later checks (written before the score was run; names in frozen_choices.json, 'later_checks_named_now', plus extra forecasts added here). Prints percentages, never the table of reported figures."""
import glob, pathlib, sys
import numpy as np, pandas as pd
import score as s, count as c
sys.stdout.reconfigure(encoding='utf-8'); I, N = s.I, s.N; MAIN = 'MAIN count x ratio of the last four quarters'


def line(t, O, V, R, ts):
    A = O[MAIN]; print('\n%s: %d quarters' % (t, len(ts)))
    for h in 'ab':
        k, w, w8, m, r, g = s.judge(A, V, R, ts, h); print('  %s ours %.2f%% | hardest %.2f%% (%s) | won %d, last 8: %d | %s' % (h, m, r, k, w, w8, g))


def extra(S, R, M, X, L, V, t):
    """forecasts without named farms added after the rules"""
    w = s.window(R, t); K = [i for i in sorted(R) if i < t and R[i]['printed'] <= s.cutoff(t)]; T = lambda i: R[i]['total']; o = {}; ya, l = t-4, K[-1]
    for r in ('RN', 'RNBA', 'NE'):
        W = lambda i: S[i]['W_'+r]; Z = lambda i: S[i]['S_'+r]
        for a in (0.25, 0.5, 0.75): o['E %s total share, %d%% last quarter and %d%% year ago' % (r, 100*a, 100-100*a)] = (W(t)+Z(t))*(a*T(l)/(W(l)+Z(l))+(1-a)*T(ya)/(W(ya)+Z(ya)))
        kw = [sum(R[i]['wind'] for i in g)/sum(W(i) for i in g) for g in (w, [l], [ya])]; ks = [sum(R[i]['solar'] for i in g)/max(sum(Z(i) for i in g), 1e-9) for g in (w, [l], [ya])]; hy = sum(R[i]['hybrid'] for i in w)/len(w)
        o['E %s wind and solar, mean of last and year-ago share' % r] = W(t)*(kw[1]+kw[2])/2+Z(t)*(ks[1]+ks[2])/2+hy
        o['E %s wind and solar, mean of three shares' % r] = W(t)*np.mean(kw)+Z(t)*np.mean(ks)+hy
        o["E %s wind and solar, last share x last year's step" % r] = W(t)*kw[1]*(R[ya]['wind']/W(ya))/(R[t-5]['wind']/W(t-5))+Z(t)*kw[1+1]+hy if t-5 in R and W(t-5) else W(t)*kw[1]+Z(t)*ks[1]+hy
    wt = lambda i: S[i]['W_RN']*674/ (674+99)*1.0+(S[i]['W_RNBA']-S[i]['W_RN'])*99/(674+99)
    if t >= I('2024Q1'): o['E wind of both states weighted by own megawatts'] = wt(t)*sum(R[i]['wind'] for i in w)/sum(wt(i) for i in w)+S[t]['S_RN']*sum(R[i]['solar'] for i in w)/sum(S[i]['S_RN'] for i in w)+sum(R[i]['hybrid'] for i in w)/len(w)
    else: o['E wind of both states weighted by own megawatts'] = V['N RN wind + RN solar, four shares'][t]
    b = [V['last quarter'][t], V['year ago x announced capacity'][t], V['N RN wind and solar x four share'][t]]; o['E mean of last, year ago x capacity, Rio Grande do Norte'] = float(np.mean(b)); o['E middle of the same three'] = float(np.median(b))
    return o


def farm_file():
    """farm-by-farm file against the hourly plant file, for clusters that held only the same farms"""
    CL = {'CJU_RNCNB': ('Carnaubas', 'Reduto', 'Santo Cristo', 'Sao Joao'), 'CJU_RNCAD': ('Carcara I', 'Carcara II', 'Terral'), 'CJU_BACAN': ('Canudos I', 'Canudos II')}
    h = []
    for p in sorted(glob.glob(str(c.R/'202[3-6]*.parquet'))):
        d = pd.read_parquet(p, columns=['din_instante', 'id_ons', 'val_geracao']); d = d[d.id_ons.isin(CL)]; h.append(pd.DataFrame({'m': d.din_instante.dt.strftime('%Y_%m'), 'k': d.id_ons, 'v': pd.to_numeric(d.val_geracao, errors='coerce')}).groupby(['m', 'k']).v.sum())
    h = pd.concat(h).groupby(level=[0, 1]).sum(); rows = []
    for p in sorted(glob.glob(str(c.H/'data/farms/wind_*.parquet'))):
        m = pathlib.Path(p).stem[5:]; d = pd.read_parquet(p); d['c'] = d.ceg.astype(str).str.extract(r'(\d{6}-\d)')[0].map(c.FARMS); d = d.drop_duplicates(['c', 'din_instante']); d['v'] = pd.to_numeric(d.val_geracaoverificada, errors='coerce')/2
        for k, n in CL.items():
            f = d[d.c.isin(n)].v.sum(); g = h.get((m, k), 0)
            if g > 0 and f > 0 and not (k == 'CJU_RNCAD' and m >= '2024_10') and not (k == 'CJU_BACAN' and m < '2024_01'): rows.append((m, k, 100*(f/g-1)))
    x = pd.DataFrame(rows, columns=['m', 'k', 'd']); print('\nFARM FILE against the hourly file, months, difference in %')
    for k, y in x.groupby('k'): print('  %s: %d months, middle %.2f, smallest %.2f (%s), largest %.2f (%s)' % (k, len(y), y.d.median(), y.d.min(), y.m[y.d.idxmin()], y.d.max(), y.m[y.d.idxmax()]))


def main():
    C, S, R, M, X, L = s.load(); O, V, R = s.build(); ts = s.COUNTED; A = O[MAIN]
    line('ALL', O, V, R, ts); q = lambda *k: [t for t in ts if t % 4+1 in k]
    line('windy half, July to December', O, V, R, q(3, 4)); line('calm half, January to June', O, V, R, q(1, 2))
    line('without 2024Q1 to 2024Q4 (new and sold farms in the ratio)', O, V, R, [t for t in ts if t//4 != 2024]); line('since 2024', O, V, R, [t for t in ts if t//4 >= 2024]); line('since 2025', O, V, R, [t for t in ts if t//4 >= 2025])
    print('\nRATIO printed / counted, against its middle value, %'); r = {t: R[t]['total']/(C[t]['wind']+C[t]['solar']) for t in sorted(C) if t in R and t >= I('2019Q1')}; md = np.median(list(r.values()))
    print('  '+', '.join('%s %+.1f' % (N(t), 100*(v/md-1)) for t, v in r.items())); print('  middle value %.3f' % md)
    for k in ('wind', 'solar'):
        r = {t: R[t][k]/C[t][k] for t in sorted(C) if t in R and t >= I('2023Q1') and C[t][k]}; md = np.median(list(r.values())); print('  %s alone: middle %.3f; ' % (k, md)+', '.join('%s %+.1f' % (N(t), 100*(v/md-1)) for t, v in r.items()))
    print('\nRANDOM ERROR in the count of each quarter (500 draws): share of draws that keep each verdict'); g = np.random.default_rng(1)
    for e in (1, 2, 3, 5, 8):
        z = {'a': [], 'b': []}
        for _ in range(500):
            nz = {t: 1+g.normal(0, e/100) for t in C}; Cn = {t: {k: v*nz[t] for k, v in x.items()} for t, x in C.items()}; An = {t: s.ours(Cn, R, t)[MAIN] for t in ts}
            for h in 'ab':
                k = HARD[h] if h in HARD else HARD.setdefault(h, s.hardest(V, R, ts, h)); m, rr = s.miss(An, R, ts, h), s.miss(V[k], R, ts, h); z[h].append(s.grade(len(ts), s.wins(An, V[k], R, ts), s.wins(An, V[k], R, ts[-8:]), m, rr))
        print('  %d%%: ' % e+' | '.join(h+' '+', '.join('%s %.0f%%' % (n, 100*z[h].count(n)/500) for n in sorted(set(z[h]))) for h in 'ab'))
    U = {}
    for t in ts:
        for k, v in extra(S, R, M, X, L, V, t).items(): U.setdefault(k, {})[t] = v
    print('\nEXTRA forecasts without named farms, added after the rules (%d)' % len(U))
    for h in 'ab':
        for k in sorted(U, key=lambda k: s.miss(U[k], R, ts, h))[:4]: print('  %s %.2f%%  won against %d, last 8: %d  %s' % (h, s.miss(U[k], R, ts, h), s.wins(A, U[k], R, ts), s.wins(A, U[k], R, ts[-8:]), k))
    line('against frozen and extra forecasts together', O, {**V, **U}, R, ts)
    print('\nWITHOUT HINDSIGHT: at each date the rival with the best record so far (from the second counted quarter)')
    for h in 'ab':
        P = {}
        for j in range(1, len(ts)): P[ts[j]] = V[s.hardest(V, R, ts[:j], h)][ts[j]]
        print('  %s ours %.2f%% | such a rival %.2f%% | won %d of %d' % (h, s.miss(A, R, ts[1:], h), s.miss(P, R, ts[1:], h), s.wins(A, P, R, ts[1:]), len(ts)-1))
    print('\nSIGNED misses, %: mean', round(float(np.mean([100*(A[t]/R[t]['total']-1) for t in ts])), 2))
    y = lambda F: [100*(F[t]/R[t-4]['total']-1) for t in ts if t//4 >= 2024]; a, b = y(A), [100*(R[t]['total']/R[t-4]['total']-1) for t in ts if t//4 >= 2024]
    print('change on the year since 2024: right direction in %d of %d; correlation %.2f' % (sum((x > 0) == (z > 0) for x, z in zip(a, b)), len(a), np.corrcoef(a, b)[0, 1])); farm_file()


HARD = {}
if __name__ == '__main__': main()
