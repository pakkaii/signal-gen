import pdfplumber,sys,unicodedata
sys.stdout.reconfigure(encoding='utf8')
d,k,*ps=sys.argv[1:]
with pdfplumber.open(f'data/og/{d}_{k}.pdf') as f:
    for p in ps: print('==',d,p); print(unicodedata.normalize('NFKC',f.pages[int(p)-1].extract_text() or '')[:1800])
