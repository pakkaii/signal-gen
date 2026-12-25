"""Stock clock pool. Rules: frozen_choices.json. Written before any margin was collected.
Needs members.csv, prices.csv and the figures (figures.csv from SEC and Quartr; data/figures_hk.csv, local only): firm, period (YYYY-MM of its last month), months, revenue, cost, inventory, released, seen, source.
score.py            real figures: totals to the screen, every period to data/periods.csv (local)
score.py --fake     random margins only, to check that the program runs (used before the inputs were saved)"""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan; FAKE = '--fake' in sys.argv
M = pd.read_csv(H / 'members.csv').set_index('firm'); PR = pd.read_csv(H / 'prices.csv'); PR.index = pd.PeriodIndex(PR.month, freq='M'); PR = PR.drop(columns='month')
if FAKE:
    r = np.random.default_rng(1); T = []
    for f, m in M.iterrows():
        q = 12 // m.periods_per_year
        for e in pd.period_range('2011-03', '2026-09', freq='M')[::q] if q == 3 else pd.period_range('2011-06', '2026-06', freq='M')[::6]:
            rev = 100 * (1 + .1 * r.random()); T.append(dict(firm=f, period=str(e), months=q, revenue=rev, cost=rev * (.8 + .04 * r.normal()), inventory=80 * (1 + .1 * r.random()) * q / 3, released=(e + 2).start_time, seen=0, source='fake'))
    F = pd.DataFrame(T)
else: F = pd.concat([pd.read_csv(p, parse_dates=['released']) for p in (H / 'figures.csv', H / 'data/figures_hk.csv') if p.exists()], ignore_index=True)
F['released'] = pd.to_datetime(F.released); F['m'] = 1 - F.cost / F.revenue; assert not F.duplicated(['firm', 'period']).any()
Q = {f: g.set_index('period').sort_index() for f, g in F.groupby('firm')}
STEEL = 'ippi_hot_rolled'; FLAT = [30, 60, 90, 120, 180, 270]
def step(f): return 12 // int(M.periods_per_year[f])
def back(f, p, n=1): return str(pd.Period(p, 'M') - n * step(f))
from functools import lru_cache
@lru_cache(None)
def series(f, now):                                                    # price as known for the forecast of period `now`: steel's last month is not out yet
    s = PR[f'{M.price[f]}_{M.currency[f]}'].dropna().copy()
    if M.price[f] == STEEL and pd.Period(now, 'M') in s.index: s[pd.Period(now, 'M')] = s[pd.Period(now, 'M') - 1]
    return s[:pd.Period(now, 'M')]
def mean(s, f, p, L=0):
    j = s.index.get_indexer([pd.Period(p, 'M') - L])[0]; n = step(f); return float(s.values[j - n + 1:j + 1].mean()) if j - n + 1 >= 0 else nan
CL = {}
def clock(f, now, D):
    k = (f, now, round(D, 2))
    if k not in CL:
        s = series(f, now); v = s.values; a = min(1, 30.4 / D); c = v.copy()
        for i in range(1, len(v)): c[i] = c[i - 1] + a * (v[i] - c[i - 1])
        CL[k] = (pd.Series(c, s.index), s)
    return CL[k]
def K(f, p, now, D): c, s = clock(f, now, D); return mean(c, f, p) / mean(s, f, p)
MD = {(f, p): v for f in Q for p, v in Q[f].m.items()}; RD = {(f, p): v for f in Q for p, v in Q[f].released.items()}
def m(f, p): return MD.get((f, p), nan)
def days(f, l):
    q = Q[f]; a = [q.inventory.get(x, nan) for x in (l, back(f, l))]; a = [x for x in a if pd.notna(x)]
    return float(np.clip(np.mean(a) / q.cost[l] * step(f) * 30.4, 15, 400)) if a else nan
