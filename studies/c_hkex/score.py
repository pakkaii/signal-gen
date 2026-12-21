"""Scores the form fixed in frozen_choices.json: HKEX quarterly core business revenue from its own cash turnover and 3-month HIBOR.
Written before any HKEX figure was seen. Inputs: reported.csv (quarter, core, A, M, published; HK$m; built by build_reported.py),
turnover_daily.csv (date, turnover_hkd), hibor_daily.csv (date, ir_3m). Outputs: periods.csv, scores.csv. A quarter with no lead counts as a loss.
  Core_q = A_{q-1} x T_q/T_{q-1} + M_{q-1} x H_q/H_{q-1} + O_{q-4},  O = core - A - M."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2025Q3', '2026Q1', '2026Q2', '2026Q3']
LME = ['2013Q1', '2013Q2', '2013Q3', '2013Q4']


def build():
    R = pd.read_csv(H/'reported.csv', parse_dates=['published']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q')
    R['O'] = R.core - R.A - R.M
    T = pd.read_csv(H/'turnover_daily.csv', parse_dates=['date']); HB = pd.read_csv(H/'hibor_daily.csv', parse_dates=['date'])
    T['q'] = T.date.dt.to_period('Q'); HB['q'] = HB.date.dt.to_period('Q')
    Tq = T.groupby('q').turnover_hkd.sum(); Hq = HB.dropna(subset=['ir_3m']).groupby('q').ir_3m.mean()
    Tn = T.groupby('q').date.agg(['count', 'max'])
    by = R.set_index('q')
    out = []
    for q in R.q:
        fdate = q.end_time.normalize() + pd.Timedelta(days=3)
        K = by[by.published < fdate]
        g = lambda k, c: K.loc[k, c] if k in K.index and pd.notna(K.loc[k, c]) else np.nan
        row = dict(quarter=str(q), published=by.loc[q, 'published'].date(), forecast_date=fdate.date(),
                   lead_days=(by.loc[q, 'published'] - fdate).days, actual=by.loc[q, 'core'],
                   T=Tq.get(q, np.nan), T_prev=Tq.get(q-1, np.nan), T_days=Tn['count'].get(q, 0), H3=Hq.get(q, np.nan), H3_prev=Hq.get(q-1, np.nan))
        tr, hr = row['T']/row['T_prev'], row['H3']/row['H3_prev']
        row['form'] = g(q-1, 'A')*tr + g(q-1, 'M')*hr + g(q-4, 'O')
        row['form_turnover_only'] = g(q-1, 'core')*(1 + g(q-1, 'A')/g(q-1, 'core')*(tr - 1))
        row['form_noH'] = g(q-1, 'A')*tr + g(q-1, 'M') + g(q-4, 'O')
        row['form_Olast'] = g(q-1, 'A')*tr + g(q-1, 'M')*hr + g(q-1, 'O')
        row['S_last'] = K.core.loc[K.index.max()] if len(K) else np.nan
        row['S_yearago'] = g(q-4, 'core')
        row['S_growth'] = g(q-4, 'core')*g(q-1, 'core')/g(q-5, 'core')
        row['S_avg2y'] = (g(q-4, 'core') + g(q-8, 'core'))/2
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in SIMPLE:
        k = d[c].notna()
        res[c] = (int(((e < pm(d, c)) & (d.lead_days > 0))[k].sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2],
                no_lead=int((d.lead_days[k] <= 0).sum()), all=res)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    show = d[['quarter', 'published', 'lead_days', 'actual', 'form', 'form_turnover_only', 'S_last', 'S_yearago', 'T_days']].copy()
    for c in ['form', 'form_turnover_only', 'S_last', 'S_yearago']:
        show[c] = ((d[c]-d.actual)/d.actual*100).round(1)
    print('percent misses (+ = too high)\n' + show.to_string(index=False))
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    scored = d.dropna(subset=['form'])
    pre = d[~d.quarter.isin(scored.quarter.tail(8))].dropna(subset=['form']+SIMPLE)
    fixon = out(pre) if len(out(pre)) >= 8 else pre
    hard = min(SIMPLE, key=lambda c: pm(fixon, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(fixon)} quarters before the last 8 ({"outside 2020-23" if fixon is not pre else "all"}): {hard}')
    print('  all simple on those quarters:', {c: round(pm(fixon, c).mean(), 2) for c in SIMPLE})
    rows = []
    for f in ('form', 'form_turnover_only', 'form_noH', 'form_Olast'):
        L8 = d.dropna(subset=[f]).tail(8)
        views = {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]),
                 'before the last 8 (all years)': d[~d.quarter.isin(L8.quarter)], 'last 8': L8, 'last 8 not seen': L8[~L8.quarter.isin(SEEN)],
                 'outside, without LME 2013': out(d[~d.quarter.isin(LME)])}
        for v, x in views.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:18} {v:30} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
