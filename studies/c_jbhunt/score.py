"""Scores the form fixed in frozen_choices.json (22 Dec 2026): J.B. Hunt Intermodal (JBI) loads per quarter from the rail
containers its two rail partners' networks originate (STB EP 724, 'Weekly Carloads By 22 Commodity Categories', Containers,
Originated, BNSF + NS + CSX), at last year's loads per container for the same quarter. No fit.
Inputs: reported.csv (build_reported.py) and the STB consolidated file, read in place from the rail panel study.
Outputs: periods.csv (one row per quarter and timing view), scores.csv. Misses in percent of the reported figure.
A quarter whose lead is 0 days or less counts as a loss.

Signal: each column of the STB file is a report date; its week ends 5 days earlier and belongs to the quarter it ends in.
Signal_q = average over the quarter's reported weeks of the sum BNSF + NS + CSX. Every value in the file counts as reported
(two CSX weeks look like filing errors: 1,862 for the week ending 30 Jun 2017 and 0 for 18 Sep 2020; they are kept here, as
the frozen rule does not drop weeks, and checks.py shows them dropped). A quarter (or its year-ago quarter) with fewer than
10 reported weeks is not scored.
Timing views: k = 0 (main: all weeks; forecast date = quarter end + 8 days) and k = 1, 2, 4 (the quarter's last k weeks left
out, and the year-ago quarter's last k weeks left out too, so the same weeks are compared; forecast date 7, 14, 28 days
earlier). The 10-week rule is applied to the full quarter's reported weeks in every view."""
import pathlib, sys, datetime as dt
import numpy as np, pandas as pd, openpyxl
H = pathlib.Path(__file__).resolve().parent
ROOT = H.parent.parent
STB = ROOT/'studies'/'c_rail_panel'/'data'/'ep724_consolidated_through_2026-12-16.xlsx'
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2026Q3']                      # frozen bar: 1 of the last 8 seen (2025Q3 loads were also seen, as 2026Q3's comparative)
RAILS = ('BNSF', 'NS', 'CSX')
FIRST, LAST = pd.Period('2018Q2', 'Q'), pd.Period('2026Q3', 'Q')
EARLIER = {0: 0, 1: 7, 2: 14, 4: 28}   # weeks left out -> days earlier than quarter end + 8
P = lambda s: pd.Period(s, 'Q')


def weekly():
    """Weekly containers originated by railroad, indexed by week end (report date - 5 days)."""
    wb = openpyxl.load_workbook(STB, read_only=True)
    it = wb['Sheet1'].iter_rows(values_only=True); hdr = next(it); out = {}
    for r in it:
        if r[0] in RAILS and r[3] == 'Weekly Carloads By 22 Commodity Categories' and r[4] == 'Containers' and r[5] == 'Originated':
            out[r[0]] = {h.date() - dt.timedelta(days=5): v for h, v in zip(hdr, r) if isinstance(h, dt.datetime) and isinstance(v, (int, float))}
    assert set(out) == set(RAILS), out.keys()
    W = pd.DataFrame(out).sort_index(); W.index = pd.to_datetime(W.index)
    return W


def signals(W, k, cols=RAILS):
    """Per quarter: (average of the summed weekly values over the quarter's weeks except its last k, number of reported weeks)."""
    s = W[list(cols)].sum(axis=1, min_count=len(cols)).dropna(); g = {}
    for q, x in s.groupby(s.index.to_period('Q')):
        x = x.sort_index(); n = len(x)
        g[q] = (x.iloc[:n-k].mean() if n - k > 0 else np.nan, n)
    return g


