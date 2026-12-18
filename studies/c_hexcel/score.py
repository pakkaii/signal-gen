"""Scores the forecast fixed in frozen_choices.json: Hexcel's quarterly Commercial Aerospace sales from Airbus and Boeing deliveries.
Inputs: ../c_airbus/data/releases_*.csv (Airbus deliveries by family, running totals), ../c_boeing/deliveries.csv (787 by quarter),
reported.csv (parse.py). Output: quarters.csv, scores.csv and printed scores."""
import glob, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
W = {'a350': 5.0, 'b787': 1.3, 'a320': 0.3}


def deliveries():
    a = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(H.parent/'c_airbus/data/releases_*.csv')))])
    a = a.set_index('period')
    rows = {}
    for y in range(2015, 2027):
        prev = None
        for i, k in enumerate(['Q1', 'H1', '9M', 'FY']):
            key = f'{y}-{k}'
            if key not in a.index: prev = None; continue
            q = pd.Period(f'{y}Q{i+1}', 'Q'); cur = a.loc[key]
            rows[q] = {f: (cur[f'{f}_cur'] - (prev[f'{f}_cur'] if prev is not None else 0)) if (prev is not None or i == 0) else np.nan for f in ('a350', 'a320')}
            prev = cur
    d = pd.DataFrame(rows).T
    d['airbus_public'] = [q.end_time.normalize()+pd.Timedelta(days=10) for q in d.index]
    b = pd.read_csv(H.parent/'c_boeing/deliveries.csv'); b = b[b.model.astype(str) == '787']
    b['q'] = pd.PeriodIndex(pd.to_datetime(b.period_end), freq='Q')
    b = b.set_index('q'); d['b787'] = b.deliveries.reindex(d.index); d['boeing_public'] = pd.to_datetime(b.first_public_date).reindex(d.index)
    d['weighted'] = sum(d[k]*w for k, w in W.items())
    d['unweighted'] = d.a350+d.a320+d.b787
    return d


SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']


def build(col):
    dv = deliveries(); r = pd.read_csv(H/'reported.csv', parse_dates=['release_date'])
    A = {pd.Period(x, 'Q'): v for x, v in zip(r.quarter, r.commercial_usd_m)}; REL = {pd.Period(x, 'Q'): d for x, d in zip(r.quarter, r.release_date)}
    S = dv[col]; out = []
    for p in sorted(A):
        if p-4 not in A or p not in S.index or p-4 not in S.index or not (S[p] > 0 and S[p-4] > 0): continue
        rel = REL[p]; known = lambda k: k in A and REL[k] < rel
        pub = max(dv.airbus_public[p], dv.boeing_public[p] if pd.notna(dv.boeing_public[p]) else dv.airbus_public[p])
        a, y = A[p], A[p-4]; g = S[p]/S[p-4]
        dr = [(A[k]/A[k-4])/(S[k]/S[k-4]) for k in (p-1, p-2, p-3) if known(k) and k-4 in A and k in S.index and k-4 in S.index and S[k-4] > 0 and S[k] > 0]
        r_ = dict(quarter=str(p), release=rel.date(), signal_public=pub.date(), lead_days=(rel-pub).days, actual=a, signal=S[p], signal_growth=g-1, actual_growth=a/y-1,
                  seasonal=y*g*np.mean(dr) if len(dr) == 3 and pub < rel else np.nan, growth_alone=y*g if pub < rel else np.nan)
        n = p-1; ok = known(n)
        r_['S_last'] = A[n] if ok else np.nan
        r_['S_yearago'] = y
        r_['S_growth'] = y*A[n]/A[n-4] if ok and n-4 in A else np.nan
        r_['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(known(p-i) for i in range(1, 5)) else np.nan
        r_['S_avg2y'] = np.mean([y, A[p-8]]) if p-8 in A else np.nan
        g3 = [A[k]/A[k-4] for k in (p-1, p-2, p-3) if known(k) and k-4 in A]
        r_['S_growth3'] = y*np.mean(g3) if len(g3) == 3 else np.nan
        share = [A[k]/np.mean([A[k-i] for i in range(4)]) for k in A if k.quarter == p.quarter and k < p and known(k) and all(k-i in A for i in range(4))]
        r_['S_season'] = np.mean([A[p-i] for i in range(1, 5)])*np.mean(share) if share and all(known(p-i) for i in range(1, 5)) else np.nan
        out.append(r_)
    return pd.DataFrame(out)


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2))
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]
    hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2],
                min_wins=min(res[c][0] for c in ok), all=res)


def views(d):
    o = d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    return {'all': d, 'outside 2020-23': o, 'last 8': d.dropna(subset=['seasonal']).tail(8)}


if __name__ == '__main__':
    rows = []
    for col, lab in [('weighted', 'weighted deliveries (chosen)'), ('a350', 'A350 alone (shown)'), ('unweighted', 'unweighted (shown)')]:
        d = build(col)
        if col == 'weighted': d.to_csv(H/'quarters.csv', index=False)
        for f in ('seasonal', 'growth_alone'):
            if col != 'weighted' and f != 'seasonal': continue
            for v, x in views(d).items():
                s = score(x, f); rows.append(dict(signal=lab, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{lab:30} {f:12} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
