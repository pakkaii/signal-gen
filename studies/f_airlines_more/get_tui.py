"""TUI results releases (quarterly, FY19 to FY26) from its own site; robots file allows pages and /api/download."""
import re, csv, html, urllib.parse, net
D=net.DATA; s=open(D/'tui/sitemap.xml',encoding='utf-8').read(); B='https://www.tuigroup.com/en/investors/financial-news/'
L=sorted({x for x in re.findall('<loc>([^<]+)',s) if x.startswith(B) and re.search(r'fy\d\d-(q\d|h1|results|full)|20(18|19|2\d)-\d\d-\d\d-fy\d\d.*results|best-ever-q3|q2-delivering',x) and 'voting' not in x}); R=[]
for u in L:
    n=u.rsplit('/',1)[1][:60]; st,h,b=net.fetch(u,D/f'tui/{n}.html'); t=b.decode('utf-8','replace'); P=[html.unescape(x) for x in dict.fromkeys(re.findall(r'href="(/api/download\?url=[^"]+)"',t))]
    for i,p in enumerate(P[:3]):
        x=net.fetch('https://www.tuigroup.com'+p,D/f'tui/{n}_{i}.pdf'); R.append((n,i,x[0],len(x[2])))
    if not P: R.append((n,'',st,'no file'))
csv.writer(open(D/'tui_index.csv','w',newline='')).writerows(R); print('done',len(R)); [print(*r) for r in R]
