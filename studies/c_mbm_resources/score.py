"""MBM Resources. Forms, rivals and bars: frozen_choices.json. Written before any revenue table existed.
score.py [motor|group] [first|restated]"""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; C = json.load(open(H / 'frozen_choices.json', encoding='utf8')); nan = np.nan
FIG = sys.argv[1] if len(sys.argv) > 1 else 'motor'; MODE = sys.argv[2] if len(sys.argv) > 2 else 'first'
R = pd.read_csv(H / 'revenue.csv', parse_dates=['results_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q'); assert R.index.is_unique
G = pd.read_csv(H / 'registrations.csv'); G.index = pd.PeriodIndex(G.quarter, freq='Q'); w = C['weights']
W = sum(G[m] * w[m] for m in w); U = G['Perodua'].astype(float); M = G['all_makes'].astype(float)
SEEN = C['seen']['partly_seen_quarters']; TAX = ['2015Q1', '2015Q2', '2018Q2', '2018Q3', '2018Q4']
def row(p):
    fd = p.end_time.normalize() + pd.Timedelta(days=10)
    def r(k):
        if k not in R.index or not R.results_date[k] <= fd: return nan
        if MODE == 'restated' and k + 4 in R.index and R.results_date[k + 4] <= fd and pd.notna(R[FIG + '_yearago'][k + 4]): return float(R[FIG + '_yearago'][k + 4])
        return float(R[FIG][k])
    a = lambda i, j: np.mean([r(p - k) for k in range(i, j + 1)])                       # average of quarters p-i to p-j
    def form(X):
        return dict(avg4=X[p] * a(1, 4) / np.mean([X[p - k] for k in range(1, 5)]), last=r(p - 1) * X[p] / X[p - 1], yago=r(p - 4) * X[p] / X[p - 4],
                    yago_g=r(p - 4) * X[p] / X[p - 4] * (r(p - 1) / X[p - 1]) / (r(p - 5) / X[p - 5]))
    f, u, m = form(W), form(U), form(M); st = [r(p - 4 * k) / r(p - 4 * k - 1) for k in (1, 2, 3)]; st = [x for x in st if not np.isnan(x)]
    ix = [r(p - 4 * k) / a(4 * k, 4 * k + 3) for k in (1, 2)]; ix = [x for x in ix if not np.isnan(x)]
    gr = r(p - 4) * r(p - 1) / r(p - 5)
    return dict(quarter=str(p), results_date=R.results_date[p], forecast_date=fd, actual=float(R[FIG][p]), form=f['avg4'], F_perodua=u['avg4'], F_last=f['last'], F_yago=f['yago'], F_yago_g=f['yago_g'],
                S_last=r(p - 1), S_yearago=r(p - 4), S_growth=gr, S_avg2y=(r(p - 4) + r(p - 8)) / 2, S_half=(r(p - 1) + r(p - 4)) / 2, S_season=r(p - 1) * np.mean(st) if len(st) >= 2 else nan,
                S_avg3=a(1, 3), S_avg4=a(1, 4), S_avg6=a(1, 6), S_avg4_season=a(1, 4) * np.mean(ix) if ix else nan, S_yago_g4=r(p - 4) * a(1, 4) / a(5, 8), S_mix=(gr + a(1, 4)) / 2,
                M_avg4=m['avg4'], M_last=m['last'], M_yago=m['yago'], M_yago_g=m['yago_g'])
P = pd.DataFrame([row(p) for p in pd.period_range('2014Q1', '2026Q3', freq='Q') if p in R.index]); num = [c for c in P if c[:2] in ('S_', 'M_', 'F_')] + ['form', 'actual']
bad = P[P[num].isna().any(axis=1)]; print(f'figure: {FIG}, values: {MODE}\nnot scored:', [(q, [c for c in num if pd.isna(P.loc[i, c])]) for i, q in bad.quarter.items()]); P = P.drop(bad.index).reset_index(drop=True)
yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); last8 = P.index >= len(P) - 8; P['lead'] = (P.results_date - P.forecast_date).dt.days
miss = lambda c, k: ((P[c] / P.actual - 1).abs() * 100)[k]
A = [c for c in P if c.startswith('S_')]; MK = [c for c in P if c.startswith('M_')]; B = [c for c in P if c.startswith('F_')]
def rec(f, s, k): a, b = miss(f, k), miss(s, k); return int(((a < b) & (P.lead[k] > 0)).sum()), len(a), a.mean(), b.mean()
def verdict(won, n, a, b, l8, la, lb): return 'too few' if n < 12 else 'worth building' if won / n >= .7 and l8 >= 5 and a < b else 'caution' if a <= .9 * b and won / n >= .5 else 'skip'
def judge(f, s, k=None):
    k = out if k is None else k; w0, n, a, b = rec(f, s, k); l8, _, la, lb = rec(f, s, last8); return verdict(w0, n, a, b, l8, la, lb), w0, n, a, b, l8, la, lb
