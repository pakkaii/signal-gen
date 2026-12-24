"""Text lines and chart numbers of a notice, by page. words.py QUARTER [page]"""
import sys, pdfplumber
pdf = pdfplumber.open(f'data/measures/{sys.argv[1]}.bin')
for i, pg in enumerate(pdf.pages, 1):
    if len(sys.argv) > 2 and i != int(sys.argv[2]): continue
    print('--- page', i, pg.width, pg.height)
    for l in pg.extract_text_lines(): print(f"{l['x0']:5.0f} {l['top']:5.0f} {l['text'][:200]}")
