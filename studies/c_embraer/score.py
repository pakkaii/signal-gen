"""Scores the form fixed in frozen_choices.json: Embraer's quarterly Commercial Aviation revenue from its own commercial deliveries,
weighted (E170/E175 = 1; E190, E195, E190-E2, E195-E2 = 1.4), at last year's revenue per weighted delivery for the same quarter.
Written before any figure was seen. Input: reported.csv (quarter, comm_revenue, results_date, e170..e195_e2, commercial_total).
Outputs: periods.csv, scores.csv. A quarter with no lead counts as a loss."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2025Q3', '2026Q3']
W = {'e170': 1, 'e175': 1, 'e190': 1.4, 'e195': 1.4, 'e190_e2': 1.4, 'e195_e2': 1.4}


def build():
    R = pd.read_csv(H/'reported.csv', parse_dates=['results_date']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); R = R.set_index('q')
    split = R[list(W)].notna().all(axis=1)
    R['wd'] = np.where(split, sum(R[c].fillna(0)*w for c, w in W.items()), np.nan)
    R['n'] = R.commercial_total
    out = []
    for q in R.index:
        if q < pd.Period('2012Q1', 'Q'): continue
        fdate = q.end_time.normalize() + pd.Timedelta(days=3)
        K = R[R.results_date < fdate]
        g = lambda k, c: K.loc[k, c] if k in K.index and pd.notna(K.loc[k, c]) else np.nan
        rv = lambda k: g(k, 'comm_revenue')
        q4 = q - 4
        use_w = pd.notna(R.loc[q, 'wd']) and q4 in R.index and pd.notna(R.loc[q4, 'wd'])
        sig, sig4, how = (R.loc[q, 'wd'], R.loc[q4, 'wd'], 'weighted') if use_w else (R.loc[q, 'n'], R.loc[q4, 'n'] if q4 in R.index else np.nan, 'plain count (no model split)')
        n_q, n_4 = R.loc[q, 'n'], (R.loc[q4, 'n'] if q4 in R.index else np.nan)
        row = dict(quarter=str(q), results_date=R.loc[q, 'results_date'].date() if pd.notna(R.loc[q, 'results_date']) else None,
                   forecast_date=fdate.date(), lead_days=(R.loc[q, 'results_date'] - fdate).days if pd.notna(R.loc[q, 'results_date']) else np.nan,
                   actual=R.loc[q, 'comm_revenue'], signal=sig, signal_q4=sig4, signal_basis=how, deliveries=n_q)
        row['form'] = rv(q4) * sig / sig4 if pd.notna(sig4) and sig4 > 0 else np.nan
        row['form_count'] = rv(q4) * n_q / n_4 if pd.notna(n_4) and n_4 > 0 else np.nan
        s1 = (R.loc[q-1, 'wd'] if use_w and q-1 in R.index else (R.loc[q-1, 'n'] if q-1 in R.index else np.nan))
        row['form_lastq'] = rv(q-1) * sig / s1 if pd.notna(s1) and s1 > 0 else np.nan
        row['S_last'] = K.comm_revenue.dropna().iloc[-1] if K.comm_revenue.notna().any() else np.nan
        row['S_yearago'] = rv(q4)
        row['S_growth'] = rv(q4) * rv(q-1) / rv(q-5)
        row['S_avg2y'] = (rv(q4) + rv(q-8)) / 2
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f, 'actual']); e = pm(d, f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int(((e < pm(d, c)) & (d.lead_days > 0))[k].sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], no_lead=int((d.lead_days[k] <= 0).sum()), all=res)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    t = d[['quarter', 'lead_days', 'actual', 'deliveries', 'signal_basis']].copy()
    for c in ['form', 'form_count', 'S_last', 'S_yearago']:
        t[c + '%'] = ((d[c]-d.actual)/d.actual*100).round(1)
    print(t.to_string(index=False))
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    sc = d.dropna(subset=['form', 'actual'])
    pre = d[~d.quarter.isin(sc.quarter.tail(8))].dropna(subset=['form', 'actual'] + SIMPLE)
    fix = out(pre) if len(out(pre)) >= 8 else pre
    hard = min(SIMPLE, key=lambda c: pm(fix, c).mean())
    print(f'\nHardest simple forecast: {hard}, fixed on {len(fix)} quarters ({"outside 2020-23" if fix is not pre else "all years"}): ' + ', '.join(f'{c} {pm(fix, c).mean():.2f}%' for c in SIMPLE))
    rows = []
    for f in ('form', 'form_count', 'form_lastq'):
        L8 = d.dropna(subset=[f, 'actual']).tail(8)
        views = {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]), 'last 8': L8,
                 'last 8 not seen': L8[~L8.quarter.isin(SEEN)], 'outside, not seen': out(d[~d.quarter.isin(SEEN)])}
        for v, x in views.items():
            if x.dropna(subset=[f, 'actual']).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:11} {v:28} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
