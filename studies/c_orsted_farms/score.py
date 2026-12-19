"""Scores the form fixed in frozen_choices.json: Orsted's quarterly UK offshore generation = Elexon B1610 metered output of its British
farms x Orsted's ownership share on each day (no fit, no ratio). Inputs: farms_daily.csv, unit_halfhours.csv (farms.py), stakes.csv,
reported.csv. Output: quarters.csv, scores.csv. Misses in percent of the reported figure.
Side forms: x last quarter's reported/count ratio; the count at 100%; and (added after Orsted's reporting definition was read) the count
at Orsted's reporting basis (consolidation share), which differs from ownership for Hornsea 2 in 2022 and for several farms from 2025."""
import pathlib, numpy as np, pandas as pd
import sys, pathlib as _p; sys.path.insert(0, str(_p.Path(__file__).resolve().parent))
from units import FARMS
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']
SEEN = ['2024Q3', '2025Q3']


def counts():
    d = pd.read_csv(H/'farms_daily.csv', parse_dates=['date']).set_index('date')
    st = pd.read_csv(H/'stakes.csv', parse_dates=['from', 'to'])
    def share(col):
        s = pd.DataFrame(0.0, index=d.index, columns=d.columns)
        for r in st.itertuples():
            if r.farm in s.columns:
                m = (s.index >= r._3) & ((s.index <= r.to) if pd.notna(r.to) else True)
                s.loc[m, r.farm] = getattr(r, col)
        return s
    q = lambda x: x.sum(axis=1).groupby(d.index.to_period('Q')).sum()/1000
    return pd.DataFrame({'count': q(d*share('share')), 'count_100': q(d), 'count_reporting': q(d*share('reporting_share'))})


def complete():
    c = pd.read_csv(H/'unit_halfhours.csv'); c['q'] = pd.PeriodIndex(c.quarter, freq='Q')
    first = c.groupby('unit').q.min(); out = {}
    for q in sorted(c.q.unique()):
        hh = (q.end_time.normalize()-q.start_time).days*48+48
        op = [u for u, f in first.items() if f <= q]
        got = c[c.q == q].set_index('unit').halfhours
        out[q] = min((got.get(u, 0)/hh for u in op), default=0)
    return pd.Series(out)


def build():
    C = counts(); comp = complete(); r = pd.read_csv(H/'reported.csv', parse_dates=['published'])
    A = {pd.Period(q, 'Q'): v for q, v in zip(r.quarter, r.uk_gwh) if pd.notna(v)}; P = {pd.Period(q, 'Q'): d for q, d in zip(r.quarter, r.published)}
    out = []
    for q in sorted(A):
        K = {k: v for k, v in A.items() if P[k] < P[q]}; known = [k for k in K if k in C.index]; last = max(known) if known else None
        row = dict(quarter=str(q), published=P[q].date(), actual=A[q], min_unit_completeness=round(comp.get(q, 0), 3),
                   form=C['count'].get(q, np.nan), count_100=C['count_100'].get(q, np.nan), reporting_basis=C['count_reporting'].get(q, np.nan))
        row['ratio_form'] = row['form']*K[last]/C['count'][last] if last is not None and q in C.index else np.nan
        g = lambda k: K[k]/K[k-4] if k in K and k-4 in K else np.nan
        row['S_last'] = K.get(last, np.nan) if last is not None else K.get(q-1, np.nan)
        row['S_yearago'] = K.get(q-4, np.nan)
        row['S_growth'] = K[q-1]**2/K[q-2] if q-1 in K and q-2 in K else np.nan
        row['S_avg4'] = np.mean([K[q-i] for i in range(1, 5)]) if all(q-i in K for i in range(1, 5)) else np.nan
        row['S_avg2y'] = (K[q-4]+K[q-8])/2 if q-4 in K and q-8 in K else np.nan
        gs = [g(q-i) for i in range(1, 4)]
        row['S_growth3'] = K[q-4]*np.mean(gs) if q-4 in K and not any(np.isnan(gs)) else np.nan
        sh = [K[k]/np.mean([K[k-i] for i in range(4)]) for k in K if k.quarter == q.quarter and all(k-i in K for i in range(4))]
        row['S_season'] = row['S_avg4']*np.mean(sh) if sh and not np.isnan(row['S_avg4']) else np.nan
        out.append(row)
    d = pd.DataFrame(out)
    for f in ('form', 'ratio_form', 'count_100', 'reporting_basis'):
        d.loc[d.min_unit_completeness < 0.75, f] = np.nan          # frozen rule: quarters with a unit under 75% complete are not scored
    return d


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < pm(d, c)[k]).sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'quarters.csv', index=False, float_format='%.6g')
    print(d[['quarter', 'published', 'actual', 'min_unit_completeness', 'form', 'reporting_basis', 'ratio_form', 'S_last', 'S_yearago']].round(0).to_string(index=False))
    pre = d.iloc[:-8].dropna(subset=['form']+SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean()) if len(pre) else 'S_season'
    print(f'\nHardest simple forecast, fixed on {len(pre)} quarters before the last 8: {hard}')
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'ratio_form', 'count_100', 'reporting_basis'):
        L8 = d.tail(8)
        for v, x in {'all': d, 'outside 2020-23': out(d), 'last 8': L8, 'last 8 not seen': L8[~L8.quarter.isin(SEEN)]}.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:16} {v:18} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%  (scored quarters {s['n']})")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
