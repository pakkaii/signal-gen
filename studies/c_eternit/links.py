"""links.py FILE [pattern]: links and their text in a saved page."""
import re,sys,html
sys.stdout.reconfigure(encoding="utf-8")
t=open(sys.argv[1],encoding="utf-8",errors="replace").read()
for h,x in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',t,re.S):
    s=re.sub(r"\s+"," ",re.sub("<[^>]+>"," ",x)).strip()
    l=html.unescape(h)+" | "+html.unescape(s)
    if len(sys.argv)<3 or re.search(sys.argv[2],l,re.I): print(l[:220])
