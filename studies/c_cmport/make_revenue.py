"""Reads the segment table of every results announcement (data/txt) -> revenue.csv: first-printed half-year revenue of the company and its subsidiaries, HK$ million.
July to December = full year less January to June. Also parent.csv from the parent's reports. Checks the comparatives against the first prints."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; D = {r['file']: r for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8'))}
N = lambda s: 0 if s in '—–-' else int(s.replace(',', '')); cum, comp, bra = {}, {}, {}
for f, r in sorted(D.items()):
    if r['kind'] != 'results' or r['date'] < '2010-08' or r['date'] == '2020-04-15': continue            # the audited 2019 paper repeats the unaudited one
    t = (H / 'data/txt' / ('results_' + f.split('/')[1][:-4] + '.txt')).read_text(encoding='utf-8'); y = int(r['date'][:4]); half = r['date'][5:7] in ('08', '09'); y -= not half; page = 0; L = []; b = None
    for l in t.split('\n'):
        if l.startswith('####'): page = int(l.split()[-1]); continue
        m = re.match(r'(?:Company ?and ?)?(?:subsidiaries|Revenue)((?: (?:[\d,]+|[—–])){7,12})$', l)
        if m and len(L) < 2 and ('—' in l or '–' in l): L.append((page, [N(x) for x in m[1].split()]))
        m = re.match(r'Brazil ([\d,]+) ([\d,]+) ', l)
        if m and not b: b = (N(m[1]), N(m[2]))
    assert len(L) == 2, (f, L)
    def cut(v):                                                                                          # -> prd (with Hong Kong), yrd, main, overseas, ports
        k = next(i for i in range(4, 6) if abs(sum(v[:i]) - v[i]) <= 2); c, p = v[:k], v[k]
        if r['date'] < '2013-08': return [c[0] + c[1], c[2], c[3], 0, p]                                  # PRD, Hong Kong, Yangtze, other (all mainland)
        if r['date'] < '2017-08': return [c[0] + c[1], c[2], c[3], c[4], p]                               # PRD, Hong Kong, Yangtze, others, overseas
        return [c[0], c[1], c[2] + c[3], c[4], p]                                                         # PRD, Yangtze, Bohai, others, overseas
    k = (y, half); cum[k] = (cut(L[0][1]), r, L[0][0]); comp[y - 1, half] = (cut(L[1][1]), r); 
    if b: bra[k] = min(bra.get(k, (b[0], r['date'])), (b[0], r['date']), key=lambda x: x[1]); bra.setdefault((y - 1, half), (b[1], r['date']))
for k, (v, r) in comp.items():
    if k in cum and v != cum[k][0]: print('comparative differs', k, 'first print', cum[k][0], 'later', v)
rows = []
for y in range(2010, 2027):
    for h in (1, 2):
        if h == 1: v, r, p = cum[y, True]; b = bra.get((y, True)); bv, bk = b if b else ('', '')
        elif (y, False) in cum:
            f, r, p = cum[y, False]; v = [a - c for a, c in zip(f, cum[y, True][0])]; a, c = bra.get((y, False)), bra.get((y, True)); bv, bk = (a[0] - c[0], max(a[1], c[1])) if a and c else ('', '')
        else: continue
        rows.append([f'{y}-H{h}', *v, bv, bk, r['date'], r['time'], p, r['link']])
with open(H / 'revenue.csv', 'w', newline='', encoding='utf-8') as g: w = csv.writer(g); w.writerow(['half', 'prd', 'yrd', 'main', 'overseas', 'ports', 'brazil', 'brazil_known', 'release_date', 'time_hk', 'page', 'link']); w.writerows(rows)
print(*[r[:9] for r in rows], sep='\n')
