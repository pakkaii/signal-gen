"""Scores the forecast fixed in frozen_choices.json: Verbund's quarterly hydropower generation from Austrian hydro output on Energy-Charts.
Inputs: data/ec_at_<year>.json (Energy-Charts) and reported.csv (parse.py). Output: quarters.csv and printed scores."""
import json, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H/'data'
HYDRO = ['Hydro Run-of-River', 'Hydro water reservoir', 'Hydro pumped storage']


def signal():
    parts = []
    for p in sorted(D.glob('ec_at_*.json')):
        x = json.loads(p.read_text()); t = pd.to_datetime(x['unix_seconds'], unit='s', utc=True)
        v = {q['name']: q['data'] for q in x['production_types']}
        f = pd.DataFrame({k: pd.to_numeric(pd.Series(v.get(k, [None]*len(t))), errors='coerce').values for k in HYDRO}, index=t)
        parts.append(f)
    f = pd.concat(parts); f = f[~f.index.duplicated()].sort_index()
    step = f.index.to_series().diff().shift(-1).dt.total_seconds().div(3600).clip(upper=1).fillna(0.25)   # hours each reading stands for
    gwh = f.fillna(0).mul(step, axis=0)/1000
    gwh.index = gwh.index.tz_convert('Europe/Vienna')
    gap = f.isna().all(axis=1).groupby(gwh.index.to_period('Q')).mean()
    q = gwh.groupby(gwh.index.to_period('Q')).sum(); m = gwh.groupby(gwh.index.to_period('M')).sum()
    return q, m, gap


def two_months(m, p):
    a = [pd.Period(p.start_time, 'M'), pd.Period(p.start_time, 'M')+1]
    return m.loc[[x for x in a if x in m.index]]


def build(col, cut='full'):
    q, m, gap = signal(); r = pd.read_csv(H/'reported.csv', parse_dates=['release_date'])
    A = {pd.Period(x, 'Q'): v for x, v in zip(r.quarter, r.hydro_gwh)}; REL = {pd.Period(x, 'Q'): d for x, d in zip(r.quarter, r.release_date)}
    S = q[col] if col != 'all' else q[HYDRO].sum(axis=1)
    M = m[col] if col != 'all' else m[HYDRO].sum(axis=1)
    out = []
    for p in sorted(A):
        if p-4 not in A or p not in S.index or p-4 not in S.index or p.year < 2016: continue
        a = A[p]; y = A[p-4]; rel = REL[p]; known = lambda k: k in A and REL[k] < rel
        s = S[p]
        if cut == 'two':
            two = lambda k: sum(M.get(x, np.nan) for x in [pd.Period(k.start_time, 'M'), pd.Period(k.start_time, 'M')+1])
            s = two(p)/(two(p-4)/S[p-4])
        g = s/S[p-4]
        dr = [(A[k]/A[k-4])/(S[k]/S[k-4]) for k in (p-1, p-2, p-3) if known(k) and k-4 in A and k-4 in S.index]
        r_ = dict(quarter=str(p), release=rel.date(), actual=a, signal=s, signal_growth=g-1, actual_growth=a/y-1, gap_share=gap.get(p, 0),
                  seasonal=y*g*np.mean(dr) if len(dr) == 3 else np.nan, growth_alone=y*g)
        n = p-1; ok = known(n)
        r_['S_last'] = A[n] if ok else np.nan
        r_['S_yearago'] = y
        r_['S_growth'] = y*A[n]/A[n-4] if ok and n-4 in A else np.nan
        r_['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(known(p-i) for i in range(1, 5)) else np.nan
        r_['S_avg2y'] = np.mean([y, A[p-8]]) if p-8 in A else np.nan
        g3 = [A[k]/A[k-4] for k in (p-1, p-2, p-3) if known(k) and k-4 in A]
        r_['S_growth3'] = y*np.mean(g3) if len(g3) == 3 else np.nan
        same = [A[k] for k in A if k.quarter == p.quarter and k < p and known(k)]
        r_['S_normal'] = np.mean(same) if len(same) >= 2 else np.nan
        # added after independent review: seasonal-share forecasts, stronger than the seven fixed in advance
        share = [A[k]/np.mean([A[k-i] for i in range(4)]) for k in A if k.quarter == p.quarter and k < p and known(k) and all(k-i in A for i in range(4))]
        r_['S_season'] = np.mean([A[p-i] for i in range(1, 5)])*np.mean(share) if share and all(known(p-i) for i in range(1, 5)) else np.nan
        prev = [A[k] for k in A if k.quarter == n.quarter and k < n and known(k)]
        r_['S_anomaly'] = r_['S_normal']*A[n]/np.mean(prev) if ok and len(prev) >= 2 and not np.isnan(r_['S_normal']) else np.nan
        out.append(r_)
    return pd.DataFrame(out)


SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_normal', 'S_season', 'S_anomaly']


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2))
    hard = min((c for c in SIMPLE if res[c][1] >= 0.8*len(d)), key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2],
                min_wins=min(v[0] for c, v in res.items() if v[1] >= 0.8*len(d)), all=res)


def views(d):
    o = d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    return {'all': d, 'outside 2020-23': o, 'from 2017Q4': d[d.quarter >= '2017Q4'], 'outside 2020-23, before 2025': o[o.quarter < '2025'], 'last 8': d.tail(8)}


if __name__ == '__main__':
    rows = []
    for col, lab in [('all', 'all Austrian hydro (chosen)'), ('Hydro Run-of-River', 'run-of-river only (shown)')]:
        for cut in ('full', 'two'):
            d = build(col, cut)
            if col == 'all' and cut == 'full': d.to_csv(H/'quarters.csv', index=False)
            for f in ('seasonal', 'growth_alone'):
                if (col != 'all' or cut != 'full') and f != 'seasonal': continue
                for v, x in views(d).items():
                    s = score(x, f); rows.append(dict(signal=lab, cut=cut, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                    print(f"{lab:28} {cut:4} {f:12} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
