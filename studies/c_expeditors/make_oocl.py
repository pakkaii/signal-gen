"""OOIL notices -> data/oocl.csv (local only): boxes and revenue (US$ thousand) for all services and for the two long routes out of Asia (Trans-Pacific + Asia/Europe).
Reads the notices already saved by studies/c_cosco plus three of early 2013. Checks: lanes add up to the total; year-ago columns against the notice of a year before."""
import csv, pathlib, re, sys, pypdfium2
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; C = H.parent / 'c_cosco'
NQ = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4}; LANES = ('Trans-Pacific', 'Asia / Europe', 'Trans-Atlantic', 'Intra-Asia')
D = {}; bad = []
def nums(l): return [int(x.replace(',', '')) for x in re.findall(r'(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d.%])', l)]
def take(q, text, date, time):
    A = [l.strip() for l in text.split('\n') if re.match(r'\s*(Trans-Pacific|Asia / Europe|Trans-Atlantic|Intra-Asia / Austral|TOTAL ALL SERVICES)', l) and len(nums(l)) >= 2]
    if len(A) not in (5, 10): bad.append((q, 'rows', len(A))); return
    side = len(A) == 5; R = {'quarter': q, 'date': date, 'time_hk': time}; Y = {}
    for name, L, o in (('teu', A[:5], 0), ('rev', A[-5:], 2 if side else 0)):
        for c, out in ((0, R), (1, Y)):
            v = [nums(l)[o + c] for l in L]
            if abs(sum(v[:4]) - v[4]) > 3: bad.append((q, name, 'lanes do not add up', c, sum(v[:4]), v[4]))
            out[name] = v[4]; out[name + '_long'] = v[0] + v[1]
    D[q] = (R, Y)
for r in csv.DictReader(open(C / 'documents.csv', encoding='utf-8')):
    if r['kind'] != 'ooil' or 'larification' in r['title'].lower(): continue
    m = re.search(r'(first|second|third|fourth)\s+quarter\s+ended\s+\d+\w*\s+\w+\s+(20\d\d)', r['title'], re.I); q = f'{m[2]}Q{NQ[m[1].lower()]}'
    p = C / 'data/txt' / f"ooil_{pathlib.Path(r['file']).stem}.txt"; t = p.read_text(encoding='utf-8') if p.exists() else ''
    if 'TOTAL ALL SERVICES' not in t: t = '\n'.join(x.get_textpage().get_text_range() for x in pypdfium2.PdfDocument(C / 'data' / r['file']))
    take(q, t, r['date'], r['time_hk'])
for q, d, tm in (('2012Q4', '2013-01-22', '07:38'), ('2013Q1', '2013-04-26', '16:26')):
    take(q, '\n'.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(H / f'data/oocl/{q}.pdf')), d, tm)
# April to June 2013: the text layer swaps the two year columns (the paper's own text says volumes fell 2.6% and revenue 9.8% to 1,407.3 million), typed from the notice
R = {'quarter': '2013Q2', 'date': '2013-07-19', 'time_hk': '16:19', 'teu': 1307084, 'rev': 1407314}; t = '\n'.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(H / 'data/oocl/2013Q2.pdf'))
A = [nums(l) for l in t.split('\n') if re.match(r'\s*(Trans-Pacific|Asia / Europe)', l) and len(nums(l)) == 4]
R['teu_long'] = A[0][0] + A[1][0]; R['rev_long'] = A[2][0] + A[3][0]; D['2013Q2'] = (R, {'teu': 1342621, 'rev': 1560330, 'teu_long': A[0][1] + A[1][1], 'rev_long': A[2][1] + A[3][1]})
OUT = {q: r for q, (r, y) in D.items()}
for q, (r, y) in D.items():
    p = f'{int(q[:4]) - 1}{q[4:]}'
    if p in OUT:
        for k in y:
            if OUT[p].get(k) != y[k]: print('year-ago column differs', p, k, OUT[p].get(k), '->', y[k])
for q in ('2012Q4', '2013Q1', '2013Q2', '2013Q3'):      # year-ago columns give the first quarters
    p = f'{int(q[:4]) - 1}{q[4:]}'
    if p not in OUT: OUT[p] = {'quarter': p, 'date': 'year-ago column of ' + q, 'time_hk': '', **D[q][1]}
c = {r['quarter']: r for r in csv.DictReader(open(C / 'ooil_quarters.csv'))}
print('agrees with c_cosco table:', all(int(c[q]['rev']) == OUT[q]['rev'] and int(c[q]['teu']) == OUT[q]['teu'] for q in c), len(c))
print(len(OUT), 'quarters', min(OUT), max(OUT), 'problems:', bad)
with open(H / 'data/oocl.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, ['quarter', 'date', 'time_hk', 'teu', 'rev', 'teu_long', 'rev_long']); w.writeheader(); w.writerows(OUT[q] for q in sorted(OUT))
