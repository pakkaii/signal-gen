"""Reads auto-auction sales to external customers (year to date) from the Japanese results reports and saves
segment_external_2013_2016.json. The value in the text and in the segment table must agree.
Needs pypdfium2 (not in the project's .venv; pdftotext cannot read these Japanese fonts):
python -I -X utf8 studies/c_uss/read_ja_segment.py"""
import json
import pathlib
import re

import pypdfium2 as p

R = str(pathlib.Path(__file__).resolve().parent) + "/"
D = R + "data/"
U=dict((l.split()[1],"https://www.ussnet.co.jp"+l.split()[0]) for l in open(D+"list3.txt"))
out={}
for n,u in U.items():
    k=n[10:-4]; d=p.PdfDocument(D+n); txt=[d[i].get_textpage().get_text_range() for i in range(len(d))]
    t=re.sub(r"\s+","","".join(txt))
    m=re.search(r"オートオークション事業は、外部顧客に対する売上高([\d,]+)百万円",t)
    tab=[]
    for i,x in enumerate(txt):
        for y in re.findall(r"外部顧客への売\s*上高\s+([\d,]+)\s",x): tab.append((i+1,y))
    print(k,m and m[1],tab)
    if m and tab and int(m[1].replace(",",""))==int(tab[-1][1].replace(",","")):
        out[k]={"value":int(m[1].replace(",","")),"url":u,"where":"text of the results section and segment table p.%d"%tab[-1][0]}
    else: print("   CHECK",k)
json.dump(out,open(R+"segment_external_2013_2016.json","w"),indent=1,ensure_ascii=False)
