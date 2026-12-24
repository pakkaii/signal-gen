"""Revenue rows of the notes' results tables, for reading by eye."""
import pathlib, re, sys, pdfplumber
H = pathlib.Path(__file__).resolve().parent
for f in sorted((H / 'data/notes').glob('*.pdf')):
    if len(sys.argv) > 1 and not re.search(sys.argv[1], f.name): continue
    with pdfplumber.open(f) as p: T = [(pg.extract_text() or '') for pg in p.pages]
    (H / 'data/text').mkdir(exist_ok=True); (H / 'data/text' / (f.stem + '.txt')).write_text('\n\f\n'.join(T), encoding='utf-8')
    print('==', f.name, len(T), 'pages', sum(map(len, T)))
    for i, t in enumerate(T):
        L = t.split('\n')
        for j, l in enumerate(L):
            if re.match(r'\s*(Group )?(Revenue|Turnover|Total revenue|Group revenue)\b', l) and len(re.findall(r'\d', l)) > 8: print(f'  p{i+1}', '|'.join(x.strip()[:110] for x in L[max(0, j-3):j]), '\n     >>', l[:170])