def fdate(f, p):
    d = pd.Period(p, 'M').end_time.normalize() + pd.Timedelta(days=10); l = back(f, p)
    return max(d, Q[f].released[l]) if l in Q[f].index else pd.NaT
def clockform(f, p, base, D, slope=1, dollar=False):
    s, out, Kn = M.good_share[f], [], K(f, p, p, D)
    for i in base:
        Ki, c = K(f, i, p, D), s * (1 - m(f, i))
        if dollar:
            S = series(f, p); r = mean(S, f, p) / mean(S, f, i); rev = 1 + c / Ki * (r - 1); out.append(1 - ((1 - s) * (1 - m(f, i)) + c * Kn / Ki * r) / rev)
        else: out.append(m(f, i) - slope * c * (Kn - Ki) / Ki)
    return np.mean(out)
def bases(f, p, how): n = 1 if how == 'one' else int(M.periods_per_year[f]); return [back(f, p, i) for i in range(1, n + 1)]
# ---- the plain price rivals
@lru_cache(None)
def level(f, p, L, gap, carry): s = series(f, p if carry else str(PR.index[-1])); return mean(s, f, p) / mean(s, f, p, L) - 1 if gap else np.log(mean(s, f, p, L))
def x(f, p, now, L, gap): return level(f, p, L, gap, p == now)           # `now`: steel's last month is not out yet
def early(f, d): return [p for p in Q[f].index if RD[f, p] <= d]                       # periods in print on day d
def pairs(f, d, now, L, gap, how):
    X, Y, Z = [], [], []
    for p in early(f, d):
        b = bases(f, p, how)
        if any(pd.isna(m(f, i)) for i in b) or pd.isna(m(f, p)): continue
        v = x(f, p, now, L, gap) - np.mean([x(f, i, now, L, gap) for i in b])
        if pd.notna(v): X.append(v); Y.append(m(f, p) - np.mean([m(f, i) for i in b])); Z.append(M.good_share[f] * (1 - np.mean([m(f, i) for i in b])))
    return np.array(X), np.array(Y), np.array(Z)
def fit(data):                                                         # data: {L: (X, Y)}; least squares through zero, lag with the smallest squared miss
    best = None
    for L, (X, Y) in data.items():
        b = X @ Y / (X @ X) if len(X) and X @ X > 0 else 0; e = ((Y - b * X) ** 2).sum() / max(len(X), 1)
        if best is None or e < best[0]: best = (e, L, b)
    return best[1:]
POOL = {}
def poolfit(d, gap, how):
    k = (d, gap, how)
    if k not in POOL:
        data, n = {}, 0
        for L in range(1 if gap else 0, 10):
            A = [pairs(g, d, str((d.to_period('M') - 1)), L, gap, how) for g in Q]; X = np.concatenate([a[0] * a[2] for a in A]); data[L] = (X, np.concatenate([a[1] for a in A])); n = len(X)
        POOL[k] = fit(data) if n >= 20 else (1, 0.)
    return POOL[k]
def price_rule(f, p, d, gap, how, pool=False):
    b = bases(f, p, how); mb = np.mean([m(f, i) for i in b]); sc = M.good_share[f] * (1 - mb); own = None if pool else {L: pairs(f, d, p, L, gap, how)[:2] for L in range(1 if gap else 0, 10)}
    if pool or min(len(v[0]) for v in own.values()) < 8: L, s = poolfit(d, gap, how); s *= sc
    else: L, s = fit(own)
    return mb + s * (x(f, p, p, L, gap) - np.mean([x(f, i, p, L, gap) for i in b]))
# ---- every period
ROW = []
for f in Q:
    for p in Q[f].index:
        pr = [back(f, p, i) for i in range(1, 5)]
        if p < '2012-01' or any(pd.isna(m(f, i)) for i in pr) or pd.isna(m(f, p)) or not pd.Period(p, 'M') in PR.index: continue
        d = fdate(f, p); D = days(f, pr[0])
        if pd.isna(D) or Q[f].released[p] <= d: continue
        ROW.append(dict(firm=f, story=M.story[f], period=p, forecast=d, released=Q[f].released[p], lead=(Q[f].released[p] - d).days, D=D, seen=Q[f].seen[p], actual=m(f, p)))
