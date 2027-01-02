"""Open saved-list articles by their time stamp: getn.py "10/04/2017 13:38" ... -> data/n_YYYYMMDD_HHMM.html"""
import sys,re,glob; sys.stdout.reconfigure(encoding="utf-8")
from lst import items
from net import fetch,DATA
M={}
for p in glob.glob("data/list*.html"):
    for a in items(p):
        d=re.search(r"\d\d/\d\d/20\d\d \d\d:\d\d",a[3])
        if d: M[d.group()]=a[2]
for k in sys.argv[1:]:
    dd,mm,yy,h,m=re.split(r"[/ :]",k)
    s,_,b=fetch("https://www.hoaphat.com.vn/tin-tuc/"+M[k],DATA/f"n_{yy}{mm}{dd}_{h}{m}.html"); print(k,s,len(b))
