"""Scores the form fixed in frozen_choices.json: Millat Tractors' quarterly net sales from PAMA's monthly count of its tractor sales.
Inputs: reported.csv (quarter like 2015Q3, net_sales_pkr_m, published), units_monthly.csv (month, units),
pama_posting.csv (month, last_modified: when PAMA posted a quarter-end month's PDF, where measured).
Output: periods.csv, scores.csv. Misses in percent of reported net sales."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3']


def build():
    R = pd.read_csv(H/'reported.csv', parse_dates=['published']); U = pd.read_csv(H/'units_monthly.csv')
    U['m'] = pd.PeriodIndex(U.month, freq='M'); u = U.set_index('m').units
    post = {}
    if (H/'pama_posting.csv').exists():
        P = pd.read_csv(H/'pama_posting.csv').dropna(subset=['last_modified'])
        post = {pd.Period(r.month, 'M'): pd.Timestamp(pd.to_datetime(r.last_modified).date()) for r in P.itertuples()}
    R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); A = dict(zip(R.q, R.net_sales_pkr_m)); PUB = dict(zip(R.q, R.published))

    def units(q, months=3):
        ms = [q.asfreq('M', 's') + i for i in range(months)]
        return u.reindex(ms).sum() if all(m in u.index for m in ms) else np.nan

    out = []
    for q in sorted(A):
        m3 = q.asfreq('M', 'e'); m2 = m3 - 1
        if m3 in post: fdate, how = post[m3] + pd.Timedelta(days=1), 'measured'
        else: fdate, how = (m3 + 1).to_timestamp() + pd.Timedelta(days=10), 'assumed 10th'
        f2date = (m2 + 1).to_timestamp() + pd.Timedelta(days=10)
        K = {k: v for k, v in A.items() if PUB[k] < fdate}; K2 = {k: v for k, v in A.items() if PUB[k] < f2date}
        Uq = units(q); row = dict(quarter=str(q), published=PUB[q].date(), forecast_date=fdate.date(), date_basis=how,
                                  lead_days=(PUB[q]-fdate).days, actual=A[q], units=Uq)
        q1, q4, q5 = q-1, q-4, q-5
        drift = (K[q1]/K[q5])/(units(q1)/units(q5)) if q1 in K and q5 in K else np.nan
        base = K[q4]*Uq/units(q4) if q4 in K else np.nan
        row['form'] = base*drift; row['form_d1'] = base
        # side form (b): first two months, month 3 scaled from a year earlier; published at the 10th of month 3 (assumed)
        u2 = units(q, 2)*units(q4)/units(q4, 2) if units(q4, 2) else np.nan
        drift2 = (K2[q1]/K2[q5])/(units(q1)/units(q5)) if q1 in K2 and q5 in K2 else np.nan
        row['form_2m'] = K2[q4]*u2/units(q4)*drift2 if q4 in K2 else np.nan
        row['S_last'] = K[max(K)] if K else np.nan
        row['S_yearago'] = K.get(q4, np.nan)
        row['S_growth'] = K[q4]*K[q1]/K[q5] if q4 in K and q1 in K and q5 in K else np.nan
        row['S_avg2y'] = (K[q4]+K[q-8])/2 if q4 in K and q-8 in K else np.nan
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
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    print(d[['quarter', 'published', 'forecast_date', 'date_basis', 'lead_days', 'actual', 'units', 'form', 'form_d1', 'S_yearago', 'S_growth']].round(0).to_string(index=False))
    scored = d.dropna(subset=['form'])
    pre = d[~d.quarter.isin(scored.quarter.tail(8))].dropna(subset=['form']+SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} quarters before the last 8: {hard} ({pm(pre, hard).mean():.2f}%)')
    print('  all simple on those quarters:', {c: round(pm(pre, c).mean(), 2) for c in SIMPLE})
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'form_d1', 'form_2m'):
        L8 = d.dropna(subset=[f]).tail(8)
        views = {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]),
                 'last 8': L8, 'last 8 not seen': L8[~L8.quarter.isin(SEEN)], 'outside, not seen': out(d[~d.quarter.isin(SEEN)])}
        for v, x in views.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:8} {v:28} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
