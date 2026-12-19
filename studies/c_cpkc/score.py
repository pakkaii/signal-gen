"""Scores the form fixed in frozen_choices.json: CP / CPKC quarterly revenue from the company's own weekly revenue ton-miles (RTM),
times last quarter's revenue per RTM, with a diesel fuel-surcharge term and a USD/CAD term.
Inputs (data/): feed_miles_all.json (the investor site's weekly 'Weekly Metrics - Miles' items, 2017-2026, as posted),
wb/km_20170226234934.html (Wayback copy of investor.cpr.ca key metrics, Feb 2017: 2016 weekly RTMs), wb/CP-Weekly-RTMs-and-Carloads_2023-03-04.xlsx
(Wayback copy of CP's own weekly file of March 2023: fills weeks the feed lacks), transport_infra_cpkc_vol2026.xlsx (CPKC weekly file, Dec 2026,
combined basis, for post-merger quarters), comb_eia_diesel_m.xls, comb_h10_cad.htm; revenue.csv (revenue.py).
Outputs: weekly.csv, quarters.csv, scores.csv. Misses in percent of revenue."""
import json, re, sys, pathlib, datetime as dt
import numpy as np, pandas as pd, openpyxl, xlrd
H = pathlib.Path(__file__).resolve().parent
D = H / 'data'
P = lambda s: pd.Period(s, 'Q')
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y']
FX_SHARE = float(dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('fx', 0.5))
DROP_LAST_WEEK = '--drop-last-week' in sys.argv


def sat(d):
    """feed dates are week-ending Saturdays; a few are typed on another day: move to the nearest Saturday."""
    k = (5 - d.weekday()) % 7
    return d + dt.timedelta(days=k if k <= 3 else k - 7)


def weekly_cp():
    """CP alone, before the merger. {week_end: (rtm_m, source)}"""
    W = {}
    j = json.load(open(D / 'feed_miles_all.json', encoding='utf-8'))
    for a in (j['GetContentAssetListResult'] if isinstance(j, dict) else j):
        d = dt.datetime.strptime(a['ContentAssetDate'], '%m/%d/%Y %H:%M:%S').date()
        if d.year <= 2022:
            W[sat(d)] = (float(a['Title'].replace(',', '').strip()), 'feed' + ('' if sat(d) == d else f' (dated {d})'))
    html = (D / 'wb' / 'km_20170226234934.html').read_text(encoding='utf-8', errors='replace')
    arr = [float(x) for x in re.search(r"name:\s*'2016',\s*data:\s*\[([0-9,\s]+)\]", html).group(1).split(',')]
    assert len(arr) == 52
    for i, v in enumerate(arr):
        W.setdefault(dt.date(2016, 1, 9) + dt.timedelta(days=7 * i), (v, 'wayback 2017-02-26 page, 2016 series'))
    wb = openpyxl.load_workbook(D / 'wb' / 'CP-Weekly-RTMs-and-Carloads_2023-03-04.xlsx', read_only=True, data_only=True)
    for y in range(2017, 2023):
        rows = list(wb[f'CP {y}'].iter_rows(values_only=True))
        end = [r for r in rows if r and r[1] == 'Ending'][0]
        tot = [r for r in rows if r and isinstance(r[1], str) and r[1].upper().startswith('TOTAL')][0]
        for e, v in zip(end[2:], tot[2:]):
            if isinstance(e, dt.datetime) and isinstance(v, (int, float)):
                W.setdefault(e.date(), (float(v), 'CP weekly file of March 2023 (feed lacks the week)'))
    return W


def weekly_cpkc():
    W = {}
    wb = openpyxl.load_workbook(D / 'transport_infra_cpkc_vol2026.xlsx', read_only=True, data_only=True)
    for y in range(2022, 2027):
        rows = list(wb[f'CPKC {y}'].iter_rows(values_only=True))
        end = [r for r in rows if r and r[1] == 'Ending'][0]
        tot = [r for r in rows if r and isinstance(r[1], str) and r[1].upper().startswith('TOTAL REVENUE')][0]
        for e, v in zip(end[2:], tot[2:]):
            if isinstance(e, dt.datetime) and isinstance(v, (int, float)):
                W[e.date()] = (float(v), f'CPKC weekly file Dec 2026, sheet {y}')
    return W


