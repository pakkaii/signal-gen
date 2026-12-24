"""After the score, nothing here changes it: effect of the unusual quarter, direction, timing, and output totals searched in the results papers."""
import pathlib, re, subprocess, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent
P = pd.read_csv(H / 'periods.csv'); P['out'] = ~P.quarter.str[:4].astype(int).between(2020, 2023); F = ['form', 'last_ratio', 'no_drift', 'totals_only']; S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_parts']
ms = lambda d, c: ((d[c] - d.actual).abs() / d.actual * 100)
def show(name, d):
    m = {s: ms(d, s).mean() for s in S}; h = min(m, key=m.get)
    print(f'{name}: {len(d)} quarters; hardest {h} {m[h]:.2f};', '; '.join(f'{f} {ms(d, f).mean():.2f}, won {(ms(d, f) < ms(d, s)).sum()} v {s}' for f in F for s in dict.fromkeys([h, 'S_growth', 'S_yearago'])))
C = P[P.out]; hit = ['2024Q4', '2025Q1', '2025Q4', '2026Q1']      # the unusual quarter, and the three later quarters whose forecast uses it
show('counted', C); show('without 2024Q4', C[C.quarter != '2024Q4']); show('without 2024Q4 and the three quarters that use it', C[~C.quarter.isin(hit)])
show('2024 on', C[C.quarter >= '2024']); show('2024 on without those four', C[(C.quarter >= '2024') & ~C.quarter.isin(hit)]); show('last 8', P.tail(8))
for c in ('S_last', 'S_yearago'): print('direction against', c, int((np.sign(C.form - C[c]) == np.sign(C.actual - C[c])).sum()), 'of', len(C))
print('lead, counted quarters by quarter of year:', C.groupby(C.quarter.str[-2:]).lead.agg(['min', 'median', 'max']).to_dict('index'))
V = pd.read_csv(H / 'volumes.csv'); bad = []; n = 0
for (m, t), g in V.groupby(['month', 'type']):
    f = H / 'data/results' / f'{m}.pdf'
    if t not in ('total', 'wind', 'coal') or not f.exists() or not g.ytd_mwh.iloc[0]: continue
    tx = subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace'); v = int(g.ytd_mwh.iloc[0]); n += 1
    x = {int(a.replace(',', '')) for a in re.findall(r'\d{1,3}(?:,\d{3})+', tx)}; y = {float(a.replace(',', '')) for a in re.findall(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?', tx)}
    if not any(abs(a - v) <= 2 for a in x) and not any(abs(a - v / 1000) < .6 for a in y): bad.append((m, t, v))
print(n, 'year-to-date outputs searched in the same period\'s results paper; not found:', bad)
