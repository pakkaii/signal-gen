"""Checks after review (score.py, periods.csv and scores.csv are not edited; this script only reads them). Prints only (> checks2_output.txt),
except section F, which writes extraction/slide_spot_checks.csv from notes already in the extraction files.
A the deciding record: TEL's guidance counted as a simple forecast (protocol rule added after the airlines test), with S_avg2y where
  there is no guidance; also the 'win over both' version; B the record without the partly seen quarters 2025Q2-2026Q3; C the hardest
  simple forecast on the protocol's both-views average, and the hindsight pick; D a noise test on the export signal; E the frozen-exemption
  reading (against S_avg2y alone) with 2026Q4 added either way; F slide spot checks."""
import sys, re, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
d = pd.read_csv(H/'periods.csv')
HARD = pd.read_csv(H/'scores.csv').hardest.iloc[0]          # S_avg2y, fixed by score.py
out = lambda x: x[~x.quarter.str[:4].isin(S.COVID)]
M = d[d.view == 'main'].dropna(subset=['form', 'actual']).copy()
L8 = list(M.tail(8).quarter)
SEEN2 = ['2025Q2', '2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3']   # partly seen: H1 FY26 and FY26 totals, Jan-Oct 2026 exports
mp = lambda x, c: ((x[c] - x.actual) / x.actual * 100).abs()
M['g_or_avg'] = M.guidance_implied.where(M.guidance_implied.notna(), M[HARD])   # guidance where it exists, else S_avg2y


def rec(x, bar_col, both=False, form='form'):
    """Wins of the form (all main quarters have a lead) and average misses. both=True: in guided quarters the form must beat
    guidance and S_avg2y; the bar's miss is then the smaller of the two in each quarter."""
    e = mp(x, form)
    if both:
        b = np.minimum(mp(x, HARD), mp(x, 'guidance_implied').fillna(np.inf))
    else:
        b = mp(x, bar_col)
    s = dict(wins=int((e < b).sum()), of=len(x), miss=round(e.mean(), 2), hard_miss=round(b.mean(), 2))
    return s


def show(name, s):
    print(f"   {name:46} {s['wins']}/{s['of']}; miss {s['miss']:.2f}% v {s['hard_miss']:.2f}%; bar {S.bar(s)}")


views = {'outside 2020-23 (2024Q1-2026Q3)': out(M), 'all main quarters (2022Q2-2026Q3)': M, 'last 8 (2024Q4-2026Q3)': M[M.quarter.isin(L8)],
         'outside, before the last 8 (2024Q1-Q3)': out(M[~M.quarter.isin(L8)])}

print(f'Hardest simple forecast fixed by score.py: {HARD}. Last 8: {", ".join(L8)}\n')
print('A. Deciding record: guidance-implied figure where TEL gave one (Jul-Sep and Jan-Mar), S_avg2y elsewhere')
for k, x in views.items(): show(k, rec(x, 'g_or_avg'))
print('   "Win over both" (guided quarters: must beat guidance and S_avg2y; bar miss = the smaller of the two):')
for k, x in views.items(): show(k, rec(x, None, both=True))
g = M.dropna(subset=['guidance_implied'])
show('form v guidance alone, guided main quarters', rec(g, 'guidance_implied'))
print('     guided quarters:', ', '.join(g.quarter))
u = out(M[M.guidance_implied.isna()]); su = rec(u, HARD)
show('unguided quarters outside 2020-23, v S_avg2y', su)
print('     form wins in:', ', '.join(u.quarter[mp(u, 'form') < mp(u, HARD)]), '| losses in:', ', '.join(u.quarter[mp(u, 'form') >= mp(u, HARD)]))
o = out(M); wq = o.quarter[mp(o, 'form') < mp(o, 'g_or_avg')]
print('   outside 2020-23, quarters the form wins on the deciding record:', ', '.join(wq))

