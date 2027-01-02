"""List links of a saved page: links.py file [regex]"""
import html,re,sys,pathlib
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
t=pathlib.Path(sys.argv[1]).read_bytes().decode("utf-8","replace")
pat=re.compile(sys.argv[2],re.I) if len(sys.argv)>2 else None
seen=set()
for m in re.finditer(r'<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>',t,re.S|re.I):
    u=html.unescape(m[1]); s=" ".join(re.sub(r"<[^>]+>"," ",html.unescape(m[2])).split())
    k=(u,s)
    if k in seen: continue
    seen.add(k)
    if not pat or pat.search(u+" "+s): print(s[:90],"|",u)
