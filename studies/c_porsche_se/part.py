import pdfplumber,sys,logging,re
logging.disable(30); f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
with pdfplumber.open(f) as d:
    for i in range(a,min(b,len(d.pages))+1):
        t=d.pages[i-1].extract_text() or ''; d.pages[i-1].close()
        for l in t.split('\n'):
            if re.search(sys.argv[4],l): print(i,l[:170])
