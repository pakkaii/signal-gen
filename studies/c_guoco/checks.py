"""Later look, after the first score: the main formula written a second time, extra rivals named afterwards, and what the subsidiary notices of Guoco itself say.
Prints totals and win counts only. checks.py [outfile]"""
import io, json, pathlib, statistics as st, sys, zipfile
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
z = zipfile.ZipFile(D / 'eurofxref.zip'); fx = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), index_col=0, parse_dates=True).sort_index(); fx = fx.apply(pd.to_numeric, errors='coerce')
Q = pd.DataFrame({'SGD': fx.HKD / fx.SGD, 'GBP': fx.HKD / fx.GBP, 'USD': fx.HKD / fx.USD}); d = pd.read_csv(D / 'printed.csv')
T = json.load(open(H / 'frozen_choices.json'))['counted']; C = dict(rank='GBP', guocoland='SGD', gl='USD')
def av(end, n, cur):
    e = pd.Timestamp(end) + pd.offsets.MonthEnd(0); return 1.0 if cur is None else Q.loc[(Q.index > e - pd.DateOffset(months=n) - pd.Timedelta(days=0)) & (Q.index <= e), cur].mean() if e.month == 12 else Q.loc[f'{e.year - (n == 12)}-{"07" if n == 12 else "01"}':f'{e.year}-06', cur].mean()
def prev(p, k): t = pd.Period(p, 'M') - 6 * k; return str(t)
def get(w, p, n, col): s = d[(d.who == w) & (d.period == p) & (d.months == n)][col]; return None if s.empty or pd.isna(s.iloc[0]) else float(s.iloc[0])
def hv(w, p, col='value_m', at=None):
    """half in HK$ m; with col = yearago_column_m the figures stand in the notices of p but belong to p less a year"""
    q = at or p; a = get(w, p, 6, col); c = C.get(w)
    if a is not None: return a * av(q, 6, c)
    f, h = get(w, p, 12, col), get(w, prev(p, 1), 6, col); return None if f is None or h is None else f * av(q, 12, c) - h * av(prev(q, 1), 6, c)
F, O = {}, {p: hv('guoco', p) for p in sorted(set(d[d.who == 'guoco'].period))}
for t in T:
    b = prev(t, 2); f = O[b] + hv('guocoland', t)
    for w in ('rank', 'gl', 'guocoland'):
        if w == 'rank' and b < '2011-07' or w == 'gl' and hv('gl', t) is None: 
            if w == 'rank': f += hv(w, t)
            continue
        if w == 'guocoland' and b <= '2018-06': f -= hv('property', b); continue
        old, new = hv(w, b), hv(w, t, 'yearago_column_m', b); f += (hv(w, t) if w != 'guocoland' else 0) - (new if new and abs(new / old - 1) < .3 else old)
    F[t] = f
e = lambda x, t: 100 * abs(x / O[t] - 1); out = []; pr = lambda *a: (print(*a), out.append(' '.join(map(str, a))))
m = lambda f, ms=T: st.mean(e(f[t], t) for t in ms); won = lambda f, ms=T: sum(e(F[t], t) < e(f[t], t) for t in ms)
pr('main formula written again: miss %.2f, last 8 %.2f' % (m(F), m(F, T[-8:])))
like = {p: v + ((hv('rank', p) or 0) * (157 / 181 if p == '2011-06' else 1) if p <= '2011-06' else 0) for p, v in O.items() if p >= '2010-06'}
pr('\nExtra rivals without the subsidiaries, thought of after the score: miss, last 8 miss, main won')
R = {}
for n in (5, 7, 8, 10): R[f'average of the last {n} halves'] = {t: st.mean([like[prev(t, k)] for k in range(1, n + 1) if prev(t, k) in like]) for t in T}
R['middle value of the last 6 halves'] = {t: st.median([like[prev(t, k)] for k in range(1, 7) if prev(t, k) in like]) for t in T}
R['middle value of the last 5 halves'] = {t: st.median([like[prev(t, k)] for k in range(1, 6) if prev(t, k) in like]) for t in T}
R['geometric average of the last 6 halves'] = {t: st.geometric_mean([like[prev(t, k)] for k in range(1, 7) if prev(t, k) in like]) for t in T}
R['half last half, half average of the last 6'] = {t: (like[prev(t, 1)] + st.mean([like[prev(t, k)] for k in range(1, 7) if prev(t, k) in like])) / 2 for t in T}
fl = {t: hv('property', prev(t, 2)) for t in T}
for k, r in sorted(R.items(), key=lambda x: m(x[1])): w = won(r); pr(f'  {k:46s} {m(r):5.1f} {m(r, T[-8:]):5.1f}  {w}  ', 'caution holds' if m(F) <= .9 * m(r) and w >= 8 else 'caution fails')
A6 = {t: st.mean([like[prev(t, k)] for k in range(1, 7) if prev(t, k) in like]) for t in T}
pr('\nHow far the figure itself moved from a year before: middle move %.0f%%, over 20%% in %d of 16' % (st.median(100 * abs(O[t] / like[prev(t, 2)] - 1) for t in T), sum(abs(O[t] / like[prev(t, 2)] - 1) > .2 for t in T)))
new = T[-8:]; pr('same booking rule (last 8): within 5%%: %d of 8, largest miss under 10%%: %s' % (sum(e(F[t], t) <= 5 for t in new), max(e(F[t], t) for t in new) < 10))
big = lambda f: 100 * sum(abs(f[t] - O[t]) for t in T) / sum(O[t] for t in T); pr('weighted by size: %.1f v %.1f' % (big(F), big(A6)))
if len(sys.argv) > 1: open(H / sys.argv[1], 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
