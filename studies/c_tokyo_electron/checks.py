"""Checks on the first run (score.py not edited; its output is in score_first_run.txt). Prints only (> checks_output.txt).
0 the export data: codes captured, unit, one published total; 1 frozen side views; 2 margins: wins within 2 points and how many flips
decide each bar; 3 forecast-date sweep (export detail posted 3, 7, 14 days later); 4 bias by era; 5 ratio drift (sales per yen of
exports); 6 per-quarter table."""
import sys, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
d = pd.read_csv(H/'periods.csv')
HARD = pd.read_csv(H/'scores.csv').hardest.iloc[0]
out = lambda x: x[~x.quarter.str[:4].isin(S.COVID)]
pct = lambda x, c: (x[c] - x.actual) / x.actual * 100
M = d[d.view == 'main']; E = d[d.view == 'acceptance era']
L8 = M.dropna(subset=['form']).tail(8).quarter


def line(x, f='form', need=True):
    s = S.score(x, f, HARD, need); return f"{s['wins']}/{s['of']} miss {s['miss']}% v {s['hard_miss']}%"


print(f'Hardest simple forecast (fixed by score.py): {HARD}\n')
print('0. Export data (data/hs8486_monthly.csv)')
X = pd.read_csv(H/'data'/'hs8486_monthly.csv', dtype={'statInfId': str})
print('   months', X.month.iloc[0], 'to', X.month.iloc[-1], f'({len(X)}); 8486 codes per file:')
print(X.groupby(X.month.str[:4]).agg(codes=('codes', 'first'), n=('n_codes', 'first'), file_updated=('file_updated', 'first')).to_string())
yr = X.assign(y=X.month.str[:4]).groupby('y')[['hs8486_total', 'all_exports']].sum()
yr['hs8486_bn_yen'] = (yr.hs8486_total / 1e6).round(1); yr['all_exports_tn_yen'] = (yr.all_exports / 1e9).round(2)
print(yr[['hs8486_bn_yen', 'all_exports_tn_yen']].to_string())
print('   Unit: the e-Stat customs CSV gives values in thousand yen; read so, all exports come to about 100 trillion yen a year, '
      "Japan's known order of size (2024 about 107 trillion yen, from memory: unverified).")

print('\n1. Frozen side views (shown, never chosen)')
for name, x in (('main: outside 2020-23', out(M)), ('main: all', M), ('main: last 8', M[M.quarter.isin(L8)]), ('acceptance era: all', E), ('acceptance era: outside 2020-23', out(E))):
    print(f'   {name:34} form {line(x)} | (a) 3 months, information only {line(x, "form_3m", False)} | (b) last quarter ratio {line(x, "form_lastq")}')
for c in S.SIMPLE:
    print(f'   simple {c:10} average miss: main outside {S.pm(out(M), c).mean():.2f}%, main last 8 {S.pm(M[M.quarter.isin(L8)], c).mean():.2f}%, '
          f'acceptance era {S.pm(E.dropna(subset=[c]), c).mean():.2f}%')

print(f'\n2. Margins against {HARD} ({HARD} miss - form miss, points; + = form won), closest first')
for name, x in (('main: outside 2020-23', out(M)), ('main: last 8', M[M.quarter.isin(L8)]), ('main: all', M)):
    o = x.dropna(subset=['form']).copy(); o['margin'] = (pct(o, HARD).abs() - pct(o, 'form').abs()).round(2)
    w = int((o.margin > 0).sum()); n = len(o)
    need70 = int(np.ceil(0.7 * n)); need_half = int(np.ceil(0.5 * n))
    print(f'   {name}: {w} of {n} won; within 2 points: {int(((o.margin > 0) & (o.margin < 2)).sum())} wins, {int(((o.margin <= 0) & (o.margin > -2)).sum())} losses')
    print(f'      70% needs {need70}: {"short by " + str(need70 - w) if w < need70 else "met with " + str(w - need70) + " to spare"}; '
          f'half needs {need_half}: {"short by " + str(need_half - w) if w < need_half else "met with " + str(w - need_half) + " to spare"}'
          + ('; 5 of 8 ' + ("short by " + str(5 - w) if w < 5 else "met with " + str(w - 5) + " to spare") if 'last 8' in name else ''))
    print('     ', ', '.join(f'{r.quarter} {r.margin:+.1f}' for r in o.sort_values('margin', key=abs).itertuples()))

