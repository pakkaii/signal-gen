"""Scores the forecast fixed in frozen_choices.json: Genting Singapore's quarterly revenue from Singapore's visitor arrivals by air.
Inputs: data/arrivals_air.json, data/arrivals_land.json (data.gov.sg), reported.csv (from Genting's own updates, read through the owner's Quartr
connection with the owner's approval of 18 Dec 2026). Output: quarters.csv, scores.csv."""
import json, re, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; LAG = 31


def series(kind, row=0, name=None):
    R = json.loads((H/f'data/arrivals_{kind}.json').read_text())['result']['records']
    r = next(x for x in R if x['DataSeries'].strip() == name) if name else R[row]
    s = {pd.Period(pd.to_datetime(k, format='%Y%b'), 'M'): float(v) for k, v in r.items() if re.match(r'\d{4}[A-Z][a-z]{2}$', k) and v not in ('na', '', None)}
    return pd.Series(s).sort_index()


def signals():
    air = series('air'); land = series('land')
    return {'air (chosen)': air, 'air + land (shown)': air.add(land, fill_value=0), 'China by air (shown)': series('air', name='China')}


SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']


def build(M):
    r = pd.read_csv(H/'reported.csv', parse_dates=['release_date'])
    A = {pd.Period(q, 'Q'): v for q, v in zip(r.quarter, r.revenue_sgd_k)}; REL = {pd.Period(q, 'Q'): d for q, d in zip(r.quarter, r.release_date)}
    def sig(p, asof):          # the quarter's arrivals as known on 'asof'; months not yet public = same month a year earlier x growth of the public months
        ms = [pd.Period(p.start_time, 'M')+i for i in range(3)]
        pub = [m for m in ms if m in M.index and (m.end_time.normalize()+pd.Timedelta(days=LAG)) < asof]
        if not pub or any(m-12 not in M.index for m in ms): return np.nan, 0
        g = sum(M[m] for m in pub)/sum(M[m-12] for m in pub)
        return sum(M[m] if m in pub else M[m-12]*g for m in ms), len(pub)
    full = lambda p: sum(M.get(pd.Period(p.start_time, 'M')+i, np.nan) for i in range(3))
    out = []
    for p in sorted(A):
        if pd.isna(REL.get(p)) or p-4 not in A: continue
        rel = REL[p]; known = lambda k: k in A and pd.notna(REL.get(k)) and REL[k] < rel or (k in A and pd.isna(REL.get(k)) and k < p)
        s, npub = sig(p, rel-pd.Timedelta(days=1)); g = s/full(p-4)
        dr = []
        for k in (p-1, p-2, p-3):
            if known(k) and k-4 in A and not np.isnan(full(k)) and not np.isnan(full(k-4)): dr.append((A[k]/A[k-4])/(full(k)/full(k-4)))
        y = A[p-4]; row = dict(quarter=str(p), release=rel.date(), months_public=npub, actual=A[p], signal=s, signal_growth=g-1, actual_growth=A[p]/y-1,
                               seasonal=y*g*np.mean(dr) if len(dr) == 3 else np.nan, growth_alone=y*g)
        n = p-1; ok = known(n)
        row['S_last'] = A[n] if ok else np.nan
        row['S_yearago'] = y
        row['S_growth'] = y*A[n]/A[n-4] if ok and n-4 in A else np.nan
        row['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(known(p-i) for i in range(1, 5)) else np.nan
        row['S_avg2y'] = np.mean([y, A[p-8]]) if p-8 in A else np.nan
        g3 = [A[k]/A[k-4] for k in (p-1, p-2, p-3) if known(k) and k-4 in A]
        row['S_growth3'] = y*np.mean(g3) if len(g3) == 3 else np.nan
        share = [A[k]/np.mean([A[k-i] for i in range(4)]) for k in A if k.quarter == p.quarter and k < p and known(k) and all(k-i in A for i in range(4))]
        row['S_season'] = np.mean([A[p-i] for i in range(1, 5)])*np.mean(share) if share and all(known(p-i) for i in range(1, 5)) else np.nan
        out.append(row)
    return pd.DataFrame(out)


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2) if k.any() else np.nan)
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]; hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2], min_wins=min(res[c][0] for c in ok), all=res)


if __name__ == '__main__':
    rows = []
    for lab, M in signals().items():
        d = build(M)
        if lab.startswith('air (chosen)'): d.to_csv(H/'quarters.csv', index=False)
        for f in ('seasonal', 'growth_alone'):
            if 'chosen' not in lab and f != 'seasonal': continue
            for v, x in {'all': d, 'outside 2020-23': d[d.quarter >= '2024'], 'last 8': d.dropna(subset=[f]).tail(8)}.items():
                s = score(x, f); rows.append(dict(signal=lab, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{lab:22} {f:12} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
