"""Suzuki: the page 'Breakdown of Consolidated Net Sales' in every results reference -> data/split_ytd.csv (year-to-date, billion yen; tables stay local).
Reads by position on the page and proves each table: parts must add up to the printed totals."""
import csv, pathlib, re
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; O = []; PER = {'1q': 1, '2q': 2, '3q': 3, '': 4}
AREA = r'^(Japan|Overseas|Europe|North America|Asia|\(?Of which India\)?|Other areas|Others?|Total)$'
def lines(page):
    W = page.extract_words(x_tolerance=1.5, y_tolerance=2); L = []
    for w in sorted(W, key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= 3.5: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [(y, sorted(g, key=lambda w: w['x0'])) for y, g in L]
def read(f):
    with pdfplumber.open(f) as d:
        for page in d.pages:
            t = page.extract_text() or ''
            if not re.search('reakdown of Consolidated (Net Sales|Revenue)', t) or 'Japan' not in t: continue
            out = []
            for y, g in lines(page):
                txt = ' '.join(w['text'] for w in g); k = re.search(r'(Japan|Overseas|Europe|North America|Of which India|Asia|Other areas|Others?|Total)\b', txt)
                if not k: continue
                tok = [w['text'].strip('()') for w in g]; am = [float(x.replace(',', '')) for x in tok if re.fullmatch(r'\d[\d,]*\.\d', x)]
                out.append((y, k[1].replace('Other areas', 'Other').replace('Others', 'Other'), am, txt))
            if sum(len(a) >= 2 for _, _, a, _ in out) >= 8: return out
    return []
if __name__ == '__main__':
    for f in sorted((H / 'data/fin').glob('20*_financial_reference*.pdf')):
        m = re.match(r'(\d{4})_financial_reference(?:_(\dq))?\.pdf', f.name)
        r = read(f)
        if not r: print(f.name, 'no table'); continue
        # one block = the lines from a 'Japan' line to the next 'Total' line; the first is cars, the last with a total is the group
        B = []; 
        for y, a, am, txt in r:
            if a == 'Japan': B.append({})
            if B and len(am) >= 2: B[-1].setdefault(a, am[1:3] if f.name == '2021_financial_reference_1q.pdf' else am[:2])   # this one prints 2019, 2020 and 2021 side by side
        B = [b for b in B if 'Total' in b and 'Overseas' in b]
        def chk(b, j): return round(b['Japan'][j] + b['Overseas'][j] - b['Total'][j], 1), round(sum(b[a][j] for a in ('Europe', 'Asia', 'Other')) + b.get('North America', [0, 0])[j] - b['Overseas'][j], 1)
        try: c = [chk(b, j) for b in (B[0], max(B, key=lambda b: b['Total'][1])) for j in (0, 1)]
        except Exception as e: c = 'ERR ' + repr(e) + ' ' + str([list(b) for b in B])[:200]
        good = isinstance(c, list) and all(abs(x) <= 0.3 for t in c for x in t); print(m[1], PER[m[2] or ''], 'ok' if good else c, len(B))
        if not good: continue
        G = max(B, key=lambda b: b['Total'][1])
        for j, side in ((0, 'prior'), (1, 'now')):
            A = B[0]; O.append([m[1], PER[m[2] or ''], side, A['Japan'][j], A['Asia'][j], A['Europe'][j], round(A['Overseas'][j] - A['Asia'][j] - A['Europe'][j], 1), A['Total'][j], G['Total'][j], f.name])
    # FY2015 and FY2016: the reference files print no split, but the results summaries do, in million yen (found by the reviewer; the first runs missed them).
    # Cars = the block with the second largest total; columns: units, amount (last year), units, amount (this year), changes. FY2014: group total only, from the last-year column.
    for f in sorted((H / 'data/fin').glob('201[56]_financial_summary*.pdf')):
        m = re.match(r'(\d{4})_financial_summary(?:_(\dq))?\.pdf', f.name); B = []
        with pdfplumber.open(f) as d:
            for page in d.pages:
                t = page.extract_text() or ''
                if 'Breakdown of Consolidated Net Sales' not in t or 'Overseas' not in t: continue
                for y, g in lines(page):
                    x = ' '.join(w['text'] for w in g).replace('Domestic', 'Japan'); k = re.search(r'\b(Japan|Overseas|Europe|Asia|Total)\b(.*)', x)
                    if not k: continue
                    v = [int(a.replace(',', '')) for a in re.findall(r'(?<![(\d,])\d[\d,]*(?![\d,)])', k[2])]
                    if k[1] == 'Japan': B.append({})
                    if B: B[-1].setdefault(k[1], v)
        B = sorted((b for b in B if 'Total' in b), key=lambda b: max(b['Total'])); G, A = B[-1], {k: (v[1], v[3]) for k, v in B[-2].items()}
        good = all(abs(A['Japan'][j] + A['Overseas'][j] - A['Total'][j]) <= 2 and abs(G['Japan'][j] + G['Overseas'][j] - G['Total'][j]) <= 2 for j in (0, 1)); fy, q = int(m[1]), PER[m[2] or '']; print(fy, q, 'summary', 'ok' if good else 'CHECK')
        for j, side in ((0, 'prior'), (1, 'now')):
            O.append([fy, q, side] + [round(x / 1000, 3) for x in (A['Japan'][j], A['Asia'][j], A['Europe'][j], A['Overseas'][j] - A['Asia'][j] - A['Europe'][j], A['Total'][j], G['Total'][j])] + [f.name])
            if fy == 2015 and j == 0: O.append([2014, q, 'now', '', '', '', '', '', G['Total'][0] / 1000, f.name])
    pd.DataFrame(O, columns='fy q side japan asia europe other_overseas cars_total group_total file'.split()).to_csv(H / 'data/split_ytd.csv', index=False)
