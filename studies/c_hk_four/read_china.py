"""Air China's and China Eastern's quarter-end notices, by position on the page -> data/china_rows.csv: RPK and cargo traffic by region, year to date (million) and printed yearly change (%).
Each block is proved: domestic + regional + international = total."""
import logging, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from show import lines
HEAD = dict(airchina=dict(rpk=r'2\. ?RPK', cargo=r'3\. ?RFTK'), eastern=dict(rpk=r'(Passenger[- ]kilomet\w+ carried|RPK|Revenue passenger)', cargo=r'(Freight tonne[- ]kilomet\w+ carried|RFTK|Revenue freight)'))
num = lambda s: float(s.replace(',', ''))
def one(a):
    co, f = a; logging.disable(logging.WARNING); O, B = [], []
    with pdfplumber.open(f) as d: L = [l for p in d.pages for l in lines(p)]
    blk = None; got = {}
    for l in L:
        v = [num(x) for x in re.findall(r'(?<![\d.,])-?\d[\d,]*\.\d+(?!\d)', l)]
        b = next((k for k, h in HEAD[co].items() if re.match(h, l, re.I)), None)
        if b and b not in got: blk = b; got[b] = {}; got[b]['Total'] = v; continue
        m = re.match(r'\W*(Domestic|Regional|International)\b', l)
        if m and blk and m[1] not in got[blk]: got[blk][m[1]] = v; continue
        if not m and re.match(r'(\d\. ?[A-Z]|[A-Z]{3})', l): blk = None
    for b in ('rpk', 'cargo'):
        g = got.get(b, {}); n = 5 if co == 'airchina' else None
        ok = len(g) == 4 and all(len(v) >= 4 for v in g.values()) and len({len(v) for v in g.values()}) == 1 and abs(sum(g[k][-2] for k in g if k != 'Total') - g['Total'][-2]) <= .15 + 1e-4 * g['Total'][-2]
        if not ok: B.append((co, f.name[:8], b, g))
        for k, v in g.items():
            if len(v) >= 4: O.append([co, f.name[:8], f.name, b, k, len(v), v[0], v[-2], v[-1], ok])
    return O, B
if __name__ == '__main__':
    A = [(co, f) for co in HEAD for f in sorted((H / f'data/{co}/monthly').glob('*.pdf'))]
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, A))
    d = pd.DataFrame([x for o, _ in R for x in o], columns='company date file block region n month ytd ytd_yoy ok'.split()); d.to_csv(H / 'data/china_rows.csv', index=False); B = [b for _, bb in R for b in bb]
    print(d.groupby('company').date.nunique().to_dict(), 'blocks not proved:', len(B)); [print(b) for b in B[:int(sys.argv[1]) if len(sys.argv) > 1 else 5]]; print(d.groupby(['company', 'n']).size())
