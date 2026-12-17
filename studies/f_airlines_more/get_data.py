"""Norwegian (press releases and traffic reports) and Icelandair (traffic data PDFs), 2019-12 onward. One request every 7 s per host. Files already on disk are kept."""
import re, html, threading, csv, net
D=net.DATA
def dec(b): return b.decode('utf-8','replace')
def nor():
    L={}
    for k in range(1,16):
        s,h,b=net.fetch(f'https://media.uk.norwegian.com/tag/traffic-figures?tags_tab=stories&page={k}',D/f'nor/list{k}.html',refresh=(k==2)); 
        if s!=200: print('nor list',k,s); break
        new=[x for x in dict.fromkeys(re.findall(r'pressreleases/([a-z0-9-]+-\d+)"',dec(b))) if x not in L]
        if not new: break
        for x in new: L[x]=1
    print('norwegian releases',len(L)); R=[]
    for x in L:
        s,h,b=net.fetch('https://media.uk.norwegian.com/pressreleases/'+x,D/f'nor/{x.rsplit("-",1)[1]}.html'); u=dec(b); d=re.search(r'(\d{1,2} \w+ 20\d\d) \d\d:\d\d',html.unescape(re.sub('<[^>]+>','|',u)))
        p=[a for a in dict.fromkeys(re.findall(r'https://mnd-assets\.mynewsdesk\.com/image/upload/f_pdf,fl_attachment/\w+',u))]+[a for a in dict.fromkeys(re.findall(r'https://media\.uk\.norwegian\.com/documents/[^"]*traffic[^"]*',u))]
        a=[q for q in p if 'mnd-assets' in q][:1]; st=''
        if a: st=net.fetch(a[0],D/f'nor/{x.rsplit("-",1)[1]}.pdf')[0]
        R.append((x,d and d[1],s,a[0] if a else '',st)); 
        if d and int(d[1][-4:])<2019: break
    csv.writer(open(D/'nor_index.csv','w',newline='',encoding='utf-8')).writerows([('slug','date','status','pdf','pdf_status')]+R); print('norwegian done',len(R))
def ice():
    P={}
    for off in range(0,400,20):
        s,h,b=net.fetch(f'https://mfn.se/a/icelandair-group?limit=20&offset={off}',D/f'ice/list_{off}.html'); u=dec(b)
        if s!=200: print('ice list',off,s); break
        f=[x for x in dict.fromkeys(re.findall(r'https://storage\.mfn\.se/[^"\s]+\.(?:pdf|xlsx)',u)) if re.search('traffic',x)]
        if not re.search(r'/a/icelandair-group/',u): break
        for x in f: P[x]=off
    print('icelandair files',len(P)); R=[]
    for x in P: g=x.split('/')[3][:8]+'_'+x.split('/')[-1]; R.append((x,g,net.fetch(x,D/'ice'/g)[0]))
    csv.writer(open(D/'ice_index.csv','w',newline='',encoding='utf-8')).writerows([('url','file','status')]+R); print('icelandair done',len(R))
T=[threading.Thread(target=f) for f in (nor,ice)]; [t.start() for t in T]; [t.join() for t in T]
