import re,sys,html,urllib.parse as u
sys.stdout.reconfigure(encoding="utf-8")
t=html.unescape(open(sys.argv[1],encoding="utf-8",errors="replace").read())
s=[]
for h in re.findall(r'href=["\']([^"\']+)["\']',t):
    if "redirect=" in h: h=u.unquote(h.split("redirect=")[1])
    if re.search(r"\.(xlsx?|pdf|zip)",h,re.I) and h not in s: s.append(h)
print(len(s)); print("\n".join(s))
