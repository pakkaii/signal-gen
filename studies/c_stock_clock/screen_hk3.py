"""Screening: is the good's share of cost printed in other annual reports? Digits hidden where margin, profit or revenue is mentioned."""
import csv,re,sys,pypdfium2
from net import fetch,DATA
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
T=[r for r in csv.reader(open(DATA/'hk/titles.csv',encoding='utf-8')) if 'annual report' in r[2].lower()]
for n,d in (('weiqiao','2012-04'),('weiqiao','2018'),('leoch','2012-04'),('leoch','2018'),('fountain','2018')):
    r=next(x for x in T if x[0]==n and x[1].startswith(d)); s,h,b=fetch('https://www1.hkexnews.hk'+r[3],DATA/f'hk/screen/{n}_{r[1]}_ar.pdf')
    t=re.sub(r'\s+',' ',' '.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(b))); print('\n###',n,r[1],len(t))
    for m in re.finditer(r'(raw materials?|cotton|lead|yarn)[^.]{0,120}?(\d[\d.]*)% of[^.]{0,80}cost|raw materials? (used|consumed|costs?)[^.]{0,60}|cost of inventories (sold|recogni)[^.]{0,80}',t,re.I):
        x=t[max(0,m.start()-40):m.end()+40]
        if re.search('margin|profit|revenue',x,re.I): x=re.sub(r'\d','#',x)
        print(' -',x)
