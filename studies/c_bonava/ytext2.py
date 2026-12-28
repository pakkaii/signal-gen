import sys,pdfplumber,re
for a in sys.argv[1:]:
    f,pn=a.split(",")
    with pdfplumber.open(f"data/reports/{f}.pdf") as p:
        pg=p.pages[int(pn)-1]; print(f,pn,pg.width,pg.height,"rects",len(pg.rects),"curves",len(pg.curves),"img",len(pg.images))
        for w in pg.extract_words():
            if re.fullmatch('Later|Investors?|Consumers?|Sold|Estimated|Starts|Germany|Baltics|Q\\d-\\d\\d',w['text']): print("  ",w['text'],round(w['x0']),round(w['top']),end=";")
        print()
