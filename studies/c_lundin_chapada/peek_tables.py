"""Prints the Chapada rows (with their column heads) of each report, read by word position."""
import pdfplumber,re,sys,pathlib
ps=sys.argv[1:] or sorted(p.stem for p in pathlib.Path('data/reports').glob('*.pdf'))
for p in ps:
    with pdfplumber.open(f'data/reports/{p}.pdf') as d:
        print('=====',p)
        for i,pg in enumerate(d.pages[:45]):
            w=pg.extract_words(keep_blank_chars=False,x_tolerance=1.5); rows=[]
            for a in sorted(w,key=lambda a:(a['top']+a['bottom'])/2):
                m=(a['top']+a['bottom'])/2
                if rows and abs(rows[-1][0]-m)<3: rows[-1][1].append(a)
                else: rows.append([m,[a]])
            L=[' '.join(a['text'] for a in sorted(r[1],key=lambda a:a['x0'])) for r in rows]
            t='\n'.join(L)
            if i==0:
                m=re.search(r'prepared as of ([A-Za-z]+ \d+, ?\d{4})',t); print('as of',m and m[1])
            if re.search(r'Sales Volumes by Payable|Revenue Analysis|Production Overview|Outlook|Provisionally Valued|by Mine',t):
                sec=''
                for l in L:
                    if re.match(r'(Copper|Gold|Zinc|Nickel|Lead|Silver|Molyb)[^.]{0,45}$',l) or re.search(r'months ended|by [Mm]ine|^20\d\d 20\d\d|YTD|Year ended|Sales Volumes|Revenue Analysis|Production Overview|Guidance|Provisionally Valued',l) and len(l)<140: sec=l
                    if re.match(r'(Total )?Chapada.*\d',l) and '....' not in l and len(l)<150: print(f'p{i+1} [{sec[:80]}] {l}')
