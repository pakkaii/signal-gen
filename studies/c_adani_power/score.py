"""Scores the forecast fixed in frozen_choices.json: Adani Power's quarterly units sold from the CEA daily generation report.
Inputs: stations_april_to_date.csv (stations.py), reported.csv. Output: quarters.csv, scores.csv.
Quarters are calendar quarters (2024Q2 = April-June 2024 = fiscal Q1 FY25). Misses are percent of the announced figure."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
P = lambda s: pd.Period(s, 'Q')
START = {'Mundra': None, 'Tiroda': None, 'Kawai': None, 'Udupi': None,
         'Raipur': P('2019Q4'), 'Raigarh': P('2020Q4'), 'Mahan': P('2022Q2'), 'Pathadi': P('2024Q4'), 'Butibori': P('2025Q2')}   # Muthiara never (frozen)
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']


def signal():
    s = pd.read_csv(H/'stations_april_to_date.csv', parse_dates=['quarter_end'])
    s['station'] = s.station.where(~s.station.str.startswith('Mundra'), 'Mundra')     # one Mundra row until 2020, then I&II and III
    cum = s.pivot_table(index='quarter_end', columns='station', values='april_to_date_mu', aggfunc='sum')
    cum.index = cum.index.to_period('Q'); out = {}
    for q in cum.index:
        if q.quarter != 2 and q-1 not in cum.index: continue                         # needs the previous quarter-end file
        tot = 0.0
        for st, start in START.items():
            if start is not None and q < start: continue
            tot += cum.at[q, st] if q.quarter == 2 else cum.at[q, st]-cum.at[q-1, st]   # April-June: the June file alone
        out[q] = tot/1000                                                            # billion units
    return pd.Series(out).sort_index()


def build():
    S = signal(); r = pd.read_csv(H/'reported.csv')
    A = {P(q): v for q, v in zip(r.quarter, r.units_sold_bu)}
    out = []
    for p in sorted(A):
        known = [k for k in A if k < p]                                            # every earlier quarter is announced before this release
        both = [k for k in known if k in S.index]
        last = max(both) if both else None
        row = dict(quarter=str(p), actual=A[p], signal=S.get(p, np.nan))
        row['last_ratio'] = S[p]*A[last]/S[last] if p in S.index and last is not None else np.nan
        row['ratio_from'] = str(last) if last is not None else ''
        row['yearago_ratio'] = S[p]*A[p-4]/S[p-4] if p in S.index and p-4 in S.index and p-4 in A else np.nan
        g = lambda k: A[k]/A[k-4] if k in A and k-4 in A else np.nan
        row['S_last'] = A.get(p-1, np.nan)
        row['S_yearago'] = A.get(p-4, np.nan)
        row['S_growth'] = A[p-1]*A[p-1]/A[p-2] if p-1 in A and p-2 in A else np.nan
        row['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(p-i in A for i in range(1, 5)) else np.nan
        row['S_avg2y'] = (A[p-4]+A[p-8])/2 if p-4 in A and p-8 in A else np.nan
        row['S_growth3'] = A[p-4]*np.mean([g(p-i) for i in range(1, 4)]) if p-4 in A and all(not np.isnan(g(p-i)) for i in range(1, 4)) else np.nan
        shares = [A[k]/np.mean([A[k-i] for i in range(0, 4)]) for k in known if k.quarter == p.quarter and all(k-i in A for i in range(4))]
        row['S_season'] = row['S_avg4']*np.mean(shares) if shares and not np.isnan(row['S_avg4']) else np.nan
        out.append(row)
    return pd.DataFrame(out)


def score(d, f, hard=None):
    d = d.dropna(subset=[f]); pm = lambda c: ((d[c]-d.actual).abs()/d.actual*100)
    e = pm(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < pm(c)[k]).sum()), int(k.sum()), round(pm(c)[k].mean(), 2) if k.any() else np.nan)
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]
    hard = hard or min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss_pct=round(e.mean(), 2), hardest=hard, hardest_miss_pct=res[hard][2],
                min_wins=min(res[c][0] for c in ok), all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'quarters.csv', index=False, float_format='%.4g')
    print(d[['quarter', 'actual', 'signal', 'ratio_from', 'last_ratio', 'yearago_ratio', 'S_last', 'S_yearago']].round(2).to_string(index=False))
    rows = []
    outside = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    hard = score(d, 'last_ratio')['hardest']                                       # fixed on the whole record, then used in every view
    for f in ('last_ratio', 'yearago_ratio'):
        for v, x in {'all': d, 'outside 2020-23': outside(d), 'last 8': d.dropna(subset=[f]).tail(8)}.items():
            s = score(x, f, hard); rows.append(dict(form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:14} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss_pct']}% v {s['hardest_miss_pct']}% ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
            if v == 'all': print('   ', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
