import re,sys,html
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'<(script|style)\b.*?</\1>','',t,flags=re.S)
t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
if len(sys.argv)>2 and sys.argv[2]=='find':
    for m in re.finditer(sys.argv[3],t,flags=re.I): print('...',t[max(0,m.start()-200):m.end()+400])
else:
    a=int(sys.argv[2]) if len(sys.argv)>2 else 0
    print(len(t)); print(t[a:a+(int(sys.argv[3]) if len(sys.argv)>3 else 6000)])
