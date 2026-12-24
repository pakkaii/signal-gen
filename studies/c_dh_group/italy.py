"""Revenue by country in each report from 2022 (first country table = the quarter): prints the row so Italy's figure can be read and summed."""
import sys, re, pdfplumber
for q in sys.argv[1:]:
    pdf = pdfplumber.open(f'data/report/{q}.bin')
    for i, pg in enumerate(pdf.pages, 1):
        t = pg.extract_text() or ''
        if i < 4 or 'ORSZÁGONKÉNT' not in t or 'RBEVÉTEL' not in t.split('ORSZÁGONKÉNT')[0]: continue
        L = pg.extract_text_lines(); a = next(k for k, l in enumerate(L) if 'ORSZÁGONKÉNT' in l['text']); print(f'## {q} p{i}'); print('\n'.join(l['text'][:170] for l in L[a:a + 9])); break
    else: print('##', q, 'NOT FOUND')