def quarterly(W):
    """{quarter: (rtm sum over covered days, share of days covered, forecast date)}"""
    day = {}
    for e, (v, _) in W.items():
        for k in range(7):
            day[e - dt.timedelta(days=k)] = v / 7
    out = {}
    for q in sorted({pd.Period(d, 'Q') for d in day}):
        s, e = q.start_time.date(), q.end_time.date()
        n = (e - s).days + 1
        last_wk = max(w for w in W if w - dt.timedelta(days=6) <= e)
        days = [s + dt.timedelta(days=i) for i in range(n)]
        if DROP_LAST_WEEK:      # check: leave out the week that contains the quarter's last day; scale up the rest
            cov = [d for d in days if d in day and not (last_wk - dt.timedelta(days=6) <= d <= last_wk)]
            tot = sum(day[d] for d in cov) * n / len(cov) if cov else np.nan
        else:
            cov = [d for d in days if d in day]
            tot = sum(day[d] for d in cov)
        out[q] = (tot, len([d for d in days if d in day]) / n, last_wk + dt.timedelta(days=3))
    return out


def diesel():
    s = xlrd.open_workbook(str(D / 'comb_eia_diesel_m.xls')).sheet_by_name('Data 1'); M = {}
    for i in range(3, s.nrows):
        if s.cell_value(i, 1) != '':
            M[pd.Period(xlrd.xldate_as_datetime(s.cell_value(i, 0), 0), 'M')] = s.cell_value(i, 1)
    return lambda q: np.mean([M.get(pd.Period(q.start_time, 'M') + i - 2, np.nan) for i in range(3)])


def fx():
    t = (D / 'comb_h10_cad.htm').read_text(encoding='utf-8', errors='replace')
    R = {}
    for d, v in re.findall(r'<th[^>]*>\s*(\d{1,2}-[A-Z]{3}-\d{2})\s*</th>\s*<td[^>]*>\s*([0-9.]+)\s*</td>', t):
        R[dt.datetime.strptime(d, '%d-%b-%y').date()] = float(v)
    S = pd.Series(R).sort_index()
    return lambda q: S[(S.index >= q.start_time.date()) & (S.index <= q.end_time.date())].mean()


def build():
    Rv = pd.read_csv(H / 'revenue.csv', dtype=str)
    A = {P(q): float(v) for q, v in zip(Rv.quarter, Rv.revenue_mcad)}
    pub = {}
    for q, f, r in zip(Rv.quarter, Rv.filed, Rv.release):
        pub[P(q)] = dt.date.fromisoformat(r) if isinstance(r, str) and r else dt.date.fromisoformat(f) - dt.timedelta(days=1)
    Dq, Fq = diesel(), fx()
    rows = []
    for basis, W, qs in (('CP', weekly_cp(), (P('2016Q2'), P('2022Q4'))), ('CPKC', weekly_cpkc(), (P('2023Q4'), P('2026Q3')))):
        Q = quarterly(W)
        lo = P('2014Q1') if basis == 'CP' else P('2023Q3')      # simple forecasts on one basis only
        hi = P('2023Q1') if basis == 'CP' else P('2099Q4')
        for q in pd.period_range(qs[0], qs[1], freq='Q'):
            r, cov, fdate = Q.get(q, (np.nan, 0, None)); r1, cov1, _ = Q.get(q - 1, (np.nan, 0, None))
            K = {k: v for k, v in A.items() if lo <= k <= hi and pub[k] < fdate}
            ok = cov >= 0.9 and cov1 >= 0.9 and q - 1 in K
            base = r * K[q - 1] / r1 if ok else np.nan
            fuel = 1 + 0.10 * ((Dq(q) - 2.0) / (Dq(q - 1) - 2.0) - 1)
            fxt = 1 + FX_SHARE * (Fq(q) / Fq(q - 1) - 1)
            row = dict(basis=basis, quarter=str(q), actual=A.get(q, np.nan), release=pub[q].isoformat(), forecast_date=fdate.isoformat(),
                       lead_days=(pub[q] - fdate).days, rtm=round(r, 1), cover=round(cov, 3), rtm_prev=round(r1, 1), cover_prev=round(cov1, 3),
                       D=round(Dq(q), 4), D_prev=round(Dq(q - 1), 4), FX=round(Fq(q), 5), FX_prev=round(Fq(q - 1), 5),
                       form=base * fuel * fxt, form_noFX=base * fuel, form_nofuel=base * fxt, base=base)
            row['S_last'] = K.get(q - 1, np.nan); row['S_yearago'] = K.get(q - 4, np.nan)
            row['S_growth'] = K[q - 1] ** 2 / K[q - 2] if q - 1 in K and q - 2 in K else np.nan
            row['S_avg4'] = np.mean([K[q - i] for i in range(1, 5)]) if all(q - i in K for i in range(1, 5)) else np.nan
            row['S_avg2y'] = (K[q - 4] + K[q - 8]) / 2 if q - 4 in K and q - 8 in K else np.nan
            rows.append(row)
    return pd.DataFrame(rows), weekly_cp(), weekly_cpkc()


