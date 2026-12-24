"""Titles and dates of every notice embedded in the company's publications page -> documents.csv. Titles only, no values."""
import re, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; t = (H / 'data/kozzetetelek.html').read_text(encoding='utf-8').replace('\\"', '"')
rows = []
for m in re.finditer(r'\{[^{}]*?"document":"/api/getFile/(\w+)"[^{}]*\}', t):
    g = lambda k: (re.findall(rf'"{k}":"(.*?)"(?=[,}}])', m.group(0)) or [''])[0]
    rows.append(dict(date=g('date'), name=g('name'), file=m.group(1)))
D = pd.DataFrame(rows).drop_duplicates().sort_values(['date', 'name']); D.to_csv(H / 'documents.csv', index=False)
print(len(D), D.file.nunique(), 'of', len(set(re.findall(r'getFile/(\w+)', t))), D.date.min(), D.date.max())
