import re,html,sys
sys.stdout.reconfigure(encoding="utf-8")
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'(?s)<(script|style|svg)[^>]*>.*?</\1>',' ',t)
t=html.unescape(re.sub(r'<[^>]+>','\n',t))
t=re.sub(r'[ \t\xa0]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
if len(sys.argv)>2 and sys.argv[2]=='mask': t=re.sub(r'\d','#',t)
print(t)