print(f'{len(P)} quarters, {P.quarter.iloc[0]} to {P.quarter.iloc[-1]}; counted (outside 2020 to 2023): {out.sum()}; lead days shortest {P.lead.min()}, median {P.lead.median():.0f}')
print('\naverage miss %, counted / last 8 / all'); [print(f'  {c:14}{miss(c, out).mean():7.2f}{miss(c, last8).mean():7.2f}{miss(c, out | ~out).mean():7.2f}') for c in ['form'] + B + A + MK]
views = {'counted': out, 'last 8': last8, 'all': out | ~out, 'before 2020': yr < 2020, '2024 on': yr >= 2024, '2020 to 2023': ~out, 'counted, not seen': out & ~P.quarter.isin(SEEN), 'counted, no tax quarters': out & ~P.quarter.isin(TAX)}
for name, pool, f in [('GRADE A (no registrations)', A, 'form'), ('GRADE A with whole-market registrations among the rivals', A + MK, 'form'), ('GRADE B (our own shorter forms)', B, 'form')]:
    h = min(pool, key=lambda c: miss(c, out).mean()); v = judge(f, h); print(f'\n== {name}: hardest {h} -> {v[0]}: {v[1]} of {v[2]} won, miss {v[3]:.2f} v {v[4]:.2f}; last 8 {v[5]} won, {v[6]:.2f} v {v[7]:.2f}')
    print('   one win flipped:', verdict(v[1] - 1, *v[2:]), '; one win of the last 8 flipped:', verdict(v[1] - 1, v[2], v[3], v[4], v[5] - 1, v[6], v[7]))
    for n, k in views.items():
        if k.sum(): r = rec(f, h, k); print(f'   {n:26}{r[0]:3} of {r[1]:<3}{r[2]:7.2f} v{r[3]:7.2f}')
    ch = {}
    for i in P.index[out]:
        k = out & (P.index != i); h2 = min(pool, key=lambda c: miss(c, k).mean()); w0, n, a, b = rec(f, h2, k); l = judge(f, h2); ch.setdefault((verdict(w0, n, a, b, l[5], 0, 0), h2), []).append(P.quarter[i])
    print('   each counted quarter removed in turn:', {f'{a} v {b}': (len(q) if len(q) > 4 else q) for (a, b), q in ch.items()})
    print('   against every rival, counted:', '; '.join(f'{c} {rec(f, c, out)[0]}/{out.sum()}' for c in pool))
hA = min(A, key=lambda c: miss(c, out).mean()); print('\n== shorter forms and whole-market forms against', hA)
for c in B + MK: v = judge(c, hA); print(f'   {c:12}{v[1]:3} of {v[2]}, miss {v[3]:.2f} v {v[4]:.2f}, last 8 {v[5]} -> {v[0]}')
d = lambda c: int((np.sign(P[c] - P.S_last) == np.sign(P.actual - P.S_last))[out].sum()); print(f'\ndirection against last quarter: {d("form")} of {out.sum()}; whole market {d("M_avg4")}')
t = P[['quarter', 'lead', 'actual', 'form', hA, 'M_avg4']].copy(); [t.__setitem__(c + ' %', (P[c] / P.actual - 1) * 100) for c in ['form', hA, 'M_avg4']]
t['won'] = np.where((miss('form', out | ~out) < miss(hA, out | ~out)), 'yes', ''); print('\n' + t.round(1).to_string(index=False)); P.to_csv(H / f'data/periods_{FIG}_{MODE}.csv', index=False)
