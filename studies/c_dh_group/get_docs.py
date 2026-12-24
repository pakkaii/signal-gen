"""Download notices from the company's own site. get_docs.py sample | all. Files keep their id; names.csv maps them. Nothing is read here."""
import sys, re, pathlib
import pandas as pd
import net
H = pathlib.Path(__file__).resolve().parent; D = pd.read_csv(H / 'documents.csv')
def kind(n):
    q = re.search(r'(20\d\d) ?(Q[1-4])', n)
    if not q or 'WOOD' in n: return None, None
    q = q.group(1) + q.group(2); l = n.lower()
    k = 'measures' if 'mérősz' in l else 'annex' if 'melléklet' in l else 'report' if 'jelentés' in l else None
    return k, q
rows = []
for r in D.itertuples():
    k, q = kind(r.name)
    if k == 'measures' and q == '2018Q4' and r.date == '2018-01-10': pass      # listed under 2018-01-10; date to be checked inside the file
    if k: rows.append(dict(kind=k, quarter=q, listed=r.date, file=r.file, name=r.name))
    elif 'Vezetőségi előrejelzés' in r.name or 'Management Guidance' in r.name: rows.append(dict(kind='guidance', quarter=r.name[:4], listed=r.date, file=r.file, name=r.name))
N = pd.DataFrame(rows).sort_values(['kind', 'quarter']); N.to_csv(H / 'names.csv', index=False)
if __name__ == '__main__':
    S = [('measures', q) for q in ['2017Q1', '2018Q4', '2020Q1', '2022Q1', '2022Q2', '2024Q3', '2026Q3']] + [('report', q) for q in ['2017Q4', '2019Q1', '2022Q1', '2022Q2', '2024Q3', '2026Q3']] + [('annex', q) for q in ['2017Q4', '2022Q2', '2026Q3']] + [('guidance', '2018'), ('guidance', '2025')]
    for r in N.itertuples():
        if sys.argv[1] == 'sample' and (r.kind, r.quarter) not in S: continue
        s, h, b = net.fetch('https://api.dh.group/api/getFile/' + r.file, H / 'data' / r.kind / f'{r.quarter}.bin'); print(r.kind, r.quarter, s, len(b), b[:4], flush=True)
        if s in (401, 403, 418, 429): sys.exit('refused: stop')
