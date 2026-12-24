"""After the first score, not frozen: the headline total net sales (petroleum + imported gas + others). Forecast = petroleum forecast + last quarter's gas and others; rival = last quarter's total."""
import re, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
ns = {}; exec((H / 'make_revenue.py').read_text(encoding='utf8').split('with open')[0].replace('__file__', repr(str(H / 'x.py'))), ns); Y = ns['Y']
tot, pet = {}, {}
for y, v in Y.items():
    a = b = 0
    for i, r in enumerate(v):
        t = r[3] or 1154298   # full-year 2019 total, 2019 annual report
        q = f'{y-1}Q{i+3}' if i < 2 else f'{y}Q{i-1}'; tot[q] = t - a; pet[q] = r[0] - b; a, b = t, r[0]
T = pd.read_csv(H / 'periods_first.csv'); n = 0; e = []; f = []
for r in T.itertuples():
    l = str(pd.Period(r.quarter, 'Q') - 1); fc = r.form + tot[l] - pet[l]; x, z = abs(fc / tot[r.quarter] - 1) * 100, abs(tot[l] / tot[r.quarter] - 1) * 100
    n += x < z; e.append(x); f.append(z); print(r.quarter, round(tot[r.quarter]), f'forecast {fc:,.0f}  miss {x:.1f}%  last quarter {z:.1f}%')
print(f'won {n}/{len(e)}; average miss {sum(e)/len(e):.2f}% v {sum(f)/len(f):.2f}%')
