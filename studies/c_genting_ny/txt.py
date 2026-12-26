import re,sys,html
sys.stdout.reconfigure(encoding="utf-8")
b=open(sys.argv[1],encoding="utf8",errors="replace").read()
b=re.sub(r"(?s)<(script|style).*?</\1>"," ",b)
t=html.unescape(re.sub("<[^>]+>","\n",b)); L=[" ".join(x.split()) for x in t.split("\n")]; print("\n".join(x for x in L if x))
