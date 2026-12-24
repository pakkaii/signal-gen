"""Print a report's page headings and matching lines with every digit masked."""
import re,sys,pathlib
import pypdfium2 as pdfium
f=sys.argv[1]; pat=sys.argv[2]
d=pdfium.PdfDocument(f); T=[p.get_textpage().get_text_range() for p in d]; print(f,len(d),[len(t) for t in T])
for i,p in enumerate(T):
    for l in p.splitlines():
        if re.search(pat,l,re.I): print(i+1,re.sub(r'\d','#',l)[:200])
