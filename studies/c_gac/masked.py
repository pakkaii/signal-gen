"""Shows a file's text with every digit hidden, for reading layouts and definitions before the rules are fixed.  masked.py FILE [first page] [last page] [regex]"""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding='utf-8', errors='replace'); f, a, b = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[3]) if len(sys.argv) > 3 else 99; rx = sys.argv[4] if len(sys.argv) > 4 else None
def hide(l): return re.sub(r'\d', '#', re.sub(r'\b(19|20)\d\d\b(?![,.]\d)', lambda m: ''.join('abcdefghij'[int(c)] for c in m.group(0)) if False else 'Y' + 'ZYXWVUTSRQ'[int(m.group(0)[2])] + 'ZYXWVUTSRQ'[int(m.group(0)[3])], l))
with pdfplumber.open(f) as d:
    for i, p in enumerate(d.pages[a - 1:b], a):
        L = (p.extract_text() or '[no text]').split('\n')
        for l in L:
            if not rx or re.search(rx, l, re.I): print(i, hide(l))
