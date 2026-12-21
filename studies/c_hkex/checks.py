"""Checks (score.py is not edited). Runs: score_first_run.txt (total-revenue basis, before the review), score_corrected_run.txt (after
extraction/corrections.csv: core business revenue basis, as the frozen 80% rule then requires). Two flaws in score.py's own views are
corrected here: it scores 2009 although frozen_choices.json starts at 2010Q1, and it counts quarters with no reported figure as losses.
Official view: quarters from 2010Q1 with a reported figure; hardest simple forecast re-fixed by the frozen rule on that set.
Sections: 1 official result; 2 seen quarters; 3 margins; 4 side views (total basis; combined investment-and-sundry line as M); 5 eras;
6 turnover against the fee lines; 7 lead. Prints only (> checks_output.txt)."""
import sys, pathlib, tempfile, shutil
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
pct = lambda x, c: (x[c] - x.actual) / x.actual * 100
R0 = pd.read_csv(H/'reported.csv')


def run(R):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); R.to_csv(t/'reported.csv', index=False)
        for f in ('turnover_daily.csv', 'hibor_daily.csv'): shutil.copy(H/f, t/f)
        S.H = t; d = S.build()
    S.H = H
    return d[(d.quarter >= '2010Q1') & d.actual.notna()].reset_index(drop=True)


def hardest(d):
    sc = d.dropna(subset=['form'])
    pre = d[~d.quarter.isin(sc.quarter.tail(8))].dropna(subset=['form'] + S.SIMPLE)
    fix = out(pre) if len(out(pre)) >= 8 else pre
    return min(S.SIMPLE, key=lambda c: S.pm(fix, c).mean()), len(fix), 'outside 2020-23' if fix is not pre else 'all years', {c: round(S.pm(fix, c).mean(), 2) for c in S.SIMPLE}


def views(d, f, hard, seen=S.SEEN):
    L8 = d.dropna(subset=[f]).tail(8); r = {}
    for name, x in (('outside 2020-23', out(d)), ('outside, before last 8', out(d[~d.quarter.isin(L8.quarter)])), ('last 8', L8),
                    ('all', d), ('outside, not seen', out(d[~d.quarter.isin(seen)])), ('outside, no LME 2013', out(d[~d.quarter.isin(S.LME)]))):
        s = S.score(x, f, hard)
        r[name] = f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}% ({(1 - s['miss']/s['hard_miss'])*100:.0f}% smaller)" if s['of'] else 'none'
    return r


def show(title, d):
    h, n, where, allm = hardest(d)
    print(f'{title}\n  hardest simple forecast: {h} (fixed on {n} quarters, {where}): {allm}')
    for f in ('form', 'form_noH', 'form_Olast', 'form_turnover_only'):
        print(f'  {f}:'); [print(f'     {k:24} {v}') for k, v in views(d, f, h).items()]
    return h


d = run(R0)
print('1. OFFICIAL: core business revenue (current definition), M = Margin + Clearing House Funds NII, quarters from 2010Q1 with a figure')
H1 = show('', d)
o = out(d).dropna(subset=['form'])
print('  scored quarters outside 2020-23:', list(o.quarter))
for c in S.SIMPLE:
    k = o[c].notna(); e = pct(o, 'form').abs()
    print(f'  form against {c}: {int(((e < pct(o, c).abs()) & (o.lead_days > 0))[k].sum())}/{int(k.sum())}, miss {e[k].mean():.2f}% v {pct(o, c).abs()[k].mean():.2f}%')

print('\n2. Seen quarters. Frozen set 2025Q3, 2026Q1-Q3; the scout\'s year-to-date view of the Q3 2026 release could also expose 2025Q1-Q2:')
alt = S.SEEN + ['2025Q1', '2025Q2']
print('  outside, not seen (wider set):', views(d, 'form', H1, alt)['outside, not seen'])
print('  per seen quarter (form %, S_last %):', [(r.quarter, round((r.form - r.actual)/r.actual*100, 1), round((r.S_last - r.actual)/r.actual*100, 1)) for r in d[d.quarter.isin(alt)].itertuples()])

