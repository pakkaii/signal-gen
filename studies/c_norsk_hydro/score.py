"""Scores the forecast fixed in frozen_choices.json: Norsk Hydro's quarterly realised LME aluminium price from the World Bank monthly
aluminium price (lagged as Hydro states) and Hydro's disclosed strategic hedges.
Inputs: worldbank_aluminium_monthly.csv, reported.csv, hedges.csv. Output: quarters.csv, scores.csv. Misses in percent of the figure."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
P = lambda s: pd.Period(s, 'Q')
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']
SEEN = ['2025Q3', '2026Q1', '2026Q2', '2026Q3']        # seen by the idea scout before freezing (also 2017Q1-Q4)
AL = pd.read_csv(H/'worldbank_aluminium_monthly.csv', index_col=0)['usd_per_mt']; AL.index = pd.PeriodIndex(AL.index, freq='M')


def fdate(q):
    """Forecast date: the 4th of the quarter's third month, once the World Bank price for its second month is out."""
    return (q.start_time + pd.DateOffset(months=2)).normalize() + pd.Timedelta(days=3)


def lagged(q):
    m0 = pd.Period(q.start_time, 'M'); w = {m0-2: .5, m0-1: 1, m0: 1, m0+1: .5}
    return sum(AL[m]*v for m, v in w.items())/3 if all(m in AL.index for m in w) else np.nan


def build():
    r = pd.read_csv(H/'reported.csv', parse_dates=['published']); h = pd.read_csv(H/'hedges.csv')
    r['q'] = r.quarter.map(P); R = r.set_index('q')
    out = []
    for q in R.index:
        fd = fdate(q); known = R[R.published < fd]; K = known.realized_lme.to_dict()
        L = lagged(q); last = known.index.max() if len(known) else None
        hq = h[(h.for_quarter == str(q)) & h.report_quarter.map(lambda x: P(x) in R.index and R.published[P(x)] < fd)]
        kt, price = (float(hq.kt_per_quarter.iloc[0]), float(hq.price_usd.iloc[0])) if len(hq) else (0.0, np.nan)
        qlast = float(R.production_kt[last]) if last is not None else np.nan
        row = dict(quarter=str(q), published=R.published[q].date(), forecast_date=fd.date(), actual=R.realized_lme[q], lagged=L,
                   hedge_kt=kt, hedge_price=price, prod_last=qlast,
                   form=L-(kt/qlast)*(L-price) if kt > 0 else L,
                   plain_avg=np.mean([AL.get(pd.Period(q.start_time, 'M')+i, np.nan) for i in range(3)]))
        b = R.loc[q-1] if q-1 in R.index and R.published[q-1] < fd else None
        row['booking'] = b.booking_next_usd if b is not None else np.nan
        row['booking_mix'] = (b.booking_next_pct/100*b.booking_next_usd + (1-b.booking_next_pct/100)*row['form']) if b is not None and pd.notna(b.booking_next_pct) else np.nan
        g = lambda k: K[k]/K[k-4] if k in K and k-4 in K else np.nan
        row['S_last'] = K.get(last, np.nan) if last is not None else np.nan             # newest published figure
        row['S_yearago'] = K.get(q-4, np.nan)
        row['S_growth'] = K[q-1]**2/K[q-2] if q-1 in K and q-2 in K else np.nan
        row['S_avg4'] = np.mean([K[q-i] for i in range(1, 5)]) if all(q-i in K for i in range(1, 5)) else np.nan
        row['S_avg2y'] = (K[q-4]+K[q-8])/2 if q-4 in K and q-8 in K else np.nan
        gs = [g(q-i) for i in range(1, 4)]
        row['S_growth3'] = K[q-4]*np.mean(gs) if q-4 in K and not any(np.isnan(gs)) else np.nan
        sh = [K[k]/np.mean([K[k-i] for i in range(4)]) for k in K if k.quarter == q.quarter and all(k-i in K for i in range(4))]
        row['S_season'] = row['S_avg4']*np.mean(sh) if sh and not np.isnan(row['S_avg4']) else np.nan
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard, others=SIMPLE):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in others:
        k = d[c].notna(); res[c] = (int((e[k] < pm(d, c)[k]).sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'quarters.csv', index=False, float_format='%.6g')
    print(d[['quarter', 'forecast_date', 'published', 'actual', 'lagged', 'hedge_kt', 'form', 'booking', 'S_last']].round(0).to_string(index=False))
    pre = d.iloc[:-8].dropna(subset=['form'] + SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} quarters before the last 8: {hard} ({pm(pre, hard).mean():.2f}%)')
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'lagged', 'plain_avg'):
        L8 = d.dropna(subset=[f]).tail(8)
        for v, x in {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]), 'last 8': L8,
                     'last 8, not seen before freezing': L8[~L8.quarter.isin(SEEN)]}.items():
            s = score(x, f, hard, SIMPLE+['booking']); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:10} {v:32} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; v Hydro's booking {s['all']['booking']}")
            if v in ('outside 2020-23', 'last 8') and f == 'form': print('      every simple (wins, of, miss):', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
