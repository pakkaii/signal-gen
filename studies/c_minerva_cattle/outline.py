"""Text and link outline of a saved page (names of months and years only)"""
import html,re,sys,pathlib
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
t=pathlib.Path(sys.argv[1]).read_bytes().decode("utf-8","replace")
i=t.find("main-content",t.find("Informes Mensuales")); t=re.sub(r"(?s)<(script|style|svg).*?</\1>"," ",t)
t=re.sub(r'(?is)<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>',lambda m:" [["+("D:"+m[1].split("/d/")[1][:6] if "/d/" in m[1] else m[1][:60])+"]] ",t)
t=re.sub(r"<[^>]+>","\n",t); L=[" ".join(html.unescape(x).split()) for x in t.split("\n")]
print(" ".join(x for x in L if x))
