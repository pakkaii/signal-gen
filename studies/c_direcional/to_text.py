"""Turns data/pdf/*.pdf into text (data/txt), page by page, layout kept. No figure is judged here."""
import pathlib, pdfplumber
H = pathlib.Path(__file__).resolve().parent; (H / 'data/txt').mkdir(exist_ok=True)
for f in sorted((H / 'data/pdf').glob('*.pdf')):
    o = H / 'data/txt' / (f.stem + '.txt')
    if o.exists(): continue
    with pdfplumber.open(f) as p: o.write_text('\n'.join(f'##### page {i}\n' + (g.extract_text() or '') for i, g in enumerate(p.pages, 1)), encoding='utf-8')
    print(f.stem, o.stat().st_size)
