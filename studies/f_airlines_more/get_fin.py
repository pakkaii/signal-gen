"""Finnair monthly traffic releases on Cision (its own distributor), 2019-12 onward."""
import re, html, csv, net
D=net.DATA; L={}; empty=0; seen=set()
for k in range(1,90):
    s,h,b=net.fetch(f'https://news.cision.com/finnair?pageIx={k}&firstPageHasOneLessItem=true' if k>1 else 'https://news.cision.com/finnair',D/f'fin/pg{k}.html'); u=b.decode('utf-8','replace')
    r=[x for x in dict.fromkeys(re.findall(r'"https://news\.cision\.com/finnair/r/([^"]+)"',u))]+[x for x in dict.fromkeys(re.findall(r'"/finnair/r/([^"]+)"',u))]
    if s!=200 or not set(r)-seen: print('stop at page',k,s,len(r)); break
    seen|=set(r)
    for x in r:
        if 'traffic' in x: L[x]=1
    y=re.findall(r'(20[12]\d)',' '.join(r)); 
    if any('2019,' in x or '-2019' in x for x in r if 'traffic' in x): break
print(len(seen),'releases,',len(L),'traffic:',list(L)[:3],list(L)[-3:])
R=[]
for x in L:
    f=D/('fin/'+x.rsplit(',',1)[1]+'.html'); s,h,b=net.fetch('https://news.cision.com/finnair/r/'+x,f); R.append((x,f.name,s))
csv.writer(open(D/'fin_index.csv','w',newline='',encoding='utf-8')).writerows([('slug','file','status')]+R); print('done',len(R))
