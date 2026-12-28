import re,glob,html,sys
sys.stdout.reconfigure(encoding='utf8')
seen={}
for f in sorted(glob.glob('data/web/6ix_list*.html')):
    t=open(f,encoding='utf8').read()
    for u,x in re.findall(r'href="(/news/[^"]+)"[^>]*>(.*?)</a>(?:.{0,300}?)',t,re.S):
        i=t.find(u); m=re.search(r'\d{4}-\d\d-\d\d',re.sub(r'<[^>]+>',' ',t[i+len(u):i+3000]))
        seen[u]=(m.group(0) if m else '?')
for u,d in sorted(seen.items(),key=lambda k:k[1]): 
    if re.search(r'production|sales|operational|guidance|update',u): print(d,u[:200])
print(len(seen),min(seen.values()),max(seen.values()))
