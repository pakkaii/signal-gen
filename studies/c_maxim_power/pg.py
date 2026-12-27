import re,html,sys
s=open(sys.argv[1],encoding='utf8',errors='replace').read()
for m in re.finditer(r'href="([^"]*\.(?:pdf|xlsx?|csv)[^"]*)"[^>]*>(.{0,160}?)</a>',s,re.S): print(m[1],'|',re.sub(r'<[^>]+>|\s+',' ',m[2]).strip())
t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style).*?</\1>','',s))))
i=[m.start() for m in re.finditer(sys.argv[2],t)]
if i: print(t[i[-1] if len(sys.argv)>3 else i[min(3,len(i)-1)]:][:3500])
