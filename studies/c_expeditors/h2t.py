import re,sys,html
sys.stdout.reconfigure(encoding='utf-8')
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',t); t=re.sub(r'(?i)<(br|/p|/h\d|/li|/div|/tr)[^>]*>','\n',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t))
print(re.sub(r'\s*\n\s*','\n',re.sub(r'[ \t]+',' ',t)))