def build(k=0, W=None):
    W = weekly() if W is None else W
    R = pd.read_csv(H/'reported.csv', parse_dates=['results_date']); R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); R = R.set_index('q')
    S, SB = signals(W, k), signals(W, k, ('BNSF',))
    S1 = signals(W, 0)                 # side form (a) uses the whole of last quarter, long public by the forecast date
    sig = lambda G, q: G[q][0] if q in G and G[q][1] >= 10 else np.nan
    out = []
    for q in R.index:
        if q < FIRST or q > LAST: continue
        fdate = q.end_time.normalize() + pd.Timedelta(days=8 - EARLIER[k])
        K = R[R.results_date < fdate]                       # only figures published before the forecast date
        lo = lambda j: K.loc[j, 'jbi_loads'] if j in K.index else np.nan
        rv = lambda j: K.loc[j, 'jbi_revenue_k'] if j in K.index else np.nan
        q4 = q - 4
        s, s4 = sig(S, q), sig(S, q4)
        row = dict(quarter=str(q), weeks_left_out=k, weeks=S.get(q, (np.nan, 0))[1], weeks_q4=S.get(q4, (np.nan, 0))[1],
                   results_date=R.loc[q, 'results_date'].date(), forecast_date=fdate.date(),
                   lead_days=(R.loc[q, 'results_date'] - fdate).days, actual=R.loc[q, 'jbi_loads'],
                   actual_rev=R.loc[q, 'jbi_revenue_k'], signal=s, signal_q4=s4)
        row['form'] = lo(q4) * s / s4 if s4 > 0 else np.nan
        s1 = sig(S1, q - 1) if k == 0 else (S1[q-1][0] if q-1 in S1 and S1[q-1][1] >= 10 else np.nan)
        row['form_a_lastq'] = lo(q - 1) * s / s1 if s1 > 0 else np.nan
        b, b4 = sig(SB, q), sig(SB, q4)
        row['form_b_bnsf'] = lo(q4) * b / b4 if b4 > 0 else np.nan
        row['form_c_rev'] = rv(q4) * s / s4 if s4 > 0 else np.nan
        for pre, f in (('', lo), ('rev_', rv)):
            col = 'jbi_loads' if pre == '' else 'jbi_revenue_k'
            row[pre + 'S_last'] = K[col].iloc[-1] if len(K) else np.nan          # K is in quarter order: the newest published quarter
            row[pre + 'S_yearago'] = f(q4)
            row[pre + 'S_growth'] = f(q4) * f(q - 1) / f(q - 5)
            row[pre + 'S_avg2y'] = (f(q4) + f(q - 8)) / 2
        if np.isnan(s) or np.isnan(s4): row['form'] = row['form_c_rev'] = row['form_a_lastq'] = np.nan
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c, a='actual'): return (x[c] - x[a]).abs() / x[a] * 100


def score(d, f, hard, a='actual', pre=''):
    """Wins of form f against each simple forecast (a win needs a smaller miss and a lead above 0), on quarters where both exist."""
    d = d.dropna(subset=[f, a]); e = pm(d, f, a); res = {}
    for c in SIMPLE:
        c = pre + c; k = d[c].notna()
        res[c] = (int(((e < pm(d, c, a)) & (d.lead_days > 0))[k].sum()), int(k.sum()), round(pm(d, c, a)[k].mean(), 2) if k.any() else np.nan)
    h = pre + hard; k = d[h].notna()
    return dict(wins=res[h][0], of=res[h][1], miss=round(e[k].mean(), 2), hard_miss=res[h][2], no_lead=int((d.lead_days[k] <= 0).sum()), all=res)


out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]


def fix_hard(d, f='form', pre='', a='actual'):
    """Hardest simple: fixed on scored quarters before the last 8 where every simple exists, outside 2020-23 if >= 8 such."""
    sc = d.dropna(subset=[f, a])
    pre8 = sc[~sc.quarter.isin(sc.quarter.tail(8))].dropna(subset=[pre + c for c in SIMPLE])
    fix = out(pre8) if len(out(pre8)) >= 8 else pre8
    return min(SIMPLE, key=lambda c: pm(fix, pre + c, a).mean()), fix, fix is not pre8


