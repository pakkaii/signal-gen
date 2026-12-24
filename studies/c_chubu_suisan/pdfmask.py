"""Print a PDF's text with every digit masked. pdfmask.py FILE [first page] [last page]"""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding='utf-8')
a = int(sys.argv[2]) if len(sys.argv) > 2 else 1; b = int(sys.argv[3]) if len(sys.argv) > 3 else a
with pdfplumber.open(sys.argv[1]) as d:
    print('pages', len(d.pages))
    for p in d.pages[a - 1:b]: print(re.sub(r'[0-9０-９]', '#', p.extract_text(layout=True) or '(no text)'))
