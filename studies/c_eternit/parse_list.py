"""Reads the company's own results list (saved page) into catalogue.csv: year, quarter, row title, link."""
import re,html,csv,sys
sys.stdout.reconfigure(encoding="utf-8")
t=open("data/site/lista.html",encoding="utf-8",errors="replace").read(); out=[]
for m in re.finditer(r'<table[^>]*ano="(\d{4})".*?</table>',t,re.S):
    for r in re.findall(r"<tr>(.*?)</tr>",m[0],re.S):
        ti=re.search(r'tituloCentral">(.*?)</td>',r,re.S)
        if not ti: continue
        ti=re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>","",ti[1]))).strip()
        for q,c in enumerate(re.findall(r"<td>(.*?)</td>",r,re.S),1):
            l=re.search(r'href="(Download[^"]+)"',c)
            if l: out.append([m[1],q,ti,"https://ri.eternit.com.br/"+html.unescape(l[1])])
csv.writer(open("catalogue.csv","w",newline="",encoding="utf-8")).writerows([["year","quarter","row","link"]]+out)
import collections
for k,v in collections.Counter((a,c) for a,_,c,_ in out).items(): print(k,v)