print('\n3. Forecast-date sweep: the second month\'s export detail posted later than the end of the quarter (TEL inputs unchanged; '
      'the form uses only year-ago sales, always out long before)')
for k in (0, 3, 7, 14, 30):
    x = d.copy(); x['lead_days'] = x.lead_days - k
    xm = x[x.view == 'main']
    print(f'   +{k:2} days: main outside {line(out(xm))}, last 8 {line(xm[xm.quarter.isin(L8)])}; minimum lead {int(xm.lead_days.min())} days, '
          f'no lead in {int((xm.lead_days <= 0).sum())} of {len(xm)}')

print('\n4. Bias: average signed miss of the form (+ = too high), by era')
for a, b, lab in (('2015Q1', '2019Q4', 'acceptance, 2015-19'), ('2020Q1', '2021Q1', 'acceptance, 2020-21Q1'),
                  ('2022Q2', '2023Q4', 'delivery, 2022-23'), ('2024Q1', '2026Q3', 'delivery, 2024-26')):
    y = d[(d.quarter >= a) & (d.quarter <= b) & (d.view != 'mixed (not scored)')].dropna(subset=['form'])
    e = pct(y, 'form'); h = pct(y, HARD)
    print(f'   {lab:24} form mean {e.mean():+.1f}% (too low in {int((e < 0).sum())} of {len(e)}); {HARD} mean {h.mean():+.1f}%')
y = M[M.quarter.isin(L8)]; e = pct(y, 'form')
print(f'   last 8: form too low in {int((e < 0).sum())} of 8, mean {e.mean():+.1f}%')

print('\n5. Ratio drift: TEL sales per yen of HS 8486 exports in the first two months (sales million yen / exports billion yen... shown as sales / (X/1000))')
r = d[['quarter', 'view', 'actual', 'X_m1m2']].copy(); r['ratio'] = (r.actual / (r.X_m1m2 / 1000)).round(3)
r['vs_q4_%'] = ((r.ratio / r.ratio.shift(4) - 1) * 100).round(1)
print(r[['quarter', 'view', 'ratio', 'vs_q4_%']].to_string(index=False))
print(f"   year-on-year change of the ratio, main view: average absolute {r[r.view == 'main']['vs_q4_%'].abs().mean():.1f}%; "
      f"acceptance era {r[r.view == 'acceptance era']['vs_q4_%'].abs().mean():.1f}%")

print('\n6. Per-quarter table (misses in %, + = too high)')
t = d[['quarter', 'view', 'lead_days', 'actual']].copy()
for c in ['form', 'form_3m', 'form_lastq', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'guidance_implied']:
    t[c] = pct(d, c).round(1)
t['form_won'] = np.where(d.form.notna() & d[HARD].notna(), (pct(d, 'form').abs() < pct(d, HARD).abs()), '')
print(t.to_string(index=False))

print('\n7. The hardest simple forecast in hindsight (protocol: report the other one too; compare on the same quarters)')
for name, x in (('main: outside 2020-23', out(M)), ('main: before the last 8 (2022Q2-2024Q3)', M[~M.quarter.isin(L8)]),
                ('main: outside, before the last 8 (2024Q1-Q3)', out(M[~M.quarter.isin(L8)])), ('main: last 8', M[M.quarter.isin(L8)]),
                ('main: outside, not partly seen', out(M[~M.quarter.isin(S.SEEN)]))):
    s = S.score(x, 'form', HARD)
    print(f'   {name:44} form miss {s["miss"]}%; ' + '; '.join(f'v {c} {w}/{n} (its miss {m}%)' for c, (w, n, m) in s['all'].items()))

print('\n8. Guidance (information only): misses with one decimal; + = above the actual')
for name, x in (('main', M), ('acceptance era', E)):
    g = x.dropna(subset=['guidance_implied']).copy()
    g['form%'] = pct(g, 'form').round(1); g['guidance%'] = pct(g, 'guidance_implied').round(1)
    g['right_side'] = np.sign(g.form - g.guidance_implied) == np.sign(g.actual - g.guidance_implied)
    print(f'   {name}: actual above the implied guidance figure in {int((g.actual > g.guidance_implied).sum())} of {len(g)}; '
          f'form on the right side in {int(g.right_side.sum())}; form beat guidance (smaller miss) in {int((g["form%"].abs() < g["guidance%"].abs()).sum())}')
    print(g[['quarter', 'guidance_source', 'form%', 'guidance%', 'right_side']].to_string(index=False))
