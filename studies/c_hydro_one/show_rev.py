"""Print the revenue block of each saved results release (company's highlights table) for reading by eye."""
import re, pathlib, pdfplumber, sys
D = pathlib.Path(__file__).resolve().parent / 'data' / 'res'
for f in sorted(D.glob('*.pdf')):
    if len(sys.argv) > 1 and sys.argv[1] not in f.name: continue
    with pdfplumber.open(f) as p:
        n = 0
        for i, g in enumerate(p.pages[:12]):
            L = (g.extract_text() or '').splitlines()
            for j, l in enumerate(L):
                if re.match(r'\s*Revenues?\b.*\d', l) and any(re.match(r'\s*Transmission.*\d{3}', x) for x in L[j:j + 3]) or re.match(r'\s*Revenues?\s*$', l) and any(re.match(r'\s*Transmission\s+\$?\d{3}', x) for x in L[j:j + 3]):
                    print('##', f.name, 'page', i + 1); print('\n'.join(L[max(0, j - 4):j + 6])); n += 1
                    if n >= 2: break
            if n >= 2: break
        if not n: print('##', f.name, 'NONE')
