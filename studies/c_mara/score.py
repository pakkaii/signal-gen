"""Scores the form fixed in frozen_choices.json: MARA's monthly BTC produced from MARA Pool's on-chain rewards x last month's ratio.
Inputs: reported.csv, pool_monthly.csv (pool.py). Output: months.csv, scores.csv. Misses in percent of the figure."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg3', 'S_avg2y', 'S_growth3']
SEEN = ['2025-07']                      # the idea scout read July 2025 (and an unspecified run of ratios; see frozen_choices.json)


def build(col='rewards_btc'):
    r = pd.read_csv(H/'reported.csv', parse_dates=['released']).dropna(subset=['btc_produced'])
    p = pd.read_csv(H/'pool_monthly.csv').set_index('month')
    r['m'] = pd.PeriodIndex(r.month, freq='M'); R = r.set_index('m')
    out = []
    for m in R.index:
        rel = R.released[m]; K = R[R.released < rel].btc_produced.to_dict()
        S = lambda k: p[col].get(str(k), np.nan)
        known = [k for k in K if not np.isnan(S(k))]; last = max(known) if known else None
        row = dict(month=str(m), released=rel, actual=R.btc_produced[m], pool=S(m), ratio_from=str(last) if last is not None else '',
                   form=S(m)*K[last]/S(last) if last is not None else np.nan,
                   yearago_ratio=S(m)*K[m-12]/S(m-12) if m-12 in K and not np.isnan(S(m-12)) else np.nan, plain_pool=S(m))
        g = lambda k: K[k]/K[k-12] if k in K and k-12 in K else np.nan
        row['S_last'] = K.get(m-1, np.nan); row['S_yearago'] = K.get(m-12, np.nan)
        row['S_growth'] = K[m-1]**2/K[m-2] if m-1 in K and m-2 in K else np.nan
        row['S_avg3'] = np.mean([K[m-i] for i in range(1, 4)]) if all(m-i in K for i in range(1, 4)) else np.nan
        row['S_avg2y'] = (K[m-12]+K[m-24])/2 if m-12 in K and m-24 in K else np.nan
        gs = [g(m-i) for i in range(1, 4)]
        row['S_growth3'] = K[m-12]*np.mean(gs) if m-12 in K and not any(np.isnan(gs)) else np.nan
        row['lead_days'] = (rel.normalize()-(m.end_time.normalize()+pd.Timedelta(days=1))).days
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < pm(d, c)[k]).sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'months.csv', index=False, float_format='%.6g')
    print(d[['month', 'actual', 'pool', 'ratio_from', 'form', 'S_last', 'S_yearago', 'lead_days']].round(1).to_string(index=False))
    pre = d.iloc[:-8].dropna(subset=['form']+SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} months before the last 8: {hard} ({pm(pre, hard).mean():.2f}%)')
    out = lambda x: x[~x.month.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'plain_pool', 'yearago_ratio'):
        L8 = d.dropna(subset=[f]).tail(8)
        views = {'all': d, 'outside 2020-23': out(d), 'outside, without May 2024 (halving)': out(d)[out(d).month != '2024-05'],
                 'outside, before the last 8': out(d[~d.month.isin(L8.month)]), 'last 8': L8, 'last 8 without July 2025 (seen)': L8[~L8.month.isin(SEEN)]}
        for v, x in views.items():
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:14} {v:38} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%")
            if f == 'form' and v in ('outside 2020-23', 'last 8'): print('      every simple (wins, of, miss):', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
