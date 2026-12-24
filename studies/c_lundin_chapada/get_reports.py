"""Lundin Mining's quarterly reports (management report and accounts) from its own site, 10 s apart."""
import net,re,sys
st,_,b=net.fetch('https://lundinmining.com/investors/financial-reports/',net.DATA/'reports_index.html')
t=b.decode('utf-8','replace'); L=[]
for m in re.finditer(r'(?s)<a[^>]*href="(/_resources/financials/[^"?]+\.pdf)[^"]*"[^>]*>(.*?)</a>',t):
    L.append((m[1],re.sub(r'\s+',' ',re.sub('<[^>]+>','',m[2])).strip()))
if '--list' in sys.argv:
    for u in L: print(*u,sep=' | ')
    sys.exit()
done=set()
for u,label in L:
    m=re.match(r'(20\d\d) (Q[123]|Annual) MD',label)
    if not m: continue
    p=m[1]+m[2].replace('Annual','Q4')
    if not '2019Q3'<=p<='2026Q3' or p in done: continue
    done.add(p); s,_,b=net.fetch('https://lundinmining.com'+u,net.DATA/'reports'/(p+'.pdf')); print(p,s,len(b),u,flush=True)
    if s in(401,403,429): sys.exit('refused')
