"""Scores the form fixed in frozen_choices.json (written 22 Dec 2026, before Fanuc's order history was collected).

Figure: Fanuc's FA division orders received per calendar quarter (billion yen), as first printed in that quarter's own
results deck (reported.csv, from build_reported.py), dated to the deck date. 2017Q2-2018Q1 are comparatives from the first
deck in Quartr (25 Jul 2018), so they are dated 25 Jul 2018.
Signal: JMTBA total machine tool orders (million yen), summed over the quarter's three months
(../c_okuma/data/jmtba_monthly.csv: final reports and their posting dates; jmtba_prelim.csv: preliminary reports).

Form:  FA_q = JMTBA_q x (FA_{q-4} / JMTBA_{q-4}). No fit. FA_{q-4} only as printed in a deck released before the
forecast date, otherwise the quarter is not scored.
Forecast date: the posting date of JMTBA's preliminary report for the quarter's third month (prelim_post_date, or the
archive capture date when no posting date is known). For each month the final report is used if it was posted before
that date, otherwise the preliminary. If neither was public by the forecast date (no preliminary copy survives), the
final report stands in and the quarter is flagged.
  How the rule is applied where the files leave a gap (fixed before the first run):
  - the posting date of a preliminary report is printed in the previous month's preliminary report ('next posting');
    jmtba_prelim.csv already carries it as prelim_post_date, and for a month whose own copy is lost it is taken from the
    previous month's copy when that survives;
  - when a third month has no surviving copy and no known posting date, the forecast date is the month end plus the
    longest posting delay seen in every known posting date (fd_source 'assumed'); the quarter is flagged;
  - a final report whose posting date is not on file is taken as posted on the next month's final posting date (the
    latest it can have been, since finals come out in order);
  - the year-ago JMTBA months follow the same rule (they are always final reports by then).
Lead = results date - forecast date; a quarter with lead <= 0 counts as no lead and as a loss.
Simple forecasts (FA as first printed, only quarters before q whose deck came out before the forecast date):
  S_last (latest published quarter), S_yearago (FA_{q-4}), S_growth (FA_{q-4} x FA_{q-1}/FA_{q-5}),
  S_avg2y ((FA_{q-4} + FA_{q-8}) / 2).
Hardest simple forecast: fixed on the scored quarters before the last 8 where every simple forecast exists, outside
2020-2023 if at least 8 such quarters exist, else on all; then used in every view (and for every side form).
Side views, never chosen: 2-of-3 cut (months 1-2 against the same months a year earlier, dated to the posting of month 2's
preliminary report); side form (a) FA_{q-1}/JMTBA_{q-1}; side form (b) FA + Robomachine orders with the year-ago form
(scored against the same kind of simple forecast, built from FA + Robomachine).
Periods: every calendar quarter from 2018Q2 to 2026Q3 where the figure, its q-4 value and the signal exist.
Outputs: periods.csv, scores.csv; prints a summary. Run once (output kept in score_first_run.txt)."""
import pathlib, sys
import numpy as np, pandas as pd

H = pathlib.Path(__file__).resolve().parent
J = H.parent/'c_okuma'/'data'
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
SEEN = ['2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3']
FIRST, LAST = pd.Period('2018Q2', 'Q'), pd.Period('2026Q3', 'Q')
ERAS = (('2018-19', '2018Q1', '2019Q4'), ('2020-23', '2020Q1', '2023Q4'), ('2024-26', '2024Q1', '2026Q4'))


def load():
    fin = pd.read_csv(J/'jmtba_monthly.csv', parse_dates=['final_post_date']).set_index('month')
    # a final with no posting date on file: posted no later than the next month's final
    nxt = fin.final_post_date.shift(-1)
    fin['final_post'] = fin.final_post_date.fillna(nxt)
    pre = pd.read_csv(J/'jmtba_prelim.csv', parse_dates=['prelim_post_date', 'archive_capture', 'next_prelim_post_date']).set_index('month')
    posted = pre.prelim_post_date.dropna().to_dict()
    for m, r in pre.iterrows():  # a preliminary's posting date, printed in the previous month's preliminary
        if pd.notna(r.next_prelim_post_date):
            posted.setdefault(str(pd.Period(m, 'M') + 1), r.next_prelim_post_date)
    lags = [(d - pd.Period(m, 'M').end_time.normalize()).days for m, d in posted.items()]
    return fin, pre, posted, max(lags)


FIN, PRE, POSTED, MAXLAG = load()


def prelim_date(m, capture_cap=None):
    """posting date of month m's preliminary report and how it is known"""
    me = pd.Period(m, 'M').end_time.normalize()
    if m in POSTED:
        return POSTED[m], 'posted'
    if m in PRE.index and pd.notna(PRE.loc[m, 'archive_capture']):
        c = PRE.loc[m, 'archive_capture']
        if capture_cap is not None and (c - me).days > capture_cap:  # side check only, never the frozen run
            return me + pd.Timedelta(days=capture_cap), 'capture capped (assumed)'
        return c, 'capture'
    return me + pd.Timedelta(days=MAXLAG), 'assumed'


