import re,sys,html
sys.stdout.reconfigure(encoding="utf-8")
b=open(sys.argv[1],encoding="utf-8",errors="replace").read()
b=re.sub(r"(?s)<(script|style).*?</\1>","",b); b=re.sub(r"<[^>]+>"," ",b)
print(re.sub(r"\s+"," ",html.unescape(b)))
