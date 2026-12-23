"""Results dates as printed in each results reference -> results_dates.csv"""
import csv, pathlib, re
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; O = []
for f in sorted((H / 'data/fin').glob('20*_financial_reference*.pdf')):
    m = re.match(r'(\d{4})_financial_reference(?:_(\d)q)?\.pdf', f.name); fy, k = int(m[1]), int(m[2] or 4)
    if fy < 2014: continue
    with pdfplumber.open(f) as d: t = ' '.join((p.extract_text() or '') for p in d.pages)
    for a, b in (('Jan', 'January'), ('Feb', 'February'), ('Aug', 'August'), ('Oct', 'October'), ('Nov', 'November')): t = re.sub(rf'\b{a}\. (?=\d)', b + ' ', t)
    lo, hi = {1: (f'{fy}-07-25', f'{fy}-08-31'), 2: (f'{fy}-10-20', f'{fy}-11-30'), 3: (f'{fy+1}-01-20', f'{fy+1}-02-28'), 4: (f'{fy+1}-04-20', f'{fy+1}-06-30')}[k]
    ds = [pd.Timestamp(x) for x in re.findall(r'\b(\d{1,2} (?:January|February|May|August|November|October|June) 20\d\d|(?:January|February|May|August|November|October|June) \d{1,2}, 20\d\d)\b', t)]
    ds = [x for x in ds if pd.Timestamp(lo) <= x <= pd.Timestamp(hi)]
    O.append([str(pd.Period(f'{fy}Q2', 'Q') + k - 1), max(set(ds), key=ds.count).date() if ds else '', f.name])
csv.writer(open(H / 'results_dates.csv', 'w', newline='')).writerows([['quarter', 'date', 'file']] + sorted(O)); print(*[f'{a}:{b}' for a, b, _ in sorted(O)])
