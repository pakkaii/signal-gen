import re,sys,html
sys.stdout.reconfigure(encoding="utf-8")
b=open(sys.argv[1],encoding="utf8",errors="replace").read()
for h,t in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',b,re.S):
    t=" ".join(re.sub("<[^>]+>"," ",html.unescape(t)).split())
    if len(sys.argv)<3 or re.search(sys.argv[2],h+" "+t,re.I): print(h,"|",t[:120])