def views(d, f):
    L8 = d.dropna(subset=[f, 'actual']).tail(8)
    return {'all': d, 'outside 2020-23': out(d), 'outside, before the last 8': out(d[~d.quarter.isin(L8.quarter)]), 'last 8': L8,
            'last 8 without 2026Q3': L8[~L8.quarter.isin(SEEN)], 'outside, without 2026Q3': out(d[~d.quarter.isin(SEEN)]),
            '2018-19': d[d.quarter < '2020'], '2020-23': d[(d.quarter >= '2020') & (d.quarter < '2024')], '2024-26': d[d.quarter >= '2024']}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    W = weekly()
    D = {k: build(k, W) for k in EARLIER}
    d = D[0]
    pd.concat(D.values()).to_csv(H/'periods.csv', index=False, float_format='%.6g')
    t = d[['quarter', 'weeks', 'lead_days', 'actual']].copy()
    for c in ['form', 'form_a_lastq', 'form_b_bnsf', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']:
        t[c + '%'] = ((d[c] - d.actual) / d.actual * 100).round(1)
    print(t.to_string(index=False))
    hard, fix, outside = fix_hard(d)
    print(f'\nHardest simple forecast: {hard}, fixed on {len(fix)} quarters ({"outside 2020-23" if outside else "all years"}: {", ".join(fix.quarter)}): '
          + ', '.join(f'{c} {pm(fix, c).mean():.2f}%' for c in SIMPLE))
    hard_r, fix_r, _ = fix_hard(d, 'form_c_rev', 'rev_', 'actual_rev')
    print(f'Side form (c), revenue: hardest simple on revenue {hard_r}, fixed on {len(fix_r)} quarters: '
          + ', '.join(f'{c} {pm(fix_r, "rev_" + c, "actual_rev").mean():.2f}%' for c in SIMPLE))
    rows = []
    for k, dk in D.items():
        forms = ['form', 'form_a_lastq', 'form_b_bnsf', 'form_c_rev'] if k == 0 else ['form']
        for f in forms:
            a, pre, h = ('actual_rev', 'rev_', hard_r) if f == 'form_c_rev' else ('actual', '', hard)
            for v, x in views(dk, f).items():
                if x.dropna(subset=[f, a]).empty: continue
                s = score(x, f, h, a, pre)
                rows.append(dict(weeks_left_out=k, form=f, view=v, hardest=h, **{kk: s[kk] for kk in s if kk != 'all'}))
                print(f"k={k} {f:13} {v:28} {s['wins']}/{s['of']} v {h}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
                if k == 0 and f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    sc = pd.DataFrame(rows); sc.to_csv(H/'scores.csv', index=False)
    g = lambda v: sc[(sc.weeks_left_out == 0) & (sc.form == 'form') & (sc.view == v)].iloc[0]
    o, l8, p8 = g('outside 2020-23'), g('last 8'), g('outside, before the last 8')
    print('\nBar (main form, all weeks):')
    print(f"  outside 2020-23: {o.wins}/{o.of} = {o.wins/o.of:.0%} (need >= 70% of >= 12), miss {o.miss}% v {o.hard_miss}% -> "
          f"{'met' if o.of >= 12 and o.wins >= 0.7*o.of and o.miss < o.hard_miss else 'not met'}")
    print(f"  last 8: {l8.wins}/8 (need >= 5), miss {l8.miss}% v {l8.hard_miss}% -> {'met' if l8.wins >= 5 and l8.miss < l8.hard_miss else 'not met'}")
    print(f"  before the last 8, outside 2020-23: {p8.wins}/{p8.of}, miss {p8.miss}% v {p8.hard_miss}%")
    print(f"  lead: min {d.lead_days.min()} median {d.lead_days.median():.0f} days (assumed posting by quarter end + 8)")
    print(f"  caution test (outside 2020-23): miss {(1 - o.miss/o.hard_miss)*100:.0f}% smaller (need >= 10%), wins {o.wins}/{o.of} (need >= half)")
    w26 = d[d.quarter == '2026Q3']; w26 = bool(((pm(w26, 'form') < pm(w26, hard)) & (w26.lead_days > 0)).iloc[0])
    print(f"  2026Q3 (seen) is a {'win' if w26 else 'loss'} for the form")
