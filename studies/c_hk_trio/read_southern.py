"""China Southern's monthly notices by position on the page: RPK by region and cargo RTK -> data/southern_rows.csv (month, month YoY, year-to-date, year-to-date YoY).
Each block is proved: domestic + regional + international = total, for the month and the year to date."""
import pathlib, re, sys
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; O = []; BAD = []
def lines(page, tol=3.5):
    L = []
    for w in sorted(page.extract_words(x_tolerance=1.5, y_tolerance=2), key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= tol: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [' '.join(w['text'] for w in sorted(g, key=lambda w: w['x0'])) for y, g in L]
num = lambda s: float(s.replace(',', ''))
for f in sorted((H / 'data/southern/monthly').glob('*.pdf')):
    with pdfplumber.open(f) as d: L = [l for p in d.pages for l in lines(p)]
    blk = None; got = {}
    for l in L:
        if re.match(r'(RPK|RTK|ASK|ATK|Passengers? carried|Cargo and mail carried|Passenger load|Load factor|Overall)', l, re.I) or re.search(r'\((in )?(million|thousand)', l):
            blk = 'rpk' if re.match(r'RPK', l) else 'cargo' if re.match(r'RTK.{0,4}(\(|)?.{0,3}Cargo', l) else None; continue
        m = re.match(r'(Domestic|Regional|International|Total)\b(.*)', l)
        if blk and m:
            v = [num(x) for x in re.findall(r'-?\d[\d,]*\.?\d*', m[2])]; got.setdefault(blk, {}).setdefault(m[1], v)
    for b in ('rpk', 'cargo'):
        g = got.get(b, {}); ok = len(g) == 4 and all(len(v) == 5 for v in g.values()) and all(abs(sum(g[k][j] for k in ('Domestic', 'Regional', 'International')) - g['Total'][j]) <= .05 + 1e-4 * g['Total'][j] for j in (0, 3))
        if not ok: BAD.append((f.name[:8], b, g))
        for k, v in g.items():
            if len(v) == 5: O.append([f.name[:8], f.name, b, k, v[0], v[2], v[3], v[4], ok])
pd.DataFrame(O, columns='date file block region month month_yoy ytd ytd_yoy ok'.split()).to_csv(H / 'data/southern_rows.csv', index=False); print(len(O) // 8, 'notices; not proved:', len(BAD))
for b in BAD[:int(sys.argv[1]) if len(sys.argv) > 1 else 6]: print(b)
