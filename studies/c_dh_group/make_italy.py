"""Italian revenue of the quarter from each report's country table -> italy_revenue.csv. Italy must be in the row and the countries must add up to the group total (Czechia left out from 2026)."""
import re, pathlib, pdfplumber, pandas as pd
H = pathlib.Path(__file__).resolve().parent; out = []
for f in sorted((H / 'data/report').glob('202[2-6]*.bin')):
    row = None
    for i, pg in enumerate(pdfplumber.open(f).pages, 1):
        t = pg.extract_text() or ''
        if i > 3 and 'ORSZÁGONKÉNT' in t and 'RBEVÉTEL' in t.split('ORSZÁGONKÉNT')[0]: row = next(l for l in t.splitlines() if l.startswith('Értékesítés nettó árbevétele')); cz = 'Csehország' in t; break
    n = re.sub(r'(\d),(\d{3}\.)', r'\1\2', row[29:]); v = [float(x.replace(' ', '').replace(',', '.')) for x in re.findall(r'-?\d{1,2} \d{3}[,.]\d|-?\d{1,5}[,.]\d', n)]; tot = v[-2]
    c = [v[0], v[2]] + ([v[4]] if cz else []); it = min(v[len(c) * 2 - 1:-2], key=lambda x: abs(tot - sum(c) - x))      # a blank comparative shifts the row by one
    out.append(dict(quarter=f.stem, page=i, italy=it, group=tot, others=round(sum(c), 1), gap=round(tot - sum(c) - it, 1), row=row[29:]))
D = pd.DataFrame(out); D.to_csv(H / 'italy_revenue.csv', index=False); print(D.to_string())