P = pd.DataFrame(ROW).sort_values(['forecast', 'firm']).reset_index(drop=True); y = P.period.str[:4].astype(int); P['counted'] = (P.period >= '2013-01') & ~y.between(2020, 2023)
for j, r in P.iterrows():
    f, p, d = r.firm, r.period, r.forecast; yr, one = bases(f, p, 'year'), bases(f, p, 'one'); v = {}
    v['main'], v['A_last'], v['C_dollar'] = clockform(f, p, yr, r.D), clockform(f, p, one, r.D), clockform(f, p, yr, r.D, dollar=True)
    for a in FLAT: v[f'flat{a}'] = clockform(f, p, yr, a)
    v['last'], v['year_ago'] = m(f, back(f, p)), m(f, back(f, p, int(M.periods_per_year[f]))); v['avg4'] = np.mean([m(f, back(f, p, i)) for i in range(1, 5)]); v['avg_year'] = np.mean([m(f, i) for i in yr]); v['trend'] = 2 * v['last'] - m(f, back(f, p, 2))
    for n, g, h in (('price_lag', 0, 'one'), ('price_lag_year', 0, 'year'), ('price_gap', 1, 'one'), ('price_gap_year', 1, 'year')): v[n] = price_rule(f, p, d, g, h)
    v['price_gap_pool'] = price_rule(f, p, d, 1, 'year', pool=True)
    for a, b in v.items(): P.loc[j, a] = b
for j, r in P.iterrows():                                              # choices made on all firms' earlier periods
    e = P[P.released <= r.forecast]; ok = len(e) >= 20
    if ok:
        X, Y = e.main - e.avg_year, e.actual - e.avg_year; b = (X @ Y) / (X @ X); a = min(FLAT, key=lambda a: (e[f'flat{a}'] - e.actual).abs().groupby(e.firm).mean().mean())
    else: b, a = 1, 90
    P.loc[j, 'B_slope'] = r.avg_year + b * (r.main - r.avg_year); P.loc[j, 'slope_used'] = b; P.loc[j, 'flat_chosen'] = r[f'flat{a}']; P.loc[j, 'flat_age_used'] = a
RIV = ['last', 'year_ago', 'avg4', 'avg_year', 'trend', 'price_lag', 'price_lag_year', 'price_gap', 'price_gap_year', 'price_gap_pool', 'flat_chosen']; OWN = ['main', 'A_last', 'B_slope', 'C_dollar'] + [f'flat{a}' for a in FLAT]
bad = P[P[RIV + OWN].isna().any(axis=1)]; assert not len(bad), bad[['firm', 'period']]
E = (P[RIV + OWN].sub(P.actual, axis=0)).abs() * 100
def judge(k, form='main', riv=RIV):                                    # the whole rule on a set of periods
    e, g = E[k], P.firm[k]; fm = e.groupby(g).mean(); mm = fm.mean(); h = min(riv, key=lambda r: mm[r]); w = e[form] < e[h]; last = P[k].groupby('firm').tail(8).index; R = dict(hard=h, us=mm[form], them=mm[h], wins=int(w.sum()), n=len(w), l8=w[last].mean())
    fh = fm[riv].idxmin(axis=1); per = pd.DataFrame({'us': fm[form], 'hard': fh, 'them': [fm.loc[i, fh[i]] for i in fm.index]}); own = e[form] < pd.Series([e.loc[i, fh[g[i]]] for i in e.index], e.index)
    per['wins'], per['n'] = own.groupby(g).sum(), own.groupby(g).size(); per['ratio'] = per.us / per.them; per['beats'] = (per.us < per.them) & (per.wins >= per.n / 2); per['story'] = M.story
    st = per.groupby('story').agg(firms=('us', 'size'), ratio=('ratio', 'mean'), wins=('wins', 'sum'), n=('n', 'sum')); st['beats'] = (st.ratio < 1) & (st.wins >= st.n / 2)
    most = per.beats.sum() > len(per) / 2 and st.beats.sum() > len(st) / 2; ws = R['wins'] / R['n']
    R['verdict'] = 'worth building' if R['us'] < R['them'] and ws >= .7 and R['l8'] >= .625 and most else 'build with caution' if R['us'] <= .9 * R['them'] and ws >= .5 and most else 'skip'
    return R | dict(firms=f'{per.beats.sum()}/{len(per)}', stories=f'{st.beats.sum()}/{len(st)}'), per, st
