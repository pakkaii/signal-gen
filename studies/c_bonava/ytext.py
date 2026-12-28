import sys,pdfplumber,re
for a in sys.argv[1:]:
    f,pn=a.split(",")
    with pdfplumber.open(f"data/reports/{f}.pdf") as p:
        for w in p.pages[int(pn)-1].extract_text_lines():
            if re.search('stimated completion|diagram|figure ill|Number$|Later|Investor|Consumer',w['text']): print(f,pn,round(w['x0']),round(w['top']),re.sub(r'\d','9',w['text'])[:110])
