import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
j=json.load(open(sys.argv[1],encoding='utf-8'))
for h in j['hits']:
    t=re.sub(r'</?mark>','',h['text']); t=re.sub(r'\s+',' ',t)
    for m in re.finditer(sys.argv[2],t,re.I):
        print(h['eventTitle'],h['eventDate'][:10],h['documentId'],'p',h['pageNumber'],'|',t[max(0,m.start()-120):m.end()+200]); break