def month_value(m, fd):
    """JMTBA total for month m as known on the forecast date fd, and its source"""
    if m not in FIN.index:
        return np.nan, 'missing'
    if pd.notna(FIN.loc[m, 'final_post']) and FIN.loc[m, 'final_post'] < fd:
        return float(FIN.loc[m, 'total']), 'final'
    if m in PRE.index:
        return float(PRE.loc[m, 'total']), 'prelim'
    return float(FIN.loc[m, 'total']), 'final stand-in'


def months(q):
    p = q.asfreq('M', 'end')
    return [str(p - 2), str(p - 1), str(p)]


def jsum(ms, fd):
    v = [month_value(m, fd) for m in ms]
    return sum(x for x, _ in v), [s for _, s in v]


def build(shift=0, capture_cap=None, fa_basis='first'):
    """one row per quarter 2018Q2-2026Q3. shift: days added to both forecast dates (side check). capture_cap: cap on archive
    capture delays (side check). fa_basis 'latest': inputs use the latest print before the date, restatements included
    (side check). The frozen run is build() with the defaults."""
    R = pd.read_csv(H/'reported.csv', parse_dates=['results_date', 'restated_date'])
    R['q'] = pd.PeriodIndex(R.quarter, freq='Q'); R = R.set_index('q')
    R['farm'] = R.fa_orders + R.robomachine_orders
    R['farm_restated'] = R.fa_restated + R.robomachine_restated

    def known(col, k, q, fd):
        """figure col for quarter k (< q), as printed in a deck released before fd"""
        if k >= q or k not in R.index or not R.loc[k, 'results_date'] < fd:
            return np.nan
        if fa_basis == 'latest' and pd.notna(R.loc[k, 'restated_date']) and R.loc[k, 'restated_date'] < fd:
            return R.loc[k, {'fa_orders': 'fa_restated', 'farm': 'farm_restated'}[col]]
        return R.loc[k, col]

    def simples(col, q, fd):
        g = lambda k: known(col, k, q, fd)
        pub = [k for k in R.index if k < q and R.loc[k, 'results_date'] < fd]
        return dict(S_last=g(max(pub)) if pub else np.nan, S_yearago=g(q - 4), S_growth=g(q - 4)*g(q - 1)/g(q - 5),
                    S_avg2y=(g(q - 4) + g(q - 8))/2)

    out = []
    q = FIRST
    while q <= LAST:
        ms, ms4, ms1 = months(q), months(q - 4), months(q - 1)
        fd, fds = prelim_date(ms[2], capture_cap); fd = fd + pd.Timedelta(days=shift)
        fd2, fd2s = prelim_date(ms[1], capture_cap); fd2 = fd2 + pd.Timedelta(days=shift)
        res = R.loc[q, 'results_date'] if q in R.index else pd.NaT
        jq, src = jsum(ms, fd); j4, src4 = jsum(ms4, fd); j1, _ = jsum(ms1, fd)
        j2q, src2 = jsum(ms[:2], fd2); j24, _ = jsum(ms4[:2], fd2)
        fa4, fa1, farm4 = known('fa_orders', q - 4, q, fd), known('fa_orders', q - 1, q, fd), known('farm', q - 4, q, fd)
        row = dict(quarter=str(q), results_date=res.date() if pd.notna(res) else None,
                   forecast_date=fd.date(), fd_source=fds, lead_days=(res - fd).days if pd.notna(res) else np.nan,
                   month_sources='/'.join(src), flagged='final stand-in' in src,
                   actual=R.loc[q, 'fa_orders'] if q in R.index else np.nan,
                   actual_farm=R.loc[q, 'farm'] if q in R.index else np.nan,
                   jmtba_q=jq, jmtba_q4=j4, fa_q4=fa4)
        row['form'] = jq*fa4/j4 if j4 > 0 else np.nan
        row['form_a_lastq'] = jq*fa1/j1 if j1 > 0 else np.nan
        row['form_b_fa_rm'] = jq*farm4/j4 if j4 > 0 else np.nan
        row.update(simples('fa_orders', q, fd))
        row.update({k + '_farm': v for k, v in simples('farm', q, fd).items()})
        # 2-of-3 cut, dated to the posting of month 2's preliminary report
        row.update(fd_2of3=fd2.date(), fd_2of3_source=fd2s, lead_2of3=(res - fd2).days if pd.notna(res) else np.nan,
                   month_sources_2of3='/'.join(src2), flagged_2of3='final stand-in' in src2)
        fa4b = known('fa_orders', q - 4, q, fd2)
        row['form_2of3'] = fa4b*j2q/j24 if j24 > 0 else np.nan
        row.update({k + '_2of3': v for k, v in simples('fa_orders', q, fd2).items()})
        out.append(row)
        q += 1
    return pd.DataFrame(out)


# which columns each form is scored with: (forecast, actual, simple-forecast suffix, lead column)
FORMS = {'form': ('form', 'actual', '', 'lead_days'), 'form_2of3': ('form_2of3', 'actual', '_2of3', 'lead_2of3'),
         'form_a_lastq': ('form_a_lastq', 'actual', '', 'lead_days'), 'form_b_fa_rm': ('form_b_fa_rm', 'actual_farm', '_farm', 'lead_days')}


