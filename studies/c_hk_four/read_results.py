"""Revenue lines in every results document, by position on the page -> data/revenue_lines.csv (all candidate rows; the choice is made in make_revenue.py and checked by eye)."""
import json, logging, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent
def lines(page, tol=3.0):
    L = []
    for w in sorted(page.extract_words(x_tolerance=1.5, y_tolerance=2), key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= tol: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [' '.join(w['text'] for w in sorted(g, key=lambda w: w['x0'])) for y, g in L]
R = r'^\W*(I\.|1\.|\(1\)|Including:)?\s*(Total |Group |Consolidated )?(operating revenue|sales revenue|revenue|turnover|operating income|operating revenues|revenue from operations|operating total revenue)s?\b'
def txt(f): return H / 'data/txt' / (f.replace('/', '_')[:-4] + '.txt')
def convert(f):
    logging.disable(logging.WARNING)
    with pdfplumber.open(H / 'data' / f) as d: T = [lines(x) for x in d.pages]
    txt(f).write_text('\n'.join(f'#### page {i + 1}\n' + '\n'.join(t) for i, t in enumerate(T)), encoding='utf-8')
def scan(f):
    out = []; pg = 0
    for l in txt(f).read_text(encoding='utf-8').split('\n'):
        if l.startswith('#### page '): pg = int(l[10:]); continue
        if re.match(R, l, re.I) and [x for x in re.findall(r'\(?-?\d[\d,]*\.?\d*\)?%?', re.sub(R, '', l, flags=re.I)) if len(re.sub(r'\D', '', x)) >= 4]: out.append([f, pg, l[:160]])
    return out
if __name__ == '__main__':
    logging.disable(logging.WARNING)
    (H / 'data/txt').mkdir(exist_ok=True); I = [x['file'] for x in json.load(open(H / 'data/index.json', encoding='utf-8')) if x['kind'] in ('results', 'alerts') and (H / 'data' / x['file']).exists()]
    todo = sorted((f for f in I if not txt(f).exists()), key=lambda f: (H / 'data' / f).stat().st_size)
    with ProcessPoolExecutor(6) as ex: list(ex.map(convert, todo))
    O = [r for f in I for r in scan(f)]; pd.DataFrame(O, columns=['file', 'page', 'line']).to_csv(H / 'data/revenue_lines.csv', index=False); print(len(todo), 'converted;', len(I), 'documents scanned')
