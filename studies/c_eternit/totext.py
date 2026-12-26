import re,sys,html
sys.stdout.reconfigure(encoding="utf-8")
t=open(sys.argv[1],encoding="utf-8",errors="replace").read()
t=re.sub(r"<(script|style).*?</\1>"," ",t,flags=re.S); t=re.sub(r"</(p|div|li|tr|h\d)>|<br\s*/?>","\n",t)
t=html.unescape(re.sub("<[^>]+>"," ",t)); print("\n".join(x for x in (re.sub(r"\s+"," ",l).strip() for l in t.splitlines()) if len(x)>60))