def pm(x, c, a='actual'):
    return (x[c] - x[a]).abs()/x[a]*100


def score(d, f, hard):
    """wins of form f against each simple forecast (a quarter with no lead is a loss), on the quarters where both exist;
    misses (mean absolute % miss) of f and of the hardest simple on the quarters where the hardest exists"""
    c, a, suf, lead = FORMS[f]
    d = d.dropna(subset=[c, a]); e = pm(d, c, a); res = {}
    for s in SIMPLE:
        k = d[s + suf].notna()
        res[s] = (int(((e < pm(d, s + suf, a)) & (d[lead] > 0))[k].sum()), int(k.sum()),
                  round(pm(d, s + suf, a)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard + suf].notna()
    return dict(wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2) if k.any() else np.nan,
                hard_miss=res[hard][2], no_lead=int((d[lead][k] <= 0).sum()), all=res)


outside = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]


def last8(d):
    return d.dropna(subset=['form', 'actual']).quarter.tail(8).tolist()


def fix_hardest(d):
    sc = d.dropna(subset=['form', 'actual'])
    pre = sc[~sc.quarter.isin(last8(d))].dropna(subset=SIMPLE)
    fix = outside(pre) if len(outside(pre)) >= 8 else pre
    return min(SIMPLE, key=lambda c: pm(fix, c).mean()), fix, fix is not pre


def views(d):
    L8 = last8(d)
    v = {'all': d, 'outside 2020-23': outside(d), 'outside, before the last 8': outside(d[~d.quarter.isin(L8)]),
         'last 8': d[d.quarter.isin(L8)], 'last 8 not seen': d[d.quarter.isin(L8) & ~d.quarter.isin(SEEN)],
         'outside, not seen': outside(d[~d.quarter.isin(SEEN)]), 'outside, not flagged': outside(d[~d.flagged])}
    for name, a, b in ERAS:
        v['era ' + name] = d[(d.quarter >= a) & (d.quarter <= b)]
    return v


def verdict(o, b8, l8, lead_ok):
    """frozen bar (protocol, with the 'seen' rule)"""
    meets = lambda s: s['of'] >= 12 and s['wins'] >= 0.7*s['of'] and s['miss'] < s['hard_miss']
    if not lead_ok:
        return 'no lead'
    if meets(o) and l8['wins'] >= 5 and l8['miss'] < l8['hard_miss']:
        return 'worth building' if meets(b8) else 'build with caution, close to worth building'
    if o['of'] < 12 and o['wins'] >= 0.7*o['of'] and o['miss'] < o['hard_miss']:
        return 'promising but too few quarters to trust'
    if o['miss'] <= 0.9*o['hard_miss'] and o['wins'] >= 0.5*o['of']:
        return 'build with caution'
    return 'skip'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    print(f'Longest preliminary posting delay on file: {MAXLAG} days after month end (used only where no date is known).')
    t = d[['quarter', 'results_date', 'forecast_date', 'fd_source', 'lead_days', 'month_sources', 'actual']].copy()
    for c in ['form'] + SIMPLE:
        t[c + '%'] = ((d[c] - d.actual)/d.actual*100).round(1)
    print(t.to_string(index=False))
    sc = d.dropna(subset=['form', 'actual'])
    print(f'\nScored quarters: {len(sc)} ({sc.quarter.iloc[0]} to {sc.quarter.iloc[-1]}); not scored: '
          + ', '.join(d[~d.quarter.isin(sc.quarter)].quarter) + '; flagged (final stood in): ' + ', '.join(d[d.flagged].quarter)
          + '; no lead: ' + ', '.join(sc[sc.lead_days <= 0].quarter))
    hard, fix, out_used = fix_hardest(d)
    print(f'Hardest simple forecast: {hard}, fixed on {len(fix)} quarters ({"outside 2020-23" if out_used else "all years"}: '
          f'{", ".join(fix.quarter)}): ' + ', '.join(f'{c} {pm(fix, c).mean():.2f}%' for c in SIMPLE))
    rows = []
    for f in FORMS:
        for v, x in views(d).items():
            s = score(x, f, hard)
            if s['of'] == 0: continue
            rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:13} {v:28} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
            if f == 'form' and v == 'outside 2020-23': print('      every simple (wins, of, simple miss):', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
    V = views(d); o, b8, l8 = (score(V[k], 'form', hard) for k in ('outside 2020-23', 'outside, before the last 8', 'last 8'))
    lead_ok = (sc.lead_days > 0).mean() >= 0.5
    print(f'\nLead (form): {int((sc.lead_days > 0).sum())} of {len(sc)} quarters positive; median {sc.lead_days.median():.0f} days, '
          f'range {sc.lead_days.min():.0f} to {sc.lead_days.max():.0f}; with a posted date only: median '
          f'{sc[sc.fd_source == "posted"].lead_days.median():.0f} days ({int((sc.fd_source == "posted").sum())} quarters)')
    print('Frozen verdict (bar applied mechanically):', verdict(o, b8, l8, lead_ok))
