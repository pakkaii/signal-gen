"""Scores the forecast fixed in frozen_choices.json: Eneva's quarterly thermal generation from ONS per-plant output.
Inputs: plants_daily.csv (plants.py), WINDOWS and CAPACITY in plants.py, reported.csv. Output: quarters.csv, scores.csv.
Quarters are calendar quarters. Misses are percent of the reported figure, capped at 100%."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import plants
P = lambda s: pd.Period(s, 'Q')
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season', 'S_cap_last', 'S_cap_yearago']
SEEN = ['2024Q1', '2024Q2', '2024Q3', '2024Q4', '2025Q1', '2025Q3']          # seen by the idea scout before freezing


def in_window(label, day):
    return any(day >= pd.Timestamp(a) and (b is None or day <= pd.Timestamp(b)) for a, b in plants.WINDOWS.get(label, []))


def signal():
    d = pd.read_csv(H/'plants_daily.csv', parse_dates=['day']).set_index('day')
    keep = pd.DataFrame({c: [in_window(c, t) for t in d.index] for c in d.columns}, index=d.index)
    s = (d*keep).sum(axis=1).resample('QE').sum()/1000                            # GWh
    s.index = s.index.to_period('Q'); return s


def capacity(q):
    """Installed thermal MW in the plant set on the last day of quarter q (from plants.CAPACITY)."""
    day = q.end_time.normalize()
    return sum(mw for lab, mw, start in plants.CAPACITY if day >= pd.Timestamp(start) and in_window(lab, day))


def build():
    S = signal(); r = pd.read_csv(H/'reported.csv', parse_dates=['published'])
    A = {P(q): v for q, v in zip(r.quarter, r.thermal_gwh)}; PUB = {P(q): d for q, d in zip(r.quarter, r.published)}
    out = []
    for p in sorted(A):
        known = [k for k in A if PUB[k] < PUB[p]]
        both = [k for k in known if k in S.index]; last = max(both) if both else None
        row = dict(quarter=str(p), published=PUB[p].date(), actual=A[p], ons=S.get(p, np.nan))
        row['last_ratio'] = S[p]*A[last]/S[last] if last is not None and p in S.index and S[last] > 0 else np.nan
        row['ratio_from'] = str(last) if last is not None else ''
        row['yearago_ratio'] = S[p]*A[p-4]/S[p-4] if p-4 in known and p in S.index and S.get(p-4, 0) > 0 else np.nan
        row['plain_ons'] = S.get(p, np.nan)
        K = {k: A[k] for k in known}; g = lambda k: K[k]/K[k-4] if k in K and k-4 in K and K[k-4] > 0 else np.nan
        row['S_last'] = K.get(p-1, np.nan)
        row['S_yearago'] = K.get(p-4, np.nan)
        row['S_growth'] = K[p-1]*K[p-1]/K[p-2] if p-1 in K and p-2 in K and K[p-2] > 0 else np.nan
        row['S_avg4'] = np.mean([K[p-i] for i in range(1, 5)]) if all(p-i in K for i in range(1, 5)) else np.nan
        row['S_avg2y'] = (K[p-4]+K[p-8])/2 if p-4 in K and p-8 in K else np.nan
        gs = [g(p-i) for i in range(1, 4)]
        row['S_growth3'] = K[p-4]*np.mean(gs) if p-4 in K and not any(np.isnan(gs)) else np.nan
        sh = [K[k]/np.mean([K[k-i] for i in range(4)]) for k in K if k.quarter == p.quarter and all(k-i in K for i in range(4))]
        row['S_season'] = row['S_avg4']*np.mean(sh) if sh and not np.isnan(row['S_avg4']) else np.nan
        row['S_cap_last'] = K[p-1]*capacity(p)/capacity(p-1) if p-1 in K and capacity(p-1) > 0 else np.nan
        row['S_cap_yearago'] = K[p-4]*capacity(p)/capacity(p-4) if p-4 in K and capacity(p-4) > 0 else np.nan
        out.append(row)
    return pd.DataFrame(out)


def pmiss(x, c): return ((x[c]-x.actual).abs()/x.actual*100).clip(upper=100)


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pmiss(d, f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < pmiss(d, c)[k]).sum()), int(k.sum()), round(pmiss(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'quarters.csv', index=False, float_format='%.5g')
    print(d[['quarter', 'published', 'actual', 'ons', 'ratio_from', 'last_ratio', 'S_last', 'S_yearago']].round(1).to_string(index=False))
    pre = d.iloc[:-8].dropna(subset=['last_ratio'] + SIMPLE)                       # quarters before the last 8 where every simple forecast exists
    hard = min(SIMPLE, key=lambda c: pmiss(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} quarters before the last 8: {hard} ({pmiss(pre, hard).mean():.2f}%)')
    outside = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('last_ratio', 'plain_ons', 'yearago_ratio'):
        L8 = d.dropna(subset=[f]).tail(8)
        views = {'all': d, 'outside 2020-23': outside(d), 'outside, before the last 8': outside(d[~d.quarter.isin(L8.quarter)]), 'last 8': L8,
                 'last 8, not seen before freezing': L8[~L8.quarter.isin(SEEN)]}
        for v, x in views.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:14} {v:32} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%")
            if v in ('outside 2020-23', 'last 8'): print('      every simple (wins, of, miss):', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
