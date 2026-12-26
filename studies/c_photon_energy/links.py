import re,html,sys
sys.stdout.reconfigure(encoding="utf-8")
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
seen=set()
for h,x in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',t,re.S):
    x=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))).strip()
    if (h,x) in seen: continue
    seen.add((h,x))
    if len(sys.argv)<3 or re.search(sys.argv[2],h+x,re.I): print(h,'|',x[:90])