print('\n3. Per quarter, outside 2020-23 (margin = S_last miss - form miss, points)')
t = o.copy(); t['form%'] = pct(t, 'form').round(1); t[H1 + '%'] = pct(t, H1).round(1); t['margin'] = (pct(t, H1).abs() - pct(t, 'form').abs()).round(2)
t['seen'] = t.quarter.isin(S.SEEN)
print(t[['quarter', 'lead_days', 'form%', H1 + '%', 'margin', 'seen']].to_string(index=False))

print('\n4. Side views (cannot decide)')
Rt = R0.copy(); Rt['core'] = Rt.R; Rt['M'] = Rt.nii
show('4a. Total revenue and other income, M = total NII (the basis of the first run, before the corrections):', run(Rt))
Cl = pd.read_csv(H/'extraction'/'combined_lines.csv')
ext = pd.concat([pd.read_csv(H/f'extraction/reports_A{i}.csv') for i in (1, 2, 3)]).drop_duplicates(['file', 'column'])
cum = ext[ext.column == 'cum'].drop_duplicates(['year', 'period']).set_index(['year', 'period'])
fix = pd.read_csv(H/'extraction'/'corrections.csv')
Cc = {(r.year, r.period): r.value for r in fix[fix.field == 'nii_corporate_funds'].itertuples()}
def quarterly(cumvals):
    rows, order = {}, ['Q1', 'H1', '9M', 'FY']
    for (y, p), v in cumvals.items():
        i = order.index(p)
        if i == 0: rows[f'{y}Q1'] = v
        elif (y, order[i-1]) in cumvals: rows[f'{y}Q{i+1}'] = v - cumvals[(y, order[i-1])]
    return rows
nii_c = {k: v for k, v in cum.nii_total.dropna().items()}
for r in Cl.itertuples(): nii_c.setdefault((r.year, r.period), r.investment_and_sundry_income)
nq = quarterly(nii_c)
Rc = R0.copy(); Rc['core'] = Rc.R; Rc['M'] = [nq.get(q, np.nan) for q in Rc.quarter]
show('4b. Total basis, M = total NII where printed, else the combined investment-and-sundry line (sundry is a few HK$m):', run(Rc))
Ccum = {k: v for k, v in cum.nii_corporate_funds.dropna().items()}; Ccum.update(Cc)
mm = {k: nii_c[k] - Ccum[k] for k in nii_c if k in Ccum}
mq = quarterly(mm)
Rm = R0.copy(); Rm['M'] = [m if pd.notna(m) else mq.get(q, np.nan) for q, m in zip(Rm.quarter, Rm.M)]
show('4c. Core basis, M = Margin + Clearing House Funds NII where printed, else (total NII or combined line) - Corporate Funds NII:', run(Rm))

print('\n5. By era (official)')
for a, b in (('2010Q1', '2015Q4'), ('2016Q1', '2019Q4'), ('2020Q1', '2023Q4'), ('2024Q1', '2026Q4')):
    y = d[(d.quarter >= a) & (d.quarter <= b)].dropna(subset=['form'])
    if len(y): s = S.score(y, 'form', H1); print(f'  {a}-{b}: {s["wins"]}/{s["of"]}, miss {s["miss"]}% v {s["hard_miss"]}%')
    else: print(f'  {a}-{b}: no scored quarters')

print('\n6. Cash turnover against the fee lines A (quarter-on-quarter change, %), all quarters from 2010')
x = d.merge(R0[['quarter', 'A']], on='quarter'); x['dA'] = (x.A/x.A.shift(1) - 1)*100; x['dT'] = (x['T']/x.T_prev - 1)*100
x = x[x.quarter.shift(1).notna()].dropna(subset=['dA', 'dT'])
print(f'  correlation {np.corrcoef(x.dT, x.dA)[0, 1]:.2f}, slope {np.polyfit(x.dT, x.dA, 1)[0]:.2f} (1.0 = one-for-one), n={len(x)} (consecutive quarters only where both exist)')

print('\n7. Lead (results date - forecast date, assumed forecast date = quarter end + 3 days), scored quarters: min',
      int(d[d.form.notna()].lead_days.min()), 'median', int(d[d.form.notna()].lead_days.median()))
