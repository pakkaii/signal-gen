import sys,re,html
sys.stdout.reconfigure(encoding="utf-8")
import gzip
b=open(sys.argv[1],"rb").read()
b=gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b
s=b.decode("utf-8","replace")
i=s.find('id="content-core"'); i=max(i,0)
s=s[i:]
s=re.sub(r"<(script|style).*?</\1>","",s,flags=re.S)
s=re.sub(r'<a [^>]*href="([^"]+)"[^>]*>',r' [\1] ',s)
s=html.unescape(re.sub(r"<[^>]+>"," ",s))
s=re.sub(r"\s+"," ",s)
print(s[:int(sys.argv[2]) if len(sys.argv)>2 else 6000])
