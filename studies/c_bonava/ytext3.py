import sys,pdfplumber,re
for a in sys.argv[1:]:
    f,pn=a.split(",")
    with pdfplumber.open(f"data/reports/{f}.pdf") as p:
        pg=p.pages[int(pn)-1]; ws=pg.extract_words()
        print(f,[(w['text'],round(w['x0']),round(w['top'])) for w in ws if re.fullmatch(r'Later|Investors?|Consumers?|Sold|Estimated|Germany|0|600|700|1,000',w['text'])][:60])
