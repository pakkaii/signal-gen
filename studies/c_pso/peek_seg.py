"""Which pages of each report hold the segment note, net sales and sign-off date (digits masked)."""
import re,sys,glob,os
import pypdfium2 as p
for f in sorted(glob.glob('data/rep/*.pdf')):
    d=p.PdfDocument(f); T=[x.get_textpage().get_text_range() for x in d]
    scan=sum(len(t)<100 for t in T)
    seg=[i+1 for i,t in enumerate(T) if re.search(r'segment',t,re.I) and re.search(r'LNG|Petroleum\s+Products',t) and re.search(r'net sales',t,re.I)]
    pl=[i+1 for i,t in enumerate(T) if re.search(r'Inland Freight Equali[sz]ation',t,re.I) and re.search(r'sales tax',t,re.I)]
    print(os.path.basename(f),len(d),'image pages',scan,'segment',seg[:8],'sales build',pl[:6])
