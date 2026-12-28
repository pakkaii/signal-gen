"""Scores the formula fixed in frozen_choices.json. Inputs: monthly_units.csv, national.csv, weekly_check.csv (build_signal.py), reported_cum.csv.
Output: periods.csv, scores.csv and the printed report."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from units import CORE, LYNN, PLANT
LYNN_FROM = '2020-03'          # changed only to the month RWE's report gives (see reported notes)
NAMES_A = ['ya', 'last', 'mean_ya_last', 'avg3', 'avg4', 'avg6', 'avg8', 'ya2', 'ya_growth', 'last_season', 'avg4_season', 'ya_avg3', 'ya_avg4', 'ya_avg6',
           'ya_avg8', 'nat_ya', 'nat_last', 'nat_avg4', 'nat_avg8', 'nat_ya2', 'nat_mix', 'nat_ya_half', 'nat_last_half', 'nat_avg4_half', 'nat_line']
NAMES_B = ['raw', 'r_last', 'r_ya', 'r_avg8', 'pemb']

def reported():
    """Quarters and half-years from first-printed running totals (GWh)."""
    r = pd.read_csv(H / 'reported_cum.csv'); T = {(int(y), s): v for y, s, v in zip(r.year, r.span, r.gwh) if pd.notna(v)}
    Q, S = {}, {}
    for y in range(2015, 2027):
        g = lambda s: T.get((y, s), np.nan)
        for k, v in {1: g('Q1'), 2: g('H1') - g('Q1'), 3: g('9M') - g('H1'), 4: g('FY') - g('9M')}.items():
            if v == v: Q[pd.Period(f'{y}Q{k}', 'Q')] = v
        for k, v in {1: g('H1'), 2: g('FY') - g('H1')}.items():
            if v == v and y <= 2019: S[(y, k)] = v
    return Q, S

def signals(col='metered_gwh', drop=None, only=None):
    """GWh per month: the count (planned x k before February 2019)."""
    m = pd.read_csv(H / 'monthly_units.csv'); m['plant'] = m.unit.map(PLANT)
    m = m[m.unit.isin(CORE) | ((m.unit == LYNN) & (m.month >= LYNN_FROM))]
    if drop: m = m[m.plant != drop]
    if only: m = m[m.plant.isin(only)]
    a = m.groupby('month')[[col, 'planned_gwh']].sum(min_count=1)
    o = a.loc['2019-02':'2019-06']; k = o[col].sum() / o.planned_gwh.sum()
    s = a[col].where(a.index >= '2019-02', a.planned_gwh * k)
    return s, k

def cover():
    m = pd.read_csv(H / 'monthly_units.csv'); m = m[m.unit.isin(CORE) | ((m.unit == LYNN) & (m.month >= LYNN_FROM))]
    hh = m.month.map(lambda x: pd.Period(x, 'M').days_in_month * 48)
    m['c'] = np.where(m.month >= '2019-02', m.halfhours / hh, m.planned_hours * 2 / hh)
    n = m[m.unit.isin(CORE)].groupby('month').unit.nunique()
    c = m.groupby('month').c.min(); c[n < 13] = 0; return c

def agg(s, quarterly):
    """Sum of whole quarters or half-years; a missing month gives no value."""
    out = {}
    for y in range(2015, 2027):
        for k in range(1, 5 if quarterly else 3):
            n = 3 if quarterly else 6; ms = [f'{y}-{i:02d}' for i in range((k - 1) * n + 1, k * n + 1)]
            v = s.reindex(ms); key = pd.Period(f'{y}Q{k}', 'Q') if quarterly else (y, k)
            if v.notna().all(): out[key] = v.sum()
    return out

def back(key, i, quarterly):
    if quarterly: return key - i
    t = key[0] * 2 + key[1] - 1 - i; return (t // 2, t % 2 + 1)

def forecasts(A, X, N, P, quarterly):
    """One row per period with a reported figure and a count. A reported, X count, N national, P Pembroke and Staythorpe."""
    per = 4 if quarterly else 2; rows = []; nq = lambda n: n if quarterly else -(-n // 2)
    first = min(A)
    for t in sorted(A):
        if t not in X: continue
        b = lambda i: back(t, i, quarterly); K = {k: v for k, v in A.items() if k < t}; a = lambda i: K.get(b(i), np.nan)
        def ratio(Z, n, need):
            ks = [b(i) for i in range(1, n + 1)]; ks = [k for k in ks if k in K and k in Z]
            return sum(K[k] for k in ks) / sum(Z[k] for k in ks) if len(ks) >= need else np.nan
        need = 4 if quarterly else 1
        f = dict(main=X[t] * ratio(X, per, need))
        avg = lambda n: np.mean([a(i) for i in range(1, nq(n) + 1)])
        f['ya'], f['last'] = a(per), a(1); f['mean_ya_last'] = (f['ya'] + f['last']) / 2
        for n in (3, 4, 6, 8): f[f'avg{n}'] = avg(n)
        f['ya2'] = (a(per) + a(2 * per)) / 2
        f['ya_growth'] = a(per) * a(1) / a(per + 1)
        same = [k for k in K if (k.quarter == t.quarter if quarterly else k[1] == t[1])]
        st = [K[k] / K[back(k, 1, quarterly)] for k in same if back(k, 1, quarterly) in K]
        f['last_season'] = a(1) * np.mean(st) if st else np.nan
        sh = [K[k] / np.mean([K[back(k, i, quarterly)] for i in range(1, per + 1)]) for k in same if all(back(k, i, quarterly) in K for i in range(1, per + 1))]
        f['avg4_season'] = avg(4) * np.mean(sh) if sh else np.nan
        for n in (3, 4, 6, 8): f[f'ya_avg{n}'] = (f['ya'] + f[f'avg{n}']) / 2
        s = lambda i: K[b(i)] / N[b(i)] if b(i) in K and b(i) in N else np.nan
        nt = N.get(t, np.nan)
        f['nat_ya'], f['nat_last'] = nt * s(per), nt * s(1)
        f['nat_avg4'] = nt * ratio(N, per, per); f['nat_avg8'] = nt * ratio(N, 2 * per, 2 * per)
        f['nat_ya2'] = nt * (s(per) + s(2 * per)) / 2; f['nat_mix'] = (f['nat_ya'] + f['nat_last']) / 2
        for z in ('ya', 'last', 'avg4'): f[f'nat_{z}_half'] = (f[f'nat_{z}'] + f['ya']) / 2
        ks = [k for k in K if k in N]
        f['nat_line'] = np.polyval(np.polyfit([N[k] for k in ks], [K[k] for k in ks], 1), nt) if len(ks) >= (6 if quarterly else 4) else np.nan
        f['raw'] = X[t]; f['r_last'] = X[t] * ratio(X, 1, 1)
        f['r_ya'] = X[t] * K[b(per)] / X[b(per)] if b(per) in K and b(per) in X else np.nan
        f['r_avg8'] = X[t] * ratio(X, 2 * per, need); f['pemb'] = P[t] * ratio(P, per, need) if t in P else np.nan
        fb = [n for n in NAMES_A if f[n] != f[n]]
        for n in fb: f[n] = f['ya']
        lab = str(t) if quarterly else f'{t[0]}H{t[1]}'
        rows.append(dict(period=lab, year=t.year if quarterly else t[0], part=t.quarter if quarterly else t[1], quarterly=quarterly, actual=A[t], count=X[t],
                         ratio=A[t] / X[t], fallbacks=' '.join(fb), **f))
    return pd.DataFrame(rows)

def build(col='metered_gwh', drop=None):
    Q, S = reported(); s, k = signals(col, drop); pq, _ = signals(col, only=['Pembroke', 'Staythorpe'])
    n = pd.read_csv(H / 'national.csv').set_index('month').gwh; c = cover(); fr = []
    for q, A in ((True, Q), (False, S)):
        d = forecasts(A, agg(s, q), agg(n, q), agg(pq, q), q)
        sp = 3 if q else 6
        d['cover'] = [min(c.get(f'{r.year}-{i:02d}', 0) for i in range((r.part - 1) * sp + 1, r.part * sp + 1)) for r in d.itertuples()]
        fr.append(d)
    d = pd.concat([fr[1], fr[0]], ignore_index=True)
    w = pd.read_csv(H / 'weekly_check.csv'); W = pd.read_csv(H / 'monthly_units.csv'); W = W[W.unit.isin(CORE) & W.month.between('2019-02', '2019-09')].groupby('month')[['metered_gwh', 'planned_gwh']].sum()
    corr, sd = w.mwh.corr(w.plan), (W.metered_gwh / W.planned_gwh).std(); ok = corr >= .95 and sd <= .03
    d['planned'] = [(not r.quarterly) and (r.year < 2019 or r.part == 1 or r.year == 2019) for r in d.itertuples()]
    d['scored'] = d.main.notna() & d.ya.notna() & (d.cover >= .9)
    d['counted'] = d.scored & ~d.year.between(2020, 2023) & (d.quarterly | ok)
    d.attrs.update(k=k, corr=corr, sd=sd, ok=ok); return d

def misses(d, n, kind):
    e = (d[n] - d.actual).abs()
    if kind == 1: return e / d.actual * 100
    base = d.groupby('quarterly').actual.transform('mean'); return e / base * 100

def verdict(d, names, kind):
    m = {n: misses(d, n, kind) for n in ['main'] + names}; hard = min(names, key=lambda n: m[n].mean()); win = m['main'] < m[hard]
    n, w, l8, a, b = len(d), int(win.sum()), int(win.tail(8).sum()), m['main'].mean(), m[hard].mean()
    v = 'too few' if n < 12 else 'worth building' if w >= .7 * n and l8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w >= n / 2 else 'skip'
    return dict(n=n, wins=w, last8=l8, miss=round(a, 2), hardest=hard, rival_miss=round(b, 2), verdict=v), m, win

if __name__ == '__main__':
    pd.set_option('display.width', 250); d = build(); d.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
    print({k: round(float(v), 4) for k, v in d.attrs.items()})
    print(d[['period', 'actual', 'count', 'ratio', 'cover', 'main', 'ya', 'last', 'nat_ya', 'nat_avg4', 'scored', 'counted', 'fallbacks']].round(3).to_string(index=False))
    c = d[d.counted]; rows = []
    for g, names in (('A', NAMES_A), ('B', NAMES_B)):
        for kind in (1, 2):
            for v, x in {'counted': c, 'quarters only': c[c.quarterly], 'half-years only': c[~c.quarterly], 'last 8': c.tail(8), 'all scored': d[d.scored]}.items():
                if len(x) == 0: continue
                r, m, win = verdict(x, names, kind); rows.append(dict(grade=g, measure=kind, view=v, **r)); print(f'grade {g} measure {kind} {v:16}', r)
                if v == 'counted':
                    print('   every rival (miss, our wins):', {n: (round(m[n].mean(), 2), int((m["main"] < m[n]).sum())) for n in sorted(names, key=lambda n: m[n].mean())})
                    print('   by period:', {p: (round(a, 1), round(b, 1)) for p, a, b in zip(x.period, m['main'], m[r['hardest']])})
    pd.DataFrame(rows).to_csv(H / 'scores.csv', index=False)