print('\nB. Without the partly seen quarters', SEEN2[0], 'to', SEEN2[-1], '(the scout saw H1 FY26 and FY26 net sales and Jan-Oct 2026 exports)')
un = M[~M.quarter.isin(SEEN2)]
show('outside 2020-23, unseen (2024Q1-2025Q1), v S_avg2y', rec(out(un), HARD))
show('last 8, unseen (2024Q4-2025Q1), v S_avg2y', rec(un[un.quarter.isin(L8)], HARD))
show('all main, unseen (2022Q2-2025Q1), v S_avg2y', rec(un, HARD))
show('outside 2020-23, unseen, guidance counted', rec(out(un), 'g_or_avg'))
show('last 8, unseen, guidance counted', rec(un[un.quarter.isin(L8)], 'g_or_avg'))
show('all main, unseen, guidance counted', rec(un, 'g_or_avg'))

print('\nC. Hardest simple forecast: protocol rule "rank before the holdout on both views (all quarters and outside 2020-23), averaged"')
pre = M[~M.quarter.isin(L8)].dropna(subset=S.SIMPLE)
for c in S.SIMPLE:
    a, b = mp(pre, c).mean(), mp(out(pre), c).mean()
    print(f'   {c:10} before the last 8: all {len(pre)} quarters {a:.2f}%, outside 2020-23 ({len(out(pre))}) {b:.2f}%, average {(a + b) / 2:.2f}%')
hs = min(S.SIMPLE, key=lambda c: mp(out(M), c).mean())
show(f'hindsight pick outside 2020-23 = {hs}: form v {hs}', rec(out(M), hs))

print('\nD. Noise test: X_q x (1+e) and X_(q-4) x (1-e) (form x (1+e)/(1-e)), and the reverse; outside 2020-23')
for e in (0.01, 0.02, 0.03):
    for sgn, lab in ((1, 'up'), (-1, 'down')):
        x = out(M).copy(); x['fn'] = x.form * (1 + sgn * e) / (1 - sgn * e)
        a, b = rec(x, 'g_or_avg', form='fn'), rec(x, HARD, form='fn')
        print(f'   e={e:.0%} {lab:4}: guidance counted {a["wins"]}/{a["of"]} (miss {a["miss"]:.2f}% v {a["hard_miss"]:.2f}%); '
              f'v S_avg2y {b["wins"]}/{b["of"]} (miss {b["miss"]:.2f}% v {b["hard_miss"]:.2f}%)')

print('\nE. Frozen-exemption reading (S_avg2y alone; side view only), with 2026Q4 (unguided) added as a win or a loss')
so = rec(out(M), HARD)
for lab, w in (('2026Q4 a win', 1), ('2026Q4 a loss', 0)):
    n, k = so['of'] + 1, so['wins'] + w
    print(f'   {lab}: {k}/{n} ({k / n:.0%}); 70% of {n} needs {int(np.ceil(0.7 * n))}')
show('of which before the last 8 (2024Q1-Q3)', rec(views['outside, before the last 8 (2024Q1-Q3)'], HARD))

print('\nF. Slide spot checks: "Cross-check" notes in extraction/tokyo_electron_B.csv against reported.csv (slide in billion yen, one decimal)')
B = pd.read_csv(H/'extraction'/'tokyo_electron_B.csv'); R = pd.read_csv(H/'reported.csv').set_index('quarter')
pat = re.compile(r"Cross-check: 'Financial Summary \(Quarterly\)' slide \(doc (\d+), (https://web\.quartr\.com/m/sources/\S+?)\) prints ([\d.]+) billion yen")
rows = []
for r in B.itertuples():
    m = pat.search(str(r.note))
    if not m: continue
    v = R.loc[r.quarter, 'net_sales_m']; sl = float(m.group(3))
    rows.append(dict(quarter=r.quarter, net_sales_m=int(v), slide_billion_yen=sl, agrees=abs(v / 1000 - sl) < 0.1 + 1e-9,
                     doc_id=m.group(1), slide_link=m.group(2), source='extraction/tokyo_electron_B.csv note'))
sc = pd.DataFrame(rows); sc.to_csv(H/'extraction'/'slide_spot_checks.csv', index=False)
print(f'   {len(sc)} quarters with a slide cross-check; agree within 0.1 billion yen: {int(sc.agrees.sum())}')
print('  ', ', '.join(sc.quarter))

print('\nG. Count of TEL quarters in reported.csv (for the Data line in results.md)')
docs = R.doc_id.astype(str).str.split(';').explode().str.strip()
print(f'   {len(R)} quarters ({R.index.min()} to {R.index.max()}) from {docs.nunique()} Quartr documents')
