"""Second pass for Norwegian: follow the list's own 'show more' cursor. 30 s between requests (the site answered 429 at 7 s).
Stops for good after two 429 answers in a row."""
import re, html, csv, time, net
net.GAP['media.uk.norwegian.com']=30
D=net.DATA; dec=lambda b:b.decode('utf-8','replace'); bad=0
def get(u,f):
    global bad
    for k in range(2):
        s,h,b=net.fetch(u,f)
        if s!=429: bad=0; return s,b
        w=next((v for a,v in h.items() if a.lower()=='retry-after'),''); print('429, retry-after',repr(w),flush=True); time.sleep(min(600,int(w)+5) if str(w).isdigit() else 180)
    raise SystemExit('two 429 answers in a row: stopped')
L={}; u='https://media.uk.norwegian.com/tag/traffic-figures?page=1&tags_tab=stories'; f=D/'nor/list1.html'; k=1
while True:
    s,b=get(u,f); h=dec(b); new=[x for x in dict.fromkeys(re.findall(r'pressreleases/([a-z0-9-]+-\d+)"',h)) if x not in L]
    for x in new: L[x]=1
    m=re.search(r'next-page"[^>]*href="([^"]+)"',h); print('list',k,s,len(new),flush=True)
    if s!=200 or not m or not new or k>14: break
    k+=1; u='https://media.uk.norwegian.com'+html.unescape(m[1]); f=D/f'nor/cur{k}.html'
R=[]
for x in L:
    n=x.rsplit('-',1)[1]; s,b=get('https://media.uk.norwegian.com/pressreleases/'+x,D/f'nor/{n}.html'); t=html.unescape(re.sub('<[^>]+>','|',dec(b))); d=re.search(r'(\d{1,2} \w+ 20\d\d) \d\d:\d\d',t)
    a=re.findall(r'https://mnd-assets\.mynewsdesk\.com/image/upload/f_pdf,fl_attachment/\w+',dec(b))[:1]; st=net.fetch(a[0],D/f'nor/{n}.pdf')[0] if a else ''
    R.append((x,d and d[1],s,a[0] if a else '',st)); csv.writer(open(D/'nor_index.csv','w',newline='',encoding='utf-8')).writerows([('slug','date','status','pdf','pdf_status')]+R)
    if d and int(d[1][-4:])<2019: break
print('done',len(R),R[-1][:2])
