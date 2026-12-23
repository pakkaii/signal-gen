"""Part A of frozen_choices.json: do older games in a series get more positive Steam reviews when a new one launches? Disk data only."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'f_steam_players'; rng = np.random.default_rng(20261223)
r = pd.read_csv(D / 'reviews_monthly.csv', dtype={'appid': str}); r = r[r.kind == 'base']; A = pd.read_csv(D / 'apps.csv', dtype=str).set_index('appid')
idx = pd.period_range('2010-10', '2026-10', freq='M')
def wide(col, d): w = d.pivot_table(index='month', columns='appid', values=col, aggfunc='sum'); w.index = pd.PeriodIndex(w.index, freq='M'); return w.reindex(idx)
U = wide('up', r); first = {a: U[a].first_valid_index() for a in U}; U = U.apply(lambda s: s.where(s.index < s.first_valid_index(), s.fillna(0)))
p = pd.read_csv(D / 'players_monthly.csv', dtype={'appid': str}); P = wide('avg_players', p)
E = pd.read_csv(H / 'events.csv'); E['m'] = pd.PeriodIndex(E.month, freq='M'); E['old'] = E.older_apps.str.split(';')
SER = {}                                                    # events touching each app's series
for e in E.itertuples():
    for a in e.old: SER.setdefault(a, set()).add(e.m)
if '--corrected' in sys.argv:                                # review: siblings never listed as older titles were still used as controls
    for sib, kin in ((['973760', '1284410'], '292030'), (['684450'], '464920')):
        for a in sib: SER.setdefault(a, set()).update(SER[kin])
W = {'run-up': (-3, -1), 'launch': (0, 2), 'after': (3, 5)}
def mean(X, a, m, lo, hi):
    if m + hi > idx[-1] or m + lo < idx[0]: return np.nan
    return X.loc[m + lo:m + hi, a].mean()
def keep(m, apps): return [a for a in apps if a in U and first[a] + 13 <= m and mean(U, a, m, -12, -4) >= 10]
def controls(m, skip, w):
    lo, hi = W[w]; v = []
    for a in U:
        if a in skip or first[a] + 24 > m or any(abs((m - x).n) <= 6 for x in SER.get(a, ())): continue
        b = mean(U, a, m, -12, -4); c = mean(U, a, m, lo, hi)
        if b >= 10 and c > 0: v.append(np.log(c / b))
    return (np.median(v), len(v)) if len(v) >= 5 else (np.nan, len(v))
CACHE = {}
def lift(m, apps, w, series):
    lo, hi = W[w]; b = sum(mean(U, a, m, -12, -4) for a in apps); c = sum(mean(U, a, m, lo, hi) for a in apps); k = (m, w, series)
    if k not in CACHE: CACHE[k] = controls(m, series, w)
    g, n = CACHE[k]; return (np.log(c / b) - g if c > 0 else np.nan), b, c, g, n
series = lambda old: frozenset(old)
rows = []
for e in E.itertuples():
    k = keep(e.m, e.old); o = dict(event=e.event, cls=e._2 if hasattr(e, '_2') else getattr(e, 'class', ''), company=e.company, month=e.month, older_titles='; '.join(A.title[a] for a in k), dropped='; '.join(A.title[a] for a in e.old if a not in k))
    if k:
        for w in W:
            L, b, c, g, n = lift(e.m, k, w, series(e.old)); o[w + '_lift_pct'] = round((np.exp(L) - 1) * 100, 1) if L == L else np.nan
            if w == 'launch':
                co = A.index[A.company == e.company]; tot = np.nansum([mean(U, a, e.m, 0, 2) for a in co if a in U]); extra = c - b * np.exp(g)
                o.update(base_month=round(b, 1), launch_month=round(c, 1), controls_pct=round((np.exp(g) - 1) * 100, 1), n_controls=n, extra_month=round(extra, 1), size_pct=round(extra / tot * 100, 1), _L=L)
        q = lambda lo, hi: sum(np.nan_to_num(mean(P, a, e.m, lo, hi)) for a in k if a in P); b0 = q(-12, -4); o['players_raw_pct'] = round((q(0, 2) / b0 - 1) * 100, 1) if b0 else np.nan
    rows.append(o)
R = pd.DataFrame(rows); R['cls'] = E['class'].values; R.drop(columns='_L').to_csv(H / ('lift_corrected.csv' if '--corrected' in sys.argv else 'lift.csv'), index=False)
pd.set_option('display.width', 250); print(R.drop(columns=['_L', 'dropped', 'older_titles']).to_string()); print('\ndropped older titles:', R[R.dropped != ''][['event', 'dropped']].to_string())
S = R[(R.cls == 'sequel') & R._L.notna()]; med = lambda c: S[c].median()
print(f'\nSEQUELS {len(S)}: median lift run-up {med("run-up_lift_pct"):.0f}%, launch {med("launch_lift_pct"):.0f}%, after {med("after_lift_pct"):.0f}%; above zero {(S._L > 0).sum()}; size median {med("size_pct"):.1f}%, at least 5% in {(S.size_pct >= 5).sum()}')
ev = [(e.m, e.old) for e in E.itertuples() if e.event in set(S.event)]; pool = []
for m, old in ev:
    c = [x for x in idx[12:-2] if all(abs((x - y).n) >= 9 for a in old for y in SER[a])]; v = []
    for x in c:
        k = keep(x, old)
        if k: L = lift(x, k, 'launch', series(old))[0]; v += [L] if L == L else []
    pool.append(np.array(v))
bad = [i for i, v in enumerate(pool) if len(v) < 5]; print('events with fewer than 5 placebo months:', [S.event.iloc[i] for i in bad])
use = [i for i in range(len(pool)) if i not in bad]; real = np.median(S._L.values[use]); draws = np.array([np.median([rng.choice(pool[i]) for i in use]) for _ in range(2000)]); up = np.array([np.mean([rng.choice(pool[i]) > 0 for i in use]) for _ in range(2000)])
print(f'chance: real median {np.exp(real) - 1:.1%} on {len(use)} events; placebo median {np.exp(np.median(draws)) - 1:.1%}, 95th {np.exp(np.quantile(draws, .95)) - 1:.1%}; share at least as large {np.mean(draws >= real):.4f}')
for c, g in R[R._L.notna()].groupby('cls'): print(f'{c}: {len(g)} events, median launch lift {g["launch_lift_pct"].median():.0f}%, above zero {(g._L > 0).sum()}')
