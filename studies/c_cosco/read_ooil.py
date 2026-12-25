"""OOIL's quarterly updates -> ooil_quarters.csv (one row per notice: OOCL's boxes, loadable capacity change and liner revenue in US$ thousand, for the quarter and as printed for the year-ago quarter).
Checks: trade lanes add up to the total; printed growth reproduced; year-ago column against the notice of a year before."""
import csv, pathlib, re, sys, pypdfium2
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; T = H / 'data/txt'
DOC = {r['file']: r for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')) if r['kind'] == 'ooil'}
NQ = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4}; out, bad = [], []
def nums(l): return [int(x.replace(',', '')) for x in re.findall(r'(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d.%])|(?<![\d.,])0(?![\d.%])', l)]
def pct(l): return [float((a or '+') + b) for a, b in re.findall(r'([+\-–])?\s*(\d+(?:\.\d+)?)\s*%', l.replace('–', '-'))]
def cut(l, name):
    m = list(re.finditer(r'(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d.%])', l)); return l[:m[2].start()] if name == 'teu' else re.sub(r'[\d,].*$', '', l[:m[0].start()]) + ' ' + l[m[2].start():]
for f, r in sorted(DOC.items()):
    if 'larification' in r['title'] or 'CLARIFICATION' in r['title']: continue
    p = T / f"ooil_{pathlib.Path(f).stem}.txt"
    if not p.exists(): print('no text yet', f); continue
    t = p.read_text(encoding='utf-8'); m = re.search(r'(first|second|third|fourth)\s+quarter\s+ended\s+\d+\w*\s+\w+\s+(20\d\d)', r['title'], re.I); q = f'{m[2]}Q{NQ[m[1].lower()]}'
    if 'TOTAL ALL SERVICES' not in t: t = '\n'.join(x.get_textpage().get_text_range() for x in pypdfium2.PdfDocument(H / 'data' / f))     # 2024 on: the table page comes out rotated in the first reader
    A = [l.strip() for l in t.split('\n') if re.match(r'\s*(Trans-Pacific|Asia / Europe|Trans-Atlantic|Intra-Asia / Austral|TOTAL ALL SERVICES)', l) and len(nums(l)) >= 2]; side = len(A) == 5     # first quarter: boxes and revenue side by side
    row = {'quarter': q, 'date': r['date'], 'time_hk': r['time_hk']}
    if len(A) not in (5, 10): bad.append((q, 'rows', len(A))); continue
    for name, L in (('teu', A[:5]), ('rev', A[-5:])):
        if side: L = [cut(l, name) for l in L]
        tot = L[-1]; n = nums(tot); k = len(n)
        if len(L) != 5 or not re.search('total', tot, re.I) or k not in (2, 4): bad.append((q, name, 'layout', L)); continue
        for c in range(k):
            if abs(sum(nums(l)[c] for l in L[:4]) - n[c]) > 3: bad.append((q, name, 'lanes do not add up', c, sum(nums(l)[c] for l in L[:4]), n[c]))
        g = pct(tot)
        for c in range(k // 2):
            if len(g) != k // 2 or abs((n[2 * c] / n[2 * c + 1] - 1) * 100 - g[c]) > .06: bad.append((q, name, 'growth', g, n))
        row[name], row[name + '_yearago'] = n[0], n[1]; row[name + '_ytd'] = n[2] if k == 4 else n[0]
    m = re.search(r'to US\s*Dollars?\s*([\d,]+\.\d)\s*million', re.sub(r'\s+', ' ', t)) or re.search(r'US\s*Dollars?\s*([\d,]+\.\d)', re.sub(r'\s+', ' ', t))
    if not m or abs(float(m[1].replace(',', '')) - row['rev'] / 1e3) > .06: bad.append((q, 'text', m and m[1], row['rev']))
    out.append(row)
by = {r['quarter']: r for r in out}
for q, r in by.items():
    y, k = int(q[:4]), int(q[5])
    for n in ('teu', 'rev'):
        p = by.get(f'{y - 1}Q{k}')
        if p and n in p and n in r and p[n] != r[n + '_yearago']: print('year-ago column changed', q, n, p[n], '->', r[n + '_yearago'])
        if all(f'{y}Q{i}' in by and n in by[f'{y}Q{i}'] for i in range(1, k + 1)) and n in r and (d := r[n + '_ytd'] - sum(by[f'{y}Q{i}'][n] for i in range(1, k + 1))): print('year to date differs from sum of quarters', q, n, d)
print(len(out), 'notices;', 'problems:', *bad, sep='\n')
with open(H / 'ooil_quarters.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, ['quarter', 'date', 'time_hk', 'rev', 'rev_yearago', 'rev_ytd', 'teu', 'teu_yearago', 'teu_ytd']); w.writeheader(); w.writerows(out)
