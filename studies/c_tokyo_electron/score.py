"""Scores the form fixed in frozen_choices.json: Tokyo Electron's quarterly net sales (million yen) from Japan's exports of HS 8486
(chip-making equipment and parts, all destinations, value), summed over the first two months of the quarter:

    Sales_q = X_q(m1+m2) x Sales_{q-4} / X_{q-4}(m1+m2)          (no fit)

Forecast date: the last day of the quarter's third month (the second month's detailed export file is assumed posted by then).
Only TEL figures whose results date is before the forecast date are used. Lead = results date - forecast date.
Views: main = both the quarter and its q-4 on the delivery basis (2022Q2 onward); acceptance era = both on the acceptance basis
(2015Q1-2021Q1), shown only; mixed pairs (2021Q2-2022Q1) are not scored.
Side forms, shown and never chosen: (a) all three months of exports (no lead; information only, scored on accuracy alone);
(b) last quarter's ratio Sales_{q-1}/X_{q-1}(m1+m2).
Simple forecasts: S_last, S_yearago, S_growth, S_avg2y. Hardest simple: fixed on the main-view quarters before the last 8 where every
simple forecast exists; then used in every view. Guidance: implied fiscal-Q2 (calendar Jul-Sep) and fiscal-Q4 (calendar Jan-Mar) figures
from the latest half-year / full-year forecast out before the forecast date; reported for information.
Inputs: reported.csv, data/hs8486_monthly.csv (thousand yen). Outputs: periods.csv, scores.csv. A quarter with no lead counts as a loss."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2026Q2', '2026Q3']
COVID = ('2020', '2021', '2022', '2023')


def load():
    R = pd.read_csv(H/'reported.csv', parse_dates=['results_date'])
    R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); R = R.set_index('q')
    X = pd.read_csv(H/'data'/'hs8486_monthly.csv')
    X['m'] = pd.PeriodIndex(X.month, freq='M'); X = X.set_index('m').hs8486_total
    return R, X


def xsum(X, q, n):
    ms = [q.asfreq('M', 'start') + i for i in range(n)]
    return float(sum(X[m] for m in ms)) if all(m in X.index for m in ms) else np.nan


def guidance(R, q, K):
    """Implied fiscal-Q2 / fiscal-Q4 figure from the newest forecast out before the forecast date (K = releases out by then)."""
    if q.quarter == 3:                                   # Jul-Sep = fiscal Q2: H1 forecast minus fiscal Q1 (Apr-Jun)
        rel = [k for k in (q - 2, q - 1) if k in K.index and pd.notna(K.loc[k, 'h1_forecast_m'])]
        if not rel or (q - 1) not in K.index: return np.nan, ''
        k = rel[-1]; return K.loc[k, 'h1_forecast_m'] - K.loc[q - 1, 'net_sales_m'], f'H1 forecast {K.loc[k, "h1_forecast_m"]:.0f} ({K.loc[k, "results_date"].date()})'
    if q.quarter == 1:                                   # Jan-Mar = fiscal Q4: FY forecast minus the first nine months
        rel = [k for k in (q - 4, q - 3, q - 2, q - 1) if k in K.index and pd.notna(K.loc[k, 'fy_forecast_m'])]
        if not rel or not all(k in K.index for k in (q - 3, q - 2, q - 1)): return np.nan, ''
        k = rel[-1]; nine = sum(K.loc[j, 'net_sales_m'] for j in (q - 3, q - 2, q - 1))
        return K.loc[k, 'fy_forecast_m'] - nine, f'FY forecast {K.loc[k, "fy_forecast_m"]:.0f} ({K.loc[k, "results_date"].date()})'
    return np.nan, ''


def build():
    R, X = load(); out = []
    for q in R.index:
        if q < pd.Period('2015Q1', 'Q'): continue
        q4 = q - 4
        if q4 not in R.index: continue
        b, b4 = R.loc[q, 'basis'], R.loc[q4, 'basis']
        view = 'main' if b == b4 == 'delivery' else ('acceptance era' if b == b4 == 'acceptance' else 'mixed (not scored)')
        fdate = q.end_time.normalize()                   # last day of the quarter's third month
        K = R[R.results_date < fdate]                    # TEL figures published before the forecast date
        s = lambda k: K.loc[k, 'net_sales_m'] if k in K.index and pd.notna(K.loc[k, 'net_sales_m']) else np.nan
        x2, x2_4, x2_1 = xsum(X, q, 2), xsum(X, q4, 2), xsum(X, q - 1, 2)
        x3, x3_4 = xsum(X, q, 3), xsum(X, q4, 3)
        row = dict(quarter=str(q), view=view, results_date=R.loc[q, 'results_date'].date(), forecast_date=fdate.date(),
                   lead_days=(R.loc[q, 'results_date'] - fdate).days, actual=R.loc[q, 'net_sales_m'],
                   X_m1m2=x2, X_m1m2_q4=x2_4, sales_q4=s(q4))
        row['form'] = s(q4) * x2 / x2_4 if x2_4 > 0 else np.nan
        row['form_3m'] = s(q4) * x3 / x3_4 if x3_4 > 0 else np.nan          # side (a): no lead, information only
        row['form_lastq'] = s(q - 1) * x2 / x2_1 if x2_1 > 0 else np.nan    # side (b)
        row['S_last'] = K.sort_values('results_date').net_sales_m.dropna().iloc[-1] if K.net_sales_m.notna().any() else np.nan
        row['S_yearago'] = s(q4)
        row['S_growth'] = s(q4) * s(q - 1) / s(q - 5)
        row['S_avg2y'] = (s(q4) + s(q - 8)) / 2
        row['guidance_implied'], row['guidance_source'] = guidance(R, q, K)
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c] - x.actual).abs() / x.actual * 100


def score(d, f, hard, need_lead=True):
    d = d.dropna(subset=[f, 'actual']); e = pm(d, f); res = {}
    lead_ok = (d.lead_days > 0) if need_lead else pd.Series(True, index=d.index)
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int(((e < pm(d, c)) & lead_ok)[k].sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2],
                no_lead=int((d.lead_days[k] <= 0).sum()) if need_lead else 'n/a (information only)', all=res)


def bar(s):
    """The protocol's bar on one record: pass, caution or skip (count and lead conditions checked separately)."""
    if s['of'] == 0: return 'none'
    if s['wins'] >= 0.7 * s['of'] and s['miss'] < s['hard_miss']: return 'pass'
    if s['miss'] <= 0.9 * s['hard_miss'] and s['wins'] >= 0.5 * s['of']: return 'caution'
    return 'skip'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    t = d[['quarter', 'view', 'lead_days', 'actual']].copy()
    for c in ['form', 'form_3m', 'form_lastq'] + SIMPLE + ['guidance_implied']:
        t[c + '%'] = ((d[c] - d.actual) / d.actual * 100).round(1)
    print(t.to_string(index=False))
    out = lambda x: x[~x.quarter.str[:4].isin(COVID)]
    M = d[d.view == 'main']; E = d[d.view == 'acceptance era']
    L8 = M.dropna(subset=['form', 'actual']).tail(8)
    pre = M[~M.quarter.isin(L8.quarter)].dropna(subset=['form', 'actual'] + SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast: {hard}, fixed on {len(pre)} main-view quarters before the last 8 ({pre.quarter.iloc[0]}-{pre.quarter.iloc[-1]}): '
          + ', '.join(f'{c} {pm(pre, c).mean():.2f}%' for c in SIMPLE))
    print('Last 8 (main view):', ', '.join(L8.quarter))
    rows = []
    for f in ('form', 'form_3m', 'form_lastq'):
        need = f != 'form_3m'
        views = {'main: all (2022Q2-2026Q3)': M, 'main: outside 2020-23': out(M), 'main: outside, before the last 8': out(M[~M.quarter.isin(L8.quarter)]),
                 'main: last 8': M[M.quarter.isin(L8.quarter)], 'main: last 8 not partly seen': M[M.quarter.isin(L8.quarter) & ~M.quarter.isin(SEEN)],
                 'main: outside, not partly seen': out(M[~M.quarter.isin(SEEN)]),
                 'acceptance era: all (2015Q1-2021Q1)': E, 'acceptance era: outside 2020-23': out(E)}
        for v, x in views.items():
            if x.dropna(subset=[f, 'actual']).empty: continue
            s = score(x, f, hard, need)
            rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}, bar=bar(s)))
            print(f"{f:10} {v:38} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}; bar {bar(s)}")
            if f == 'form' and v in ('main: outside 2020-23', 'main: all (2022Q2-2026Q3)', 'acceptance era: outside 2020-23'): print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)

    print('\nGuidance (information only): Jul-Sep and Jan-Mar quarters with a half-year or full-year forecast out before the forecast date')
    for name, x in (('main', M), ('acceptance era', E)):
        g = x.dropna(subset=['guidance_implied', 'form']).copy()
        if g.empty: continue
        g['right_side'] = np.sign(g.form - g.guidance_implied) == np.sign(g.actual - g.guidance_implied)
        g['form_miss%'] = ((g.form - g.actual) / g.actual * 100).round(1)
        g['guidance_miss%'] = ((g.guidance_implied - g.actual) / g.actual * 100).round(1)
        print(f'  {name}: form on the right side of the implied guidance figure in {int(g.right_side.sum())} of {len(g)}; '
              f'average miss form {pm(g, "form").mean():.2f}% v guidance {pm(g, "guidance_implied").mean():.2f}%')
        print(g[['quarter', 'actual', 'guidance_implied', 'guidance_source', 'form', 'form_miss%', 'guidance_miss%', 'right_side']].round(0).to_string(index=False))

    print('\nFrozen bar (main view, outside 2020-23 is the deciding record):')
    so = score(out(M), 'form', hard); sa = score(M, 'form', hard); s8 = score(M[M.quarter.isin(L8.quarter)], 'form', hard)
    sn = score(out(M[~M.quarter.isin(SEEN)]), 'form', hard); s8n = score(M[M.quarter.isin(L8.quarter) & ~M.quarter.isin(SEEN)], 'form', hard)
    print(f"  outside 2020-23: {so['wins']}/{so['of']} ({so['wins']/so['of']:.0%}), miss {so['miss']}% v {so['hard_miss']}% -> {bar(so)}; "
          f"quarters {so['of']} (12 needed)")
    print(f"  with 2020-23 (all main): {sa['wins']}/{sa['of']}, miss {sa['miss']}% v {sa['hard_miss']}% -> {bar(sa)}")
    print(f"  last 8: {s8['wins']}/8, miss {s8['miss']}% v {s8['hard_miss']}% (5 of 8 and a smaller miss needed)")
    print(f"  without the partly seen 2026Q2-Q3: outside {sn['wins']}/{sn['of']} miss {sn['miss']}% v {sn['hard_miss']}% -> {bar(sn)}; "
          f"last 8 unseen {s8n['wins']}/{s8n['of']}")
    print(f"  lead (main view): min {int(M.lead_days.min())}, median {int(M.lead_days.median())} days")
    b = bar(so); ok8 = s8['wins'] >= 5 and s8['miss'] < s8['hard_miss']; lead = M.lead_days.min() > 0
    if b == 'pass' and not (ok8 and bar(sa) == 'pass' and lead): b = 'caution' if (so['miss'] <= 0.9*so['hard_miss'] and so['wins'] >= so['of']/2) else 'skip'
    if b in ('pass', 'caution') and so['of'] < 12: v = 'promising but too few quarters to trust'
    elif b == 'pass': v = 'worth building' if (bar(sn) == 'pass' and s8n['wins'] >= 0.625*s8n['of']) else 'build with caution, close to worth building'
    elif b == 'caution': v = 'build with caution'
    else: v = 'skip'
    print(f'  mechanical reading of the frozen bar: {v}' + (f' (the record would otherwise read "{b}")' if so['of'] < 12 else ''))