def pm(x, c): return (x[c] - x.actual).abs() / x.actual * 100


def score(d, f, hard, fallback=None):
    """wins of form f against `hard` (or `fallback` where `hard` is missing). Quarters with no lead count as losses."""
    d = d.dropna(subset=[f]).copy()
    h = d[hard].copy()
    if fallback:
        h = h.fillna(d[fallback])
    d['_h'] = h; d = d.dropna(subset=['_h'])
    e, eh = pm(d, f), pm(d, '_h')
    win = (e < eh) & (d.lead_days > 0)
    res = {c: (int(((e < pm(d, c)) & (d.lead_days > 0))[d[c].notna()].sum()), int(d[c].notna().sum()),
               round(pm(d, c)[d[c].notna()].mean(), 2)) for c in SIMPLE + ['base']}
    return dict(n=len(d), wins=int(win.sum()), wins_ignoring_lead=int((e < eh).sum()), of=len(d), miss=round(e.mean(), 2),
                hard_miss=round(eh.mean(), 2), no_lead=int((d.lead_days <= 0).sum()), all=res)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d, Wcp, Wk = build()
    if FX_SHARE == 0.5 and not DROP_LAST_WEEK:
        d.to_csv(H / 'quarters.csv', index=False, float_format='%.6g')
        pd.DataFrame([dict(basis=b, week_end=k, rtm_m=v[0], source=v[1]) for b, W in (('CP', Wcp), ('CPKC', Wk)) for k, v in sorted(W.items())]
                     ).to_csv(H / 'weekly.csv', index=False)
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    pre = d[(d.quarter < '2024Q4')].dropna(subset=['form'] + SIMPLE)
    pre_o = out(pre)
    fixon = pre_o if len(pre_o) >= 8 else pre
    hard = min(SIMPLE, key=lambda c: pm(fixon, c).mean())
    print(f'FX share {FX_SHARE}; drop last week: {DROP_LAST_WEEK}')
    print(f'hardest simple forecast fixed on {len(fixon)} quarters ({fixon.quarter.min()}-{fixon.quarter.max()}): {hard} '
          + ', '.join(f'{c} {pm(fixon, c).mean():.2f}%' for c in SIMPLE))
    print('quarters with no lead (company figure out before the forecast date):', list(d[d.lead_days <= 0].quarter))
    cp, ck = d[d.basis == 'CP'], d[d.basis == 'CPKC']
    views = {'UNSEEN CP all 2016Q2-2022Q4': cp, 'UNSEEN CP outside 2020-23': out(cp), 'UNSEEN CP 2020-22': cp[cp.quarter >= '2020Q1'],
             'SEEN CPKC all 2023Q4-2026Q3': ck, 'SEEN CPKC outside 2020-23': out(ck), 'last 8 (2024Q4-2026Q3)': ck[ck.quarter >= '2024Q4']}
    rows = []
    for f in ('form', 'form_noFX', 'form_nofuel', 'base'):
        print(f'\n== {f}')
        for v, x in views.items():
            s = score(x, f, hard, fallback='S_last' if 'CPKC' in v or 'last 8' in v else None)
            rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"  {v:30} {s['wins']}/{s['of']} v {hard} (ignoring lead {s['wins_ignoring_lead']}); miss {s['miss']}% v {s['hard_miss']}%; no-lead {s['no_lead']}")
            if f == 'form':
                print('      every simple (wins, of, miss):', s['all'])
    if FX_SHARE == 0.5 and not DROP_LAST_WEEK:
        pd.DataFrame(rows).to_csv(H / 'scores.csv', index=False)
        cols = ['basis', 'quarter', 'actual', 'form', 'base', hard, 'S_last', 'lead_days', 'cover', 'cover_prev']
        x = d[cols].copy()
        for c in ['form', 'base', hard, 'S_last']:
            x[c + '%'] = ((x[c] - x.actual) / x.actual * 100).round(2)
        print('\n' + x[['basis', 'quarter', 'actual', 'form%', 'base%', hard + '%', 'S_last%', 'lead_days', 'cover', 'cover_prev']].to_string(index=False))
