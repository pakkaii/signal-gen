"""Rows of the monthly report's operating table by position (pdfplumber). table.py m_2312 [--mask]"""
import sys, re, pathlib, logging, pdfplumber
logging.disable(logging.WARNING)
D = pathlib.Path(__file__).resolve().parent / 'data'
def pages(f):
    with pdfplumber.open(D / 'mor' / (f + '.pdf')) as d:
        for i, p in enumerate(d.pages, 1):
            t = p.extract_text() or ''
            if re.search(r'MONTHS? TO|months\s+to', t, re.I) and re.search(r'generation|contracted|hedg', t, re.I): yield i, p
def rows(p):
    out = []
    for w in sorted(p.extract_words(keep_blank_chars=False, x_tolerance=1.5), key=lambda w: (w['top'] + w['bottom']) / 2):
        c = (w['top'] + w['bottom']) / 2
        if out and abs(out[-1][0] - c) < 3.2: out[-1][1].append((w['x0'], w['text']))
        else: out.append([c, [(w['x0'], w['text'])]])
    return [' '.join(t for _, t in sorted(r)) for _, r in out]
if __name__ == '__main__':
    for f in [a for a in sys.argv[1:] if a[0] != '-']:
        for i, p in pages(f):
            print('==', f, 'page', i)
            for r in rows(p): print(re.sub(r'\d', '#', r)[:170] if '--mask' in sys.argv else r)
