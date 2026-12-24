"""Reads revenue lines (income statement) and the real-estate balance table from each release's text, with page numbers. Writes parsed.csv for checking."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent
NUM = r'\(?-?\d[\d\.]*(?:,\d+)?\)?(?!%)'
def num(s):
    neg = s.startswith('(') or s.startswith('-'); s = s.strip('()-'); s = s.replace('.', '').replace(',', '.'); return -float(s) if neg else float(s)
def find(pages, pat, ok=lambda v: True, n=3):
    """all lines that match pat followed by at least n numbers: (page, numbers)"""
    out = []
    for i, t in pages:
        for l in t.split('\n'):
            m = re.match(pat, l.strip(), re.I)
            if m:
                v = [num(x) for x in re.findall(NUM + r'(?=\s|$)', l.strip()[m.end():])]
                if len(v) >= n and ok(v): out.append((i, v))
    return out
rows = []
for f in sorted((H / 'data/txt').glob('*_release.txt')):
    q = f.stem[:6]; parts = re.split(r'##### page (\d+)\n', f.read_text(encoding='utf-8')); pages = [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts), 2)]
    r = {'quarter': q}
    big = lambda v: v[0] > 5000 and v[0] == int(v[0])
    for k, pat in dict(re=r'Receita com vendas? de im[óo]veis', sv=r'Receita com presta[çc][ãa]o de servi[çc]os', gross=r'Receita bruta', net=r'Receita operacional l[íi]quida(?! –| -)').items():
        g = find(pages, pat, big)
        if g: r[k], r['py_' + k], r['pq_' + k], r['page_' + k] = g[0][1][0], g[0][1][2], g[0][1][1], g[0][0]
    g = find(pages, r'(Receitas? a (apropriar|incorrer)( de| -|:)? *(Incorpora[çc][ãa]o)?.*?(?=\s\d)|Incorpora[çc][ãa]o|Com vendas? de im[óo]veis)', lambda v: True)
    r['bal'] = ' || '.join(f'p{i}: ' + ' '.join(f'{x:g}' for x in v[:5]) for i, v in g if v[0] > 100)[:400]
    rows.append(r)
C = ['quarter', 're', 'sv', 'gross', 'net', 'pq_net', 'py_net', 'page_net', 'page_re', 'bal']
with open(H / 'data/parsed.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, C, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
for r in rows: print(*[r.get(c, '-') for c in C[:9]], '' if abs(r.get('re', 0) + r.get('sv', 0) - r.get('gross', 1e9)) < 3 else 'SUM?')
