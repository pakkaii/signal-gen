"""show.py FILE [regex]: lines of a PDF by position on the page (exploration only)"""
import re, sys, logging, pdfplumber
logging.disable(logging.WARNING); sys.stdout.reconfigure(encoding='utf-8')
def lines(page, tol=3.5):
    L = []
    for w in sorted(page.extract_words(x_tolerance=1.5, y_tolerance=2), key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= tol: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [' '.join(w['text'] for w in sorted(g, key=lambda w: w['x0'])) for y, g in L]
if __name__ == '__main__':
    with pdfplumber.open(sys.argv[1]) as d:
        for i, p in enumerate(d.pages):
            for l in lines(p):
                if len(sys.argv) < 3 or re.search(sys.argv[2], l, re.I): print(i + 1, l[:170])