say = lambda t, R: print(f"{t:34} us {R['us']:.2f} v {R['them']:.2f} ({R['hard']}), won {R['wins']}/{R['n']} = {R['wins'] / R['n']:.0%}, last 8 {R['l8']:.0%}, firms {R['firms']}, stories {R['stories']} -> {R['verdict']}")
c = P.counted; R, per, st = judge(c)
print('FAKE FIGURES, a test of the program only\n' if FAKE else '', f'{len(P)} firm-periods, {c.sum()} counted; misses in points of margin, average over firms\n'); say('VERDICT', R)
print('\nAverage miss of every version, counted:'); print(E[c].groupby(P.firm[c]).mean().mean().sort_values().round(3).to_string())
print('\nBy firm\n', per.round(2).to_string()); print('\nBy price story\n', st.round(2).to_string())
print('\nWins of the main formula against each rival, counted:', {r: f'{int((E.main < E[r])[c].sum())}/{c.sum()}' for r in RIV})
NS = [r for r in RIV if r != 'flat_chosen']; say('without the rival that uses our signal', judge(c, riv=NS)[0])
for t, k in {'without the periods seen': c & (P.seen == 0), 'before 2020': c & (P.period < '2020'), '2024 on': c & (P.period > '2024'), '2020 to 2023 (not counted)': P.period.str[:4].astype(int).between(2020, 2023), 'all': c | ~c}.items():
    if k.sum(): say(t, judge(k)[0])
print('\nOwn stock days against other versions, same rule:')
for v in OWN[1:]: say(v, judge(c, v)[0])
print('\nLeaving out one at a time, whole rule:')
for i in M.index.intersection(P.firm.unique()): say('without ' + i, judge(c & (P.firm != i))[0])
for i in sorted(P.story.unique()): say('without ' + i, judge(c & (P.story != i))[0])
qk = P.period.map(lambda p: str(pd.Period(p, 'M').asfreq('Q'))); L = {q: judge(c & (qk != q))[0] for q in sorted(qk[c].unique())}; print('one calendar quarter out:', pd.Series([v['verdict'] for v in L.values()]).value_counts().to_dict(), '; ratio of misses from', round(min(v['us'] / v['them'] for v in L.values()), 3), 'to', round(max(v['us'] / v['them'] for v in L.values()), 3), '; other verdicts:', [q for q, v in L.items() if v['verdict'] != R['verdict']])
up = np.sign(P.main - P['last']) == np.sign(P.actual - P['last']); print('\nright direction against last period:', f'{int(up[c].sum())}/{c.sum()}', '; lead days: shortest', P.lead[c].min(), 'middle', P.lead[c].median(), '; average stock days', P[c].groupby('firm').D.mean().round().to_dict())
print('usual move from period to period, points:', E['last'][c].groupby(P.firm[c]).mean().round(2).to_dict()); print('slope fitted on earlier periods, last value:', round(P.slope_used.iloc[-1], 2), '; flat ages chosen:', P.flat_age_used[c].value_counts().to_dict())
if not FAKE: P.to_csv(H / 'data/periods.csv', index=False, float_format='%.5g')
