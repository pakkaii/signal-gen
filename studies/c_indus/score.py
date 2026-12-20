"""Scores the form fixed in frozen_choices.json: Indus Motor's quarterly net sales from PAMA's monthly count of its Toyota sales,
weighted (car line x 1 + Fortuner/IMV line x 2.2). Written before any company figure was seen.
Inputs: reported.csv (quarter like 2015Q3, net_sales_pkr_m, published), units_monthly.csv (month, car, imv, wu),
pama_posting.csv if present (month, last_modified: when PAMA posted a quarter-end month's PDF, where measured).
Outputs: periods.csv, scores.csv. Misses in percent of reported net sales. A quarter with no lead counts as a loss."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3']
W = float(dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('w', 2.2))      # side check only: w=1.6 / w=3.0


def build(w=W):
    R = pd.read_csv(H/'reported.csv', parse_dates=['published']); U = pd.read_csv(H/'units_monthly.csv')
    U['m'] = pd.PeriodIndex(U.month, freq='M'); U = U.set_index('m')
    wu, raw = U.car + w*U.imv, U.car + U.imv
    post = {}
    if (H/'pama_posting.csv').exists():
        P = pd.read_csv(H/'pama_posting.csv').dropna(subset=['last_modified'])
        post = {pd.Period(r.month, 'M'): pd.Timestamp(pd.to_datetime(r.last_modified).date()) for r in P.itertuples()}
    R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); A = dict(zip(R.q, R.net_sales_pkr_m)); PUB = dict(zip(R.q, R.published))

    def units(q, months=3, s=wu):
        ms = [q.asfreq('M', 's') + i for i in range(months)]
        return s.reindex(ms).sum() if all(m in s.index for m in ms) else np.nan

    out = []
    for q in sorted(A):
        m3 = q.asfreq('M', 'e'); m2 = m3 - 1
        if m3 in post: fdate, how = post[m3] + pd.Timedelta(days=1), 'measured'
        else: fdate, how = (m3 + 1).to_timestamp() + pd.Timedelta(days=10), 'assumed 10th'
        f2date = (m2 + 1).to_timestamp() + pd.Timedelta(days=10)
        K = {k: v for k, v in A.items() if PUB[k] < fdate}; K2 = {k: v for k, v in A.items() if PUB[k] < f2date}
        q1, q4, q5 = q-1, q-4, q-5
        row = dict(quarter=str(q), published=PUB[q].date(), forecast_date=fdate.date(), date_basis=how,
                   lead_days=(PUB[q]-fdate).days, actual=A[q], car=units(q, s=U.car), imv=units(q, s=U.imv), wu=units(q))

        def form(s, Kx=K, u_q=None):
            u_q = units(q, s=s) if u_q is None else u_q
            if q4 not in Kx: return np.nan, np.nan
            base = Kx[q4]*u_q/units(q4, s=s)
            drift = (Kx[q1]/Kx[q5])/(units(q1, s=s)/units(q5, s=s)) if q1 in Kx and q5 in Kx else np.nan
            return base*drift, base
        row['form'], row['form_d1'] = form(wu)
        row['form_w1'] = form(raw)[0]
        u2 = units(q, 2)*units(q4)/units(q4, 2) if units(q4, 2) else np.nan       # first two months, month 3 scaled from a year earlier
        row['form_2m'] = form(wu, K2, u2)[0]
        row['drift'] = row['form']/row['form_d1'] if row['form_d1'] else np.nan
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
        k = d[c].notna(); res[c] = (int(((e < pm(d, c)) & (d.lead_days > 0))[k].sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2],
                no_lead=int((d.lead_days[k] <= 0).sum()), all=res)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build()
    if W == 2.2:
        d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    print(f'weight {W}')
    print(d[['quarter', 'published', 'forecast_date', 'lead_days', 'actual', 'car', 'imv', 'form', 'form_d1', 'S_yearago', 'S_avg2y']].round(0).to_string(index=False))
    scored = d.dropna(subset=['form'])
    pre = d[~d.quarter.isin(scored.quarter.tail(8))].dropna(subset=['form']+SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} quarters before the last 8: {hard} ({pm(pre, hard).mean():.2f}%)')
    print('  all simple on those quarters:', {c: round(pm(pre, c).mean(), 2) for c in SIMPLE})
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'form_d1', 'form_w1', 'form_2m'):
        L8 = d.dropna(subset=[f]).tail(8)
        views = {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]),
                 'last 8': L8, 'last 8 not seen': L8[~L8.quarter.isin(SEEN)], 'outside, not seen': out(d[~d.quarter.isin(SEEN)])}
        for v, x in views.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:8} {v:28} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    if W == 2.2:
        pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
