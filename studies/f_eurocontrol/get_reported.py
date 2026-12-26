"""Reported figures: new releases since 23 Nov 2026, and Wizz Air notices for Jan 2020 to Sep 2022 (Investegate, allowed by the owner for Wizz Air)."""
import sys, os, re, pathlib
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'f_airlines'))
import net; net.LOG=H/'requests_log.csv'; net.DATA=H/'data'; net.HERE=H
D=H/'data'
def get(u,rel):
    s,h,b=net.fetch(u,D/rel); print(s,len(b),u[-90:],flush=True); return (D/rel) if s==200 else None
get('https://investor.ryanair.com/traffic/','ryanair/traffic_20261216.html')
get('https://corporate.ryanair.com/wp-json/wp/v2/posts?search=guests&per_page=30&_fields=date,slug,title,excerpt','ryanair/posts_20261216.json')
raise SystemExit('Investegate is closed to scripts since 26 December 2026 (new terms); do not run this part again')
base='https://www.investegate.co.uk/company/WIZZ'; seen=set(); mo='january february march april may june july august september october november december'.split()
for n in range(1,22):
    p=get(base+(f'?page={n}' if n>1 else ''),f'investegate/list_{n}.html')
    if not p: break
    h=p.read_text(encoding='utf-8',errors='replace'); old=False
    for u in dict.fromkeys(re.findall(r'href="(https://www\.investegate\.co\.uk/announcement/[^"]+)"',h)):
        s=u.rstrip('/').rsplit('/',2)[1]; m=re.search(r'('+'|'.join(mo)+r')-(20\d\d)',s)
        if not m or not re.search('traffic|passenger|statistic',s) or u in seen: continue
        seen.add(u); y,k=int(m[2]),mo.index(m[1])+1
        if (y,k)<(2020,1): old=True; continue
        if (2022,10)<=(y,k)<=(2026,10): continue
        get(u,f"investegate/wizz_{y}_{m[1]}_{u.rsplit('/',1)[1]}.html")
    if old: break
print('done')
