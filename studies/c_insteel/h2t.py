import sys,re,html
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
s=re.sub(r'(?is)<(script|style|noscript|nav|header|footer).*?</\1>',' ',s)
s=re.sub(r'(?s)<[^>]+>',' ',s); s=html.unescape(s)
print(re.sub(r'\s*\n\s*','\n',re.sub(r'[ \t]+',' ',s))[:int(sys.argv[2]) if len(sys.argv)>2 else 6000])
