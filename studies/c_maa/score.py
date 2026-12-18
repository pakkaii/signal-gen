"""Scores the forecast fixed in frozen_choices.json: MAA's quarterly blended lease rate growth from Zillow asking rents in 12 Sunbelt metros.
Inputs: data/zori_metro.csv (Zillow Research), reported.csv (parse.py). Output: quarters.csv, scores.csv."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; LAG = 16
METROS = ['Atlanta, GA', 'Dallas, TX', 'Charlotte, NC', 'Tampa, FL', 'Austin, TX', 'Orlando, FL', 'Raleigh, NC', 'Nashville, TN', 'Houston, TX', 'Phoenix, AZ', 'Jacksonville, FL', 'Charleston, SC']


def yoy():
    d = pd.read_csv(H/'data/zori_metro.csv').set_index('RegionName').loc[METROS].iloc[:, 4:].T
    d.index = pd.PeriodIndex(pd.to_datetime(d.index), freq='M')
    return (d/d.shift(12)-1).mul(100).mean(axis=1)          # equal-weighted year-on-year change, percent


SIMPLE = ['S_last', 'S_yearago', 'S_avg4', 'S_season']


def build(col='blended'):
    Y = yoy(); r = pd.read_csv(H/'reported.csv', parse_dates=['release_date']).dropna(subset=[col])
    A = {pd.Period(q, 'Q'): v for q, v in zip(r.quarter, r[col])}; REL = {pd.Period(q, 'Q'): d for q, d in zip(r.quarter, r.release_date)}
    def sig(p, asof):
        ms = [pd.Period(p.start_time, 'M')+i for i in range(3)]
        pub = [m for m in ms if m in Y.index and pd.notna(Y[m]) and m.end_time.normalize()+pd.Timedelta(days=LAG) < asof]
        return (np.mean([Y[m] for m in pub]) if pub else np.nan), len(pub)
    full = lambda p: np.nanmean([Y.get(pd.Period(p.start_time, 'M')+i, np.nan) for i in range(3)])
    out = []
    for p in sorted(A):
        rel = REL[p]; known = [k for k in A if REL[k] < rel]
        s, npub = sig(p, rel-pd.Timedelta(days=1))
        past = [(full(k), A[k]) for k in known if not np.isnan(full(k))]
        fit = np.polyfit(*zip(*past), 1) if len(past) >= 8 else None
        n = max(known) if known else None
        ch = [(full(k)-full(k-1), A[k]-A[k-1]) for k in known if k-1 in A and not np.isnan(full(k)) and not np.isnan(full(k-1))]
        fc = np.polyfit(*zip(*ch), 1) if len(ch) >= 8 else None
        row = dict(quarter=str(p), release=rel.date(), months_public=npub, actual=A[p], signal=s,
                   fitted=fit[1]+fit[0]*s if fit is not None and not np.isnan(s) else np.nan, slope=fit[0] if fit is not None else np.nan,
                   change_form=A[n]+fc[0]*(s-full(n)) if fc is not None and n == p-1 and not np.isnan(s) else np.nan)
        row['S_last'] = A[p-1] if p-1 in known else np.nan
        row['S_yearago'] = A[p-4] if p-4 in known else np.nan
        row['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(p-i in known for i in range(1, 5)) else np.nan
        steps = [A[k]-A[k-1] for k in known if k.quarter == p.quarter and k-1 in A]
        row['S_season'] = A[p-1]+np.mean(steps) if p-1 in known and steps else np.nan
        out.append(row)
    return pd.DataFrame(out)


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]-d.actual).abs()
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2) if k.any() else np.nan)
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]; hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2], min_wins=min(res[c][0] for c in ok), all=res)


if __name__ == '__main__':
    rows = []
    for col in ('blended',):
        d = build(col)
        if col == 'blended': d.to_csv(H/'quarters.csv', index=False)
        for f in ('fitted', 'change_form'):
            if col != 'blended' and f != 'fitted': continue
            for v, x in {'all': d, 'outside 2020-23': d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])], 'last 8': d.dropna(subset=[f]).tail(8)}.items():
                if x.dropna(subset=[f]).empty: continue
                s = score(x, f); rows.append(dict(figure=col, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{col:10} {f:12} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} points ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
