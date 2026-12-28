import sys,pdfplumber,glob,re
for f in sys.argv[1:]:
    p=pdfplumber.open(f"data/reports/{f}.pdf")
    for i,pg in enumerate(p.pages):
        t=pg.extract_text() or ''
        if re.search('stimated completion',t): print(f,i+1,'rects',len(pg.rects),'curves',len(pg.curves),'lines',len(pg.lines),'img',len(pg.images),round(pg.width),round(pg.height),flush=True)
