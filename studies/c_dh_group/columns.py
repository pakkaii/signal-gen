"""Every column of the two charts of every notice -> data/columns.csv: notice, chart, column quarter, printed total, parts top to bottom, gap between total and sum."""
import re, pathlib, sys
import numpy as np, pandas as pd
import charts
H = pathlib.Path(__file__).resolve().parent; out = []
def val(t):      # 2.481 / 5,218 / 34 428 are thousands; 393,5 is a decimal
    t = t.strip('.,'); m = re.fullmatch(r'(\d{1,2})[.,](\d{3})', t)
    return float(m.group(1) + m.group(2)) if m else float(t.replace(',', '.'))
for f in sorted((H / 'data/measures').glob('*.bin')):
    p = pd.Period(f.stem, freq='Q')
    for c, key in [('loans', 'Közvetített hitelállomány alakulása'), ('net', 'Teljes hálózatra jutó')]:
        best = None
        for i, pg, n, lab in charts.chart(f.stem, key):
            lab = sorted(lab, key=lambda w: w['top']); rows = {}
            for w in lab: rows.setdefault(next((k for k in rows if abs(k - w['top']) < 4), w['top']), []).append(w)
            rows = {k: v for k, v in rows.items() if len(v) >= 5}
            if rows: k = min(rows); best = (i, pg, n, sorted(rows[k], key=lambda w: w['x0'])[:5], k); break
        if best is None: out.append(dict(notice=str(p), chart=c, note='no labels found')); continue
        i, pg, n, L, base = best; X = [(w['x0'] + w['x1']) / 2 for w in L]; step = np.diff(X).mean()
        num = [w for w in n if re.fullmatch(r'\d[\d.,]*', w['text']) and w['top'] < base - 3 and w['x0'] > X[0] - step * .42 and w['x1'] < X[-1] + step * .45]
        for j, x in enumerate(X):
            col = sorted([w for w in num if abs((w['x0'] + w['x1']) / 2 - x) < step * .45], key=lambda w: w['top']); v = [val(w['text']) for w in col]
            out.append(dict(notice=str(p), chart=c, page=i, column=str(p - 4 + j), label=L[j]['text'], total=v[0] if v else None, parts=' '.join(f'{a:g}' for a in v[1:]), gap=round(v[0] - sum(v[1:]), 2) if v else None))
D = pd.DataFrame(out); D.to_csv(H / 'data/columns.csv', index=False); print(len(D)); bad = D[D.gap.isna() | (D.gap.abs() > np.where(D.total.fillna(0) > 1000, 3, .35))]; print(bad.to_string())
